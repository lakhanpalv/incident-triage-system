# TRACE: ADR-001, CDR-002, NFR-007, TASK-032, TASK-033, TASK-035
#
# Azure Functions HTTP trigger adapter — thin glue layer only.
# All business logic lives in src/. CDR-001: azure.data.tables NOT imported
# here; AzureTableRepository is imported from src/repository/table_storage.py.

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import azure.functions as func
import yaml

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Config loaders — cached at cold-start
# ---------------------------------------------------------------------------

_ROUTING_CONFIG: dict | None = None
_RUNBOOK_REGISTRY: dict | None = None


def _load_yaml(path: str) -> dict:
    with Path(path).open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _get_routing_config() -> dict:
    global _ROUTING_CONFIG
    if _ROUTING_CONFIG is None:
        _ROUTING_CONFIG = _load_yaml("src/config/routing-config.yaml")
    return _ROUTING_CONFIG


def _get_runbook_registry() -> dict:
    global _RUNBOOK_REGISTRY
    if _RUNBOOK_REGISTRY is None:
        _RUNBOOK_REGISTRY = _load_yaml("src/config/runbook-registry.yaml")
    return _RUNBOOK_REGISTRY


# ---------------------------------------------------------------------------
# SimpleOrchestratorContext — runs agents inline without Durable Functions.
# Used for test/smoke deployments. HITL blocking mode is auto-approved.
# TRACE: CDR-002, TASK-033.
# ---------------------------------------------------------------------------

class SimpleOrchestratorContext:

    def __init__(
        self,
        repository: Any,
        llm_client: Any,
        routing_config: dict,
        runbook_registry: dict,
    ) -> None:
        self._repo = repository
        self._llm = llm_client
        self._routing_config = routing_config
        self._runbook_registry = runbook_registry
        self._cache: dict[str, Any] = {}

    def call_activity(self, name: str, input_: Any) -> Any:
        from src.agents.classification import ClassificationAgent
        from src.agents.diagnosis import DiagnosisAgent
        from src.agents.recommendation import RecommendationAgent
        from src.agents.routing import RoutingAgent

        incident_id = input_["incident_id"] if isinstance(input_, dict) else str(input_)
        incident = self._repo.get_incident(incident_id)

        if name == "classify":
            result = ClassificationAgent.run(incident, self._llm)
            self._cache["classify"] = result
            return result

        if name == "diagnose":
            classification = self._cache.get("classify")
            if classification is None:
                return None
            result = DiagnosisAgent.run(incident, classification, self._llm)
            self._cache["diagnose"] = result
            return result

        if name == "recommend":
            classification = self._cache.get("classify")
            diagnosis = self._cache.get("diagnose")
            if classification is None:
                return None
            result = RecommendationAgent.run(
                incident, classification, diagnosis, self._runbook_registry, self._llm
            )
            self._cache["recommend"] = result
            return result

        if name == "route":
            classification = self._cache.get("classify")
            diagnosis = self._cache.get("diagnose")
            priority = input_.get("priority", "P2") if isinstance(input_, dict) else "P2"
            if classification is None:
                return None
            result = RoutingAgent.run(
                incident, classification, diagnosis, priority,
                self._routing_config, self._llm,
            )
            self._cache["route"] = result
            return result

        return None

    def wait_for_external_event(self, name: str) -> Any:
        return {"action": "approve"}

    def create_timer(self, fire_at: datetime) -> Any:
        return None

    def get_current_utc_datetime(self) -> datetime:
        return datetime.now(tz=timezone.utc)

    def raise_event(self, instance_id: str, event_name: str, data: Any) -> None:
        logger.info("raise_event: instance=%s event=%s (no-op in simple mode)", instance_id, event_name)


# ---------------------------------------------------------------------------
# Nop HITL context — only raise_event needed by post_hitl_action
# ---------------------------------------------------------------------------

class _NopHITLContext:
    def raise_event(self, instance_id: str, event_name: str, data: Any) -> None:
        logger.info("raise_event: %s %s (nop)", instance_id, event_name)


# ---------------------------------------------------------------------------
# Dependency factories
# ---------------------------------------------------------------------------

def _get_repository() -> Any:
    from src.repository.table_storage import TableStorageRepository
    return TableStorageRepository()


def _get_llm_client() -> Any:
    from src.llm.client import get_azure_client
    return get_azure_client()


def _json_response(body: dict | str, status: int) -> func.HttpResponse:
    content = body if isinstance(body, str) else json.dumps(body)
    return func.HttpResponse(content, status_code=status, mimetype="application/json")


# ---------------------------------------------------------------------------
# GET /api/health — anonymous, no auth required
# ---------------------------------------------------------------------------

@app.route(route="health", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def health(req: func.HttpRequest) -> func.HttpResponse:
    return _json_response(
        {"status": "ok", "timestamp": datetime.now(tz=timezone.utc).isoformat()}, 200
    )


# ---------------------------------------------------------------------------
# POST /api/ingest — ingest incident + run full triage pipeline synchronously
# TRACE: FR-001, FR-033, TASK-032, TASK-033
# ---------------------------------------------------------------------------

@app.route(route="ingest", methods=["POST"])
def ingest(req: func.HttpRequest) -> func.HttpResponse:
    try:
        from src.orchestrator.ingest import handle_ingest
        from src.orchestrator.runtime import runtime_handle_incident
    except Exception as exc:
        return _json_response({"error": "import_failed", "detail": str(exc)}, 500)

    try:
        payload = req.get_json()
    except ValueError:
        return _json_response({"error": "invalid_json"}, 400)

    try:
        repository = _get_repository()
    except Exception as exc:
        logger.exception("Repository init failed")
        return _json_response({"error": "repository_init_failed", "detail": str(exc)}, 500)

    try:
        status_code, ingest_resp = handle_ingest(payload, repository)
    except Exception as exc:
        logger.exception("handle_ingest failed")
        return _json_response({"error": "ingest_failed", "detail": str(exc)}, 500)

    if status_code != 200:
        return _json_response(ingest_resp, status_code)

    incident_id = ingest_resp["incident_id"]
    try:
        llm_client = _get_llm_client()
        ctx = SimpleOrchestratorContext(
            repository=repository,
            llm_client=llm_client,
            routing_config=_get_routing_config(),
            runbook_registry=_get_runbook_registry(),
        )
        decision = runtime_handle_incident(
            incident_id=incident_id,
            repository=repository,
            llm_client=llm_client,
            routing_config=_get_routing_config(),
            runbook_registry=_get_runbook_registry(),
            ctx=ctx,
        )
        return _json_response(decision.model_dump_json(), 200)
    except Exception as exc:
        logger.exception("Triage pipeline failed for incident %s", incident_id)
        return _json_response(
            {"error": "triage_failed", "incident_id": incident_id, "detail": str(exc)}, 500
        )


# ---------------------------------------------------------------------------
# GET /api/incidents/{incident_id}/status
# TRACE: FR-045, TASK-035
# ---------------------------------------------------------------------------

@app.route(route="incidents/{incident_id}/status", methods=["GET"])
def incident_status(req: func.HttpRequest) -> func.HttpResponse:
    try:
        from src.api.hitl import get_incident_status
        incident_id = req.route_params.get("incident_id", "")
        repository = _get_repository()
        status_code, body = get_incident_status(incident_id, repository)
        return _json_response(body, status_code)
    except Exception as exc:
        logger.exception("incident_status failed for %s", req.route_params.get("incident_id", ""))
        return _json_response({"error": "status_failed", "detail": str(exc)}, 500)


# ---------------------------------------------------------------------------
# POST /api/incidents/{incident_id}/action — HITL approve / override / escalate
# TRACE: FR-043, FR-044, TASK-035
# ---------------------------------------------------------------------------

@app.route(route="incidents/{incident_id}/action", methods=["POST"])
def hitl_action(req: func.HttpRequest) -> func.HttpResponse:
    from src.api.hitl import post_hitl_action

    incident_id = req.route_params.get("incident_id", "")
    principal_header = req.headers.get("X-MS-CLIENT-PRINCIPAL")

    try:
        payload = req.get_json()
    except ValueError:
        return _json_response({"error": "invalid_json"}, 400)

    repository = _get_repository()
    status_code, body = post_hitl_action(
        incident_id=incident_id,
        payload=payload,
        principal_header=principal_header,
        repository=repository,
        ctx=_NopHITLContext(),
    )
    return _json_response(body, status_code)

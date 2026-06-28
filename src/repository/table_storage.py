# TRACE: CDR-001, ADR-002, NFR-007, TC-200, TC-201, TC-240, TASK-018
# THIS IS THE ONLY FILE WHERE azure.data.tables IMPORTS ARE PERMITTED (CDR-001 STRICT).
# TableStorageRepository — Azure Table Storage implementation of IncidentRepository.
# CDR-002: TRACE comments on every file + public function; typed signatures;
# Pydantic validation before return; functions ≤50 lines, cyclomatic complexity ≤10.

from __future__ import annotations

import json
import os
from typing import Any

from azure.data.tables import TableServiceClient, UpdateMode
from azure.identity import DefaultAzureCredential

from src.repository.protocol import EvaluationResult, IncidentRepository
from src.schemas.decision import DecisionRecord
from src.schemas.incident import IncidentRecord

# TRACE: CDR-001, TC-200 — table name constants; must match design.md §3.1 entity schemas.
_INCIDENTS_TABLE = "incidents"
_AGENT_OUTPUTS_TABLE = "agentoutputs"
_DECISION_TRACES_TABLE = "decisiontraces"
_EVAL_RESULTS_TABLE = "evaluationresults"

# TRACE: CDR-001, TC-200 — keys injected by Table Storage SDK that must be stripped
# when reconstructing domain objects from raw entities.
_TABLE_METADATA_KEYS = frozenset({"PartitionKey", "RowKey", "Timestamp", "etag"})


class TableStorageRepository:
    """Azure Table Storage implementation of IncidentRepository.

    This is the ONLY class permitted to import from azure.data.tables (CDR-001 STRICT).
    Uses DefaultAzureCredential for authentication — no connection strings (NFR-007).
    All writes are idempotent via upsert_entity(mode=UpdateMode.REPLACE) (design.md §2.1).

    TRACE: CDR-001, ADR-002, TC-200, TC-201.
    """

    # TRACE: CDR-001, NFR-007, TC-200 — env-var-driven endpoint; raises on missing config.
    def __init__(self) -> None:
        """Initialise the TableServiceClient from env var. TRACE: CDR-001, NFR-007."""
        account_name = os.environ.get("AZURE_STORAGE_ACCOUNT_NAME")
        if not account_name:
            raise EnvironmentError(
                "AZURE_STORAGE_ACCOUNT_NAME environment variable is required"
            )
        endpoint = f"https://{account_name}.table.core.windows.net"
        credential = DefaultAzureCredential()
        self._service = TableServiceClient(endpoint=endpoint, credential=credential)

    # TRACE: TC-201, CDR-001 — idempotent upsert on (incident_id, "record").
    def write_incident(self, record: IncidentRecord) -> None:
        """Upsert IncidentRecord to the incidents table. TRACE: TC-201, CDR-001."""
        client = self._service.get_table_client(_INCIDENTS_TABLE)
        raw = record.model_dump(mode="json")
        # Table Storage only accepts scalar types; serialize lists/dicts to JSON strings.
        entity: dict[str, Any] = {
            k: json.dumps(v) if isinstance(v, (list, dict)) else v
            for k, v in raw.items()
        }
        entity["PartitionKey"] = record.incident_id
        entity["RowKey"] = "record"
        client.upsert_entity(entity=entity, mode=UpdateMode.REPLACE)

    # TRACE: TC-201, CDR-001 — retrieve and reconstruct IncidentRecord from raw entity.
    def get_incident(self, incident_id: str) -> IncidentRecord:
        """Retrieve IncidentRecord from the incidents table. TRACE: TC-201, CDR-001.

        Raises:
            KeyError: If no record exists for *incident_id*.
        """
        from azure.core.exceptions import ResourceNotFoundError  # noqa: PLC0415
        client = self._service.get_table_client(_INCIDENTS_TABLE)
        try:
            entity = client.get_entity(partition_key=incident_id, row_key="record")
        except ResourceNotFoundError:
            raise KeyError(incident_id)
        payload = {}
        for k, v in entity.items():
            if k in _TABLE_METADATA_KEYS:
                continue
            # Deserialize JSON strings back to lists/dicts for array fields.
            if isinstance(v, str) and v.startswith(("[", "{")):
                try:
                    v = json.loads(v)
                except ValueError:
                    pass
            payload[k] = v
        return IncidentRecord(**payload)

    # TRACE: TC-240, TC-241, CDR-001 — idempotent upsert on (incident_id, agent_name).
    def write_agent_output(
        self,
        incident_id: str,
        agent_name: str,
        output_json: str,
        confidence: float,
        latency_ms: int,
        schema_valid: bool,
        token_usage: int,
        attempt_count: int,
    ) -> None:
        """Upsert agent output to agentoutputs table. TRACE: TC-240, TC-241, CDR-001."""
        client = self._service.get_table_client(_AGENT_OUTPUTS_TABLE)
        entity: dict[str, Any] = {
            "PartitionKey": incident_id,
            "RowKey": agent_name,
            "output_json": output_json,
            "confidence": confidence,
            "latency_ms": latency_ms,
            "schema_valid": schema_valid,
            "token_usage": token_usage,
            "attempt_count": attempt_count,
        }
        client.upsert_entity(entity=entity, mode=UpdateMode.REPLACE)

    # TRACE: TC-201, CDR-001 — retrieve agent output dict for (incident_id, agent_name).
    def get_agent_output(self, incident_id: str, agent_name: str) -> dict:
        """Retrieve agent output from agentoutputs table. TRACE: TC-201, CDR-001.

        Raises:
            KeyError: If no output exists for the given (incident_id, agent_name) pair.
        """
        from azure.core.exceptions import ResourceNotFoundError  # noqa: PLC0415
        client = self._service.get_table_client(_AGENT_OUTPUTS_TABLE)
        try:
            entity = client.get_entity(partition_key=incident_id, row_key=agent_name)
        except ResourceNotFoundError:
            raise KeyError((incident_id, agent_name))
        return {k: v for k, v in entity.items() if k not in _TABLE_METADATA_KEYS}

    # TRACE: TC-201, CDR-001 — idempotent upsert on (incident_id, "final").
    def write_decision_trace(self, record: DecisionRecord) -> None:
        """Upsert DecisionRecord to decisiontraces table. TRACE: TC-201, CDR-001."""
        client = self._service.get_table_client(_DECISION_TRACES_TABLE)
        entity: dict[str, Any] = json.loads(record.model_dump_json())
        entity["PartitionKey"] = record.incident_id
        entity["RowKey"] = "final"
        client.upsert_entity(entity=entity, mode=UpdateMode.REPLACE)

    # TRACE: TC-240, CDR-001 — idempotent upsert on (run_id, result.incident_id).
    def write_evaluation_result(self, run_id: str, result: EvaluationResult) -> None:
        """Upsert EvaluationResult to evaluationresults table. TRACE: TC-240, CDR-001."""
        client = self._service.get_table_client(_EVAL_RESULTS_TABLE)
        entity: dict[str, Any] = {
            "PartitionKey": run_id,
            "RowKey": result.incident_id,
            "predicted_severity": result.predicted_severity,
            "actual_severity": result.actual_severity,
            "severity_match": result.severity_match,
            "predicted_root_cause": result.predicted_root_cause,
            "actual_root_cause": result.actual_root_cause,
            "root_cause_match": result.root_cause_match,
            "overall_score": result.overall_score,
        }
        client.upsert_entity(entity=entity, mode=UpdateMode.REPLACE)

    # TRACE: TC-240, CDR-001 — query all EvaluationResults for a given run_id.
    def get_evaluation_results_by_run(self, run_id: str) -> list[EvaluationResult]:
        """Query all EvaluationResults for a given run_id. TRACE: TC-240, CDR-001.

        Returns:
            List of EvaluationResult objects; empty list if run_id is unknown.
        """
        client = self._service.get_table_client(_EVAL_RESULTS_TABLE)
        entities = client.query_entities(
            "PartitionKey eq @pk", parameters={"pk": run_id}
        )
        return [_entity_to_evaluation_result(e) for e in entities]


# TRACE: TC-240, CDR-001 — private helper to reconstruct EvaluationResult from entity.
def _entity_to_evaluation_result(entity: dict[str, Any]) -> EvaluationResult:
    """Convert a raw Table Storage entity to an EvaluationResult. TRACE: TC-240."""
    return EvaluationResult(
        incident_id=entity["RowKey"],
        predicted_severity=entity["predicted_severity"],
        actual_severity=entity["actual_severity"],
        severity_match=entity["severity_match"],
        predicted_root_cause=entity["predicted_root_cause"],
        actual_root_cause=entity["actual_root_cause"],
        root_cause_match=entity["root_cause_match"],
        overall_score=entity["overall_score"],
    )

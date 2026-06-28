# TRACE: FR-012, FR-033, FR-034, FR-036, FR-037, FR-038, FS-013, CDR-001, CDR-002,
#        TC-040, TC-041, TC-042, TC-090, TC-091, TC-092, TC-093, TC-094, TC-095,
#        TC-096, TC-097, TC-098, TC-099, TASK-033

"""
Orchestrator runtime — full state machine for incident triage.

State sequence:
  INGEST → CLASSIFY → PRIORITY_COMPUTE → [NONPROD_CAP] →
  DIAGNOSE → RECOMMEND → ROUTE → HITL_GATE → COMPLETE / PENDING_APPROVAL

runtime_handle_incident() is the single entry point. All state transitions
are managed here; agents are stateless and never call each other (CDR-002).

Key design decisions:
  - Agents called via ctx.call_activity() — decouples from Azure SDK in tests.
  - On failure (None return), each agent has a defined fallback (FR-036–FR-038).
  - Priority computed inline (no Activity) from 16-cell matrix.
  - HITL gate evaluated inline — no Activity.
  - apply_nonprod_severity_cap() is public for direct test access (TC-040–TC-042).

CDR-002 compliance:
  - TRACE comments on every file and public function
  - No Azure SDK imports
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any, Optional

from src.llm.client import LLMClientProtocol
from src.orchestrator.context import OrchestratorContext
from src.orchestrator.hitl_gate import evaluate_hitl_requirement, validate_hitl_env_vars
from src.orchestrator.priority import compute_priority
from src.repository.protocol import IncidentRepository
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.decision import DecisionRecord, Priority, TriageOutcome
from src.schemas.diagnosis import DiagnosisResult
from src.schemas.incident import IncidentEnvironment, IncidentRecord
from src.schemas.recommendation import RecommendationResult
from src.schemas.routing import EscalationLevel, EscalationMode, RoutingConfidence, RoutingResult


# ---------------------------------------------------------------------------
# Classification fallback (TC-096, FR-036)
# ---------------------------------------------------------------------------

# TRACE: FR-036, TC-096, TASK-033
def _classification_fallback(incident_id: str) -> ClassificationResult:
    """Return the safe classification fallback result (Sev1/High/low_confidence=True).

    Used when classification agent returns None or raises.
    TRACE: FR-036, TC-096, TASK-033.
    """
    return ClassificationResult(
        incident_id=incident_id,
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.unknown,
        confidence=0.0,
        reasoning=["Fallback: classification agent returned no result"],
        low_confidence=True,
    )


# ---------------------------------------------------------------------------
# Non-production severity cap (TC-040, TC-041, TC-042, FR-012)
# ---------------------------------------------------------------------------

# TRACE: FR-012, TC-040, TC-041, TC-042, TASK-033
def apply_nonprod_severity_cap(
    incident: IncidentRecord,
    classification: ClassificationResult,
) -> ClassificationResult:
    """Apply non-production severity cap: override severity to Sev3 for non-prod incidents.

    Production incidents are NOT capped (TC-041).
    Security category incidents still route to security-ops even after cap (TC-042).

    Args:
        incident:       The IncidentRecord being processed.
        classification: Current ClassificationResult from classification agent.

    Returns:
        ClassificationResult with severity/urgency capped if non-production.

    TRACE: FR-012, TC-040, TC-041, TC-042, TASK-033.
    """
    if incident.environment == IncidentEnvironment.production:
        return classification  # Production: no cap (TC-041)

    # Non-production: cap to Sev3/Low (TC-040, TC-042)
    return classification.model_copy(
        update={
            "severity": SeverityLevel.Sev3,
            "urgency": UrgencyLevel.Low,
            "reasoning": list(classification.reasoning) + [
                f"Non-production cap applied: original {classification.severity.value} → Sev3"
            ],
        }
    )


# ---------------------------------------------------------------------------
# Repository logging helpers (TC-095, FR-038)
# ---------------------------------------------------------------------------

# TRACE: FR-038, TC-095, TASK-033
def _log_agent_output(
    incident_id: str,
    agent_name: str,
    result: object,
    confidence: float,
    latency_ms: int,
    repository: IncidentRepository,
) -> None:
    """Log agent output to repository for observability (TC-095).

    TRACE: FR-038, TC-095, TASK-033.
    """
    output_json = result.model_dump_json() if hasattr(result, "model_dump_json") else json.dumps(str(result))
    repository.write_agent_output(
        incident_id=incident_id,
        agent_name=agent_name,
        output_json=output_json,
        confidence=confidence,
        latency_ms=latency_ms,
        schema_valid=True,
        token_usage=0,  # token_usage requires LLM client instrumentation — tracked in Wave 5 (TASK-040)
        attempt_count=1,
    )


# ---------------------------------------------------------------------------
# Agent execution helpers with fallback logic
# ---------------------------------------------------------------------------

# TRACE: FR-036, TC-096, TASK-033
def _run_classify(
    incident_id: str,
    incident: IncidentRecord,
    repository: IncidentRepository,
    ctx: OrchestratorContext,
) -> ClassificationResult:
    """Invoke classify activity and apply fallback if None returned.

    TRACE: FR-036, TC-096, TASK-033.
    """
    start = time.perf_counter()
    result = ctx.call_activity("classify", {"incident_id": incident_id})
    latency_ms = int((time.perf_counter() - start) * 1000)
    if result is None:
        result = _classification_fallback(incident_id)
    _log_agent_output(incident_id, "classify", result, result.confidence, latency_ms, repository)
    return result


# TRACE: FR-037, TC-097, TASK-033
def _run_diagnose(
    incident_id: str,
    classification: ClassificationResult,
    repository: IncidentRepository,
    ctx: OrchestratorContext,
) -> Optional[DiagnosisResult]:
    """Invoke diagnose activity and return None on failure (diagnosis_unavailable path).

    TRACE: FR-037, TC-097, TASK-033.
    """
    start = time.perf_counter()
    result = ctx.call_activity("diagnose", {"incident_id": incident_id})
    latency_ms = int((time.perf_counter() - start) * 1000)
    if result is None:
        # Log a sentinel so TC-095 still sees a logged entry
        repository.write_agent_output(
            incident_id=incident_id,
            agent_name="diagnose",
            output_json='{"diagnosis_unavailable": true}',
            confidence=0.0,
            latency_ms=latency_ms,
            schema_valid=False,
            token_usage=0,
            attempt_count=1,
        )
        return None
    _log_agent_output(incident_id, "diagnose", result, result.confidence, latency_ms, repository)
    return result


# TRACE: FR-037, TC-097, TASK-033
def _run_recommend(
    incident_id: str,
    diagnosis: Optional[DiagnosisResult],
    repository: IncidentRepository,
    ctx: OrchestratorContext,
) -> Optional[RecommendationResult]:
    """Invoke recommend activity and return None on failure.

    TRACE: FR-037, TC-097, TASK-033.
    """
    start = time.perf_counter()
    result = ctx.call_activity("recommend", {"incident_id": incident_id})
    latency_ms = int((time.perf_counter() - start) * 1000)
    if result is None:
        repository.write_agent_output(
            incident_id=incident_id,
            agent_name="recommend",
            output_json='{"recommendations_unvalidated": true}',
            confidence=0.0,
            latency_ms=latency_ms,
            schema_valid=False,
            token_usage=0,
            attempt_count=1,
        )
        return None
    _log_agent_output(incident_id, "recommend", result, result.confidence, latency_ms, repository)
    return result


# TRACE: FR-038, TC-098, TASK-033
def _run_route(
    incident_id: str,
    priority: str,
    repository: IncidentRepository,
    ctx: OrchestratorContext,
) -> RoutingResult:
    """Invoke route activity and apply default-oncall fallback on failure.

    TRACE: FR-038, TC-098, TASK-033.
    """
    start = time.perf_counter()
    result = ctx.call_activity("route", {"incident_id": incident_id, "priority": priority})
    latency_ms = int((time.perf_counter() - start) * 1000)
    if result is None:
        # Routing fallback: default-oncall team (TC-098)
        result = RoutingResult(
            incident_id=incident_id,
            target_team="default-oncall",
            escalation_level=EscalationLevel.L1,
            escalation_mode=EscalationMode.degraded,
            routing_confidence=RoutingConfidence.low,
            routing_fallback=True,
            routing_reasoning=["Routing agent returned no result; fallback to default-oncall"],
        )
    _log_agent_output(incident_id, "route", result, 0.5, latency_ms, repository)
    return result


# ---------------------------------------------------------------------------
# DecisionRecord builder (TC-099, FR-033)
# ---------------------------------------------------------------------------

# TRACE: FR-033, TC-099, TASK-033
def _build_decision_record(
    incident_id: str,
    priority: str,
    triage_outcome: TriageOutcome,
    hitl_required: bool,
    escalation_mode: EscalationMode,
    classification: ClassificationResult,
    diagnosis: Optional[DiagnosisResult],
    recommendation: Optional[RecommendationResult],
    routing: RoutingResult,
    override_applied: bool = False,
) -> DecisionRecord:
    """Build the final DecisionRecord from triage outputs.

    TRACE: FR-033, TC-099, TASK-033.
    """
    return DecisionRecord(
        incident_id=incident_id,
        priority=Priority(priority),
        triage_outcome=triage_outcome,
        hitl_required=hitl_required,
        override_applied=override_applied,
        escalation_mode=escalation_mode,
        classification_confidence=classification.confidence,
        diagnosis_confidence=diagnosis.confidence if diagnosis else None,
        recommendation_confidence=recommendation.confidence if recommendation else None,
        routing_confidence=routing.routing_confidence if routing else None,
        written_at=datetime.now(tz=timezone.utc),
        target_team=routing.target_team,
        escalation_level=routing.escalation_level.value,
    )


# ---------------------------------------------------------------------------
# HITL outcome resolver (TC-133, TC-134, FR-043, FR-044)
# ---------------------------------------------------------------------------

# TRACE: FR-043, FR-044, TC-133, TC-134, TASK-033
def _resolve_hitl_outcome(
    event_payload: Any,
    current_outcome: TriageOutcome,
) -> tuple[TriageOutcome, bool]:
    """Resolve triage outcome and override_applied from the HumanApproval event.

    Interprets the HITLActionEvent payload dict returned by wait_for_external_event:
      - action == "approve"  → completed, override_applied=False
      - action == "override" → completed, override_applied=True (human changed a field)
      - anything else        → retain current_outcome, override_applied=False

    TRACE: FR-043, FR-044, TC-133, TC-134, TASK-033.
    """
    if not isinstance(event_payload, dict):
        return current_outcome, False
    action = event_payload.get("action", "")
    if action == "approve":
        return TriageOutcome.completed, False
    if action == "override":
        return TriageOutcome.completed, True
    return current_outcome, False


# ---------------------------------------------------------------------------
# Main orchestrator entry point
# ---------------------------------------------------------------------------

# TRACE: FR-033, FR-034, FS-013, TC-090, TC-091, TC-092, TC-093, TC-094,
#        TC-095, TC-096, TC-097, TC-098, TC-099, TASK-033
def runtime_handle_incident(
    incident_id: str,
    repository: IncidentRepository,
    llm_client: LLMClientProtocol,
    routing_config: dict,
    runbook_registry: dict,
    ctx: OrchestratorContext,
) -> DecisionRecord:
    """Orchestrator entry point — full incident triage state machine.

    State sequence:
      INGEST → CLASSIFY → PRIORITY_COMPUTE → [NONPROD_CAP] →
      DIAGNOSE → RECOMMEND → ROUTE → HITL_GATE → COMPLETE

    Args:
        incident_id:      ID of the incident to triage (must exist in repository).
        repository:       Injected repository for reads and writes (CDR-001).
        llm_client:       Injected LLM client (CDR-002 item 2).
        routing_config:   Routing configuration dict.
        runbook_registry: Runbook registry dict.
        ctx:              OrchestratorContext (Durable Functions context or MockOrchestratorContext).

    Returns:
        Completed DecisionRecord written to repository.

    TRACE: FR-033, FR-034, FS-013, TC-090, TC-092, TC-099, TASK-033.
    """
    # INGEST — read the incident record from repository
    incident = repository.get_incident(incident_id)

    # CLASSIFY (TC-096: fallback on None)
    classification = _run_classify(incident_id, incident, repository, ctx)

    # NON-PROD CAP — override severity for non-production environments (TC-040–TC-042)
    classification = apply_nonprod_severity_cap(incident, classification)

    # PRIORITY_COMPUTE — deterministic 16-cell matrix (inline, no Activity)
    priority = compute_priority(classification.severity.value, classification.urgency.value)

    # DIAGNOSE (TC-097: None → diagnosis_unavailable path)
    diagnosis = _run_diagnose(incident_id, classification, repository, ctx)

    # RECOMMEND (TC-097: null diagnosis passed through)
    recommendation = _run_recommend(incident_id, diagnosis, repository, ctx)

    # ROUTE (TC-098: None → routing fallback)
    routing = _run_route(incident_id, priority, repository, ctx)

    # HITL_GATE — inline evaluation, no Activity (TC-110–TC-140)
    validate_hitl_env_vars()
    hitl_result = evaluate_hitl_requirement(classification, priority)
    hitl_required = hitl_result.hitl_required
    escalation_mode = hitl_result.escalation_mode
    override_applied = False

    # Determine triage outcome
    if escalation_mode == EscalationMode.degraded and not hitl_required:
        triage_outcome = TriageOutcome.degraded_result
    elif hitl_required:
        triage_outcome = TriageOutcome.pending_human_review
        if escalation_mode == EscalationMode.blocking:
            # Blocking HITL: wait for human approval and resolve outcome from event payload
            event_payload = ctx.wait_for_external_event("HumanApproval")
            triage_outcome, override_applied = _resolve_hitl_outcome(event_payload, triage_outcome)
    else:
        triage_outcome = TriageOutcome.completed

    # COMPLETE — build and write final DecisionRecord
    decision = _build_decision_record(
        incident_id=incident_id,
        priority=priority,
        triage_outcome=triage_outcome,
        hitl_required=hitl_required,
        escalation_mode=escalation_mode,
        classification=classification,
        diagnosis=diagnosis,
        recommendation=recommendation,
        routing=routing,
        override_applied=override_applied,
    )
    repository.write_decision_trace(decision)
    return decision

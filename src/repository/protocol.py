# TRACE: CDR-001, ADR-002, NFR-011, NFR-014, TC-200, TC-201, TC-240, TASK-016
# IncidentRepository Protocol — the single persistence interface all storage
# implementations must satisfy. No Azure SDK imports in this file (CDR-001 STRICT).
# CDR-002: TRACE comments on every file + public class; typed signatures;
# Pydantic validation deferred to implementations; functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from src.schemas.incident import IncidentRecord
from src.schemas.decision import DecisionRecord


# TRACE: CDR-001, TC-200, TC-201 — evaluation result value object; returned by
# get_evaluation_results_by_run and written by write_evaluation_result.
@dataclass
class EvaluationResult:
    """Immutable value object capturing one evaluation pass for a single incident.

    Fields
    ------
    incident_id          : Incident under evaluation.
    predicted_severity   : Severity label returned by the classifier.
    actual_severity      : Ground-truth severity from the evaluation dataset.
    severity_match       : True when predicted == actual severity.
    predicted_root_cause : Root-cause label returned by the diagnosis agent.
    actual_root_cause    : Ground-truth root cause from the evaluation dataset.
    root_cause_match     : True when predicted == actual root cause.
    overall_score        : Composite 0.0–1.0 score for this evaluation entry.

    TRACE: CDR-001, TC-200, TC-240.
    """

    incident_id: str
    predicted_severity: str
    actual_severity: str
    severity_match: bool
    predicted_root_cause: str
    actual_root_cause: str
    root_cause_match: bool
    overall_score: float


# TRACE: CDR-001, ADR-002, TC-200 — repository interface all implementations must satisfy.
# Use typing.Protocol + @runtime_checkable so isinstance() checks work in the
# orchestrator and in tests without importing concrete implementations.
@runtime_checkable
class IncidentRepository(Protocol):
    """All persistence goes through this protocol.

    Implementations
    ---------------
    - InMemoryRepository  (TASK-017) — used in tests and local development.
    - TableStorageRepository (TASK-018) — production; Azure SDK imports live ONLY there.

    Rules (CDR-001)
    ---------------
    - This file must NOT import any Azure SDK packages.
    - All callers must reference IncidentRepository, never a concrete class.

    TRACE: CDR-001, ADR-002, TC-200.
    """

    # TRACE: TC-200, TC-201 — persist a new or updated IncidentRecord.
    def write_incident(self, record: IncidentRecord) -> None:
        """Persist *record* keyed on its incident_id.

        Args:
            record: Validated IncidentRecord to store.

        TRACE: TC-200, TC-201.
        """
        ...

    # TRACE: TC-200, TC-201 — retrieve a previously persisted IncidentRecord.
    def get_incident(self, incident_id: str) -> IncidentRecord:
        """Return the IncidentRecord for *incident_id*.

        Args:
            incident_id: Unique identifier of the incident.

        Returns:
            The stored IncidentRecord.

        Raises:
            KeyError: If no record exists for *incident_id*.

        TRACE: TC-200, TC-201.
        """
        ...

    # TRACE: TC-201, TC-240 — write agent output with full observability metadata.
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
        """Persist an agent's structured output along with observability metadata.

        Args:
            incident_id   : Incident this output belongs to.
            agent_name    : Name of the agent (e.g. "classification", "diagnosis").
            output_json   : JSON-serialised agent response string.
            confidence    : Agent-reported confidence score (0.0–1.0).
            latency_ms    : Wall-clock latency for the agent call in milliseconds.
            schema_valid  : Whether output_json passed schema validation.
            token_usage   : Total tokens consumed by the LLM call.
            attempt_count : Number of retry attempts including the successful one.

        TRACE: TC-201, TC-240.
        """
        ...

    # TRACE: TC-201 — retrieve agent output for a given incident and agent.
    def get_agent_output(self, incident_id: str, agent_name: str) -> dict:
        """Return the stored agent output dict for *(incident_id, agent_name)*.

        Args:
            incident_id: Incident identifier.
            agent_name : Agent name (e.g. "classification", "diagnosis").

        Returns:
            Dict containing output_json and observability metadata fields.

        Raises:
            KeyError: If no output exists for the given pair.

        TRACE: TC-201.
        """
        ...

    # TRACE: TC-201 — persist the orchestrator DecisionRecord after a triage pass.
    def write_decision_trace(self, record: DecisionRecord) -> None:
        """Persist *record* produced by the orchestrator at end of triage.

        Args:
            record: Validated DecisionRecord (summary — no embedded agent payloads).

        TRACE: TC-201.
        """
        ...

    # TRACE: TC-240 — write a single EvaluationResult entry for the eval pipeline.
    def write_evaluation_result(self, run_id: str, result: EvaluationResult) -> None:
        """Append *result* to the evaluation store under *run_id*.

        Args:
            run_id : Evaluation run identifier (e.g. a UUID or date-slug).
            result : EvaluationResult value object for one incident.

        TRACE: TC-240.
        """
        ...

    # TRACE: TC-240 — retrieve all EvaluationResult entries for a given run.
    def get_evaluation_results_by_run(self, run_id: str) -> list[EvaluationResult]:
        """Return all EvaluationResult entries recorded under *run_id*.

        Args:
            run_id: Evaluation run identifier.

        Returns:
            List of EvaluationResult objects; empty list if run_id unknown.

        TRACE: TC-240.
        """
        ...

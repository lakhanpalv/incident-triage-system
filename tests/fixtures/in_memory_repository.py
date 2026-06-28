# TRACE: CDR-001, NFR-014, TC-201, TC-240, TC-241, TASK-017
# InMemoryRepository — test double for IncidentRepository protocol.
# CDR-001 STRICT: No Azure SDK imports in this file. Dict-backed storage only.
# CDR-002: TRACE comments on every file and public function; typed signatures;
# Pydantic validation deferred to protocol layer; functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from src.repository.protocol import EvaluationResult, IncidentRepository
from src.schemas.decision import DecisionRecord
from src.schemas.incident import IncidentRecord


# TRACE: CDR-001, TC-241 — in-memory test double, not for production use.
# Satisfies IncidentRepository protocol (all seven methods, matching signatures).
class InMemoryRepository:
    """In-memory test double for IncidentRepository.

    Uses Python dicts as backing stores. Idempotent writes: calling
    write_agent_output() twice with the same (incident_id, agent_name) key
    overwrites without error (design.md §2.1 COMPLETE write strategy, TC-241).

    NOT for production use — no Azure SDK, no persistence across process restarts.

    TRACE: CDR-001, NFR-014, TC-201, TC-240, TC-241, TASK-017.
    """

    def __init__(self) -> None:
        # TRACE: CDR-001 — all storage is in-process dicts; no Azure SDK involved.
        self._incidents: dict[str, IncidentRecord] = {}
        self._agent_outputs: dict[tuple[str, str], dict] = {}
        self._decision_traces: dict[str, DecisionRecord] = {}
        self._evaluation_results: dict[str, list[EvaluationResult]] = {}

    # TRACE: TC-201, CDR-001
    def write_incident(self, record: IncidentRecord) -> None:
        """Persist *record* keyed on its incident_id. TRACE: TC-201, CDR-001."""
        self._incidents[record.incident_id] = record

    # TRACE: TC-201, CDR-001
    def get_incident(self, incident_id: str) -> IncidentRecord:
        """Return the IncidentRecord for *incident_id*. TRACE: TC-201, CDR-001.

        Raises:
            KeyError: If no record exists for *incident_id*.
        """
        return self._incidents[incident_id]

    # TRACE: TC-240, TC-241, CDR-001 — idempotent: overwrites on duplicate (incident_id, agent_name) key.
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
        """Persist agent output; duplicate (incident_id, agent_name) overwrites cleanly.

        TRACE: TC-240, TC-241, CDR-001 — idempotent write (design.md §2.1 COMPLETE strategy).
        """
        self._agent_outputs[(incident_id, agent_name)] = {
            "incident_id": incident_id,
            "agent_name": agent_name,
            "output_json": output_json,
            "confidence": confidence,
            "latency_ms": latency_ms,
            "schema_valid": schema_valid,
            "token_usage": token_usage,
            "attempt_count": attempt_count,
        }

    # TRACE: TC-201, CDR-001
    def get_agent_output(self, incident_id: str, agent_name: str) -> dict:
        """Return the stored agent output dict for *(incident_id, agent_name)*.

        TRACE: TC-201, CDR-001.

        Raises:
            KeyError: If no output exists for the given pair.
        """
        return self._agent_outputs[(incident_id, agent_name)]

    # TRACE: TC-201, CDR-001
    def write_decision_trace(self, record: DecisionRecord) -> None:
        """Persist *record* produced by the orchestrator at end of triage.

        TRACE: TC-201, CDR-001.
        """
        self._decision_traces[record.incident_id] = record

    # TRACE: TC-240, CDR-001
    def write_evaluation_result(self, run_id: str, result: EvaluationResult) -> None:
        """Append *result* to the evaluation store under *run_id*.

        TRACE: TC-240, CDR-001.
        """
        self._evaluation_results.setdefault(run_id, []).append(result)

    # TRACE: TC-240, CDR-001
    def get_evaluation_results_by_run(self, run_id: str) -> list[EvaluationResult]:
        """Return all EvaluationResult entries recorded under *run_id*.

        Returns an empty list when *run_id* is unknown (no KeyError).

        TRACE: TC-240, CDR-001.
        """
        return self._evaluation_results.get(run_id, [])

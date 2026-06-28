# TRACE: FR-040, FR-041, FR-042, FR-067, FS-010, FS-012, TC-110, TC-111, TC-112,
#        TC-113, TC-114, TC-115, TC-116, TC-117, TC-118, TC-119, TC-121, TC-124,
#        TC-140, TASK-030

"""
HITL Gate — Human-in-the-Loop evaluation for orchestrator.

Determines whether a human review is required before completing triage,
and what escalation mode applies. Three override rules apply in order
(first match wins):
  1. Priority == P1              → hitl_required=True (unconditional)
  2. classification.confidence < 0.5 → hitl_required=True (any priority)
  3. classification.category == "security" → hitl_required=True (any priority)

Escalation mode is resolved from priority (independent of HITL outcome):
  P1 → blocking
  P2 → non_blocking
  P3 → degraded
  P4 → autonomous

CDR-002 compliance:
  - TRACE comments on every file and public function/class
  - No Azure SDK imports
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from src.schemas.classification import ClassificationResult, IncidentCategory
from src.schemas.routing import EscalationMode


# TRACE: FR-067, TC-110, TASK-030 — env var names for HITL timeouts (no hardcoded values)
_TIMEOUT_ENV_VARS = [
    "HITL_TIMEOUT_SEV0_MINUTES",
    "HITL_TIMEOUT_SEV1_MINUTES",
    "HITL_TIMEOUT_SECURITY_MINUTES",
]

# TRACE: FR-040, TC-110, TASK-030 — priority → escalation mode mapping
_PRIORITY_MODE: dict[str, EscalationMode] = {
    "P1": EscalationMode.blocking,
    "P2": EscalationMode.non_blocking,
    "P3": EscalationMode.degraded,
    "P4": EscalationMode.autonomous,
}


# TRACE: FR-040, FR-041, TC-110, TASK-030 — HITL gate evaluation result value object
@dataclass
class HITLGateResult:
    """Result returned by evaluate_hitl_requirement.

    Fields:
        hitl_required:   True if human review is required before completing triage.
        escalation_mode: Mode resolved from priority (always set, independent of HITL).

    TRACE: FR-040, FR-041, TC-110, TASK-030.
    """

    hitl_required: bool
    escalation_mode: EscalationMode


# TRACE: FR-067, TASK-030
def validate_hitl_env_vars() -> None:
    """Raise EnvironmentError if any HITL timeout env var is missing.

    Called at orchestrator startup to fail fast before processing any incident.
    TRACE: FR-067, TASK-030.
    """
    missing = [var for var in _TIMEOUT_ENV_VARS if not os.environ.get(var)]
    if missing:
        raise EnvironmentError(
            f"Missing required HITL timeout environment variables: {missing}. "
            "Set HITL_TIMEOUT_SEV0_MINUTES, HITL_TIMEOUT_SEV1_MINUTES, "
            "and HITL_TIMEOUT_SECURITY_MINUTES before starting the orchestrator."
        )


# TRACE: FR-040, FR-041, FR-042, TC-110, TC-111, TC-112, TC-113, TC-114,
#        TC-115, TC-116, TC-117, TC-118, TC-119, TC-140, TASK-030
def evaluate_hitl_requirement(
    classification: ClassificationResult,
    priority: str,
) -> HITLGateResult:
    """Evaluate whether HITL review is required for this incident.

    Three rules applied in order (first match wins):
      1. priority == "P1"              → hitl_required=True
      2. confidence < 0.5             → hitl_required=True (TC-117: strict < 0.5)
      3. category == security         → hitl_required=True

    Escalation mode is always resolved from priority regardless of HITL outcome
    (P1→blocking, P2→non_blocking, P3→degraded, P4→autonomous).

    Args:
        classification: Validated ClassificationResult from classification agent.
        priority:       Orchestrator-computed priority string ("P1"–"P4").

    Returns:
        HITLGateResult with hitl_required bool and resolved escalation_mode.

    TRACE: FR-040, FR-041, FR-042, TC-110, TC-115, TC-117, TC-119, TC-140, TASK-030.
    """
    escalation_mode = _PRIORITY_MODE.get(priority, EscalationMode.autonomous)

    # Rule 1: P1 → always requires HITL (TC-110, TC-111, TC-118)
    if priority == "P1":
        return HITLGateResult(hitl_required=True, escalation_mode=escalation_mode)

    # Rule 2: confidence strictly < 0.5 → requires HITL (TC-115, TC-116, TC-117)
    if classification.confidence < 0.5:
        return HITLGateResult(hitl_required=True, escalation_mode=escalation_mode)

    # Rule 3: security category → always requires HITL (TC-119, TC-121, TC-124)
    if classification.category == IncidentCategory.security:
        return HITLGateResult(hitl_required=True, escalation_mode=escalation_mode)

    # No rule fired — return hitl_required=False with resolved escalation_mode
    # For P3/P4: escalation_mode is degraded/autonomous (pass-through, TC-140)
    return HITLGateResult(hitl_required=False, escalation_mode=escalation_mode)

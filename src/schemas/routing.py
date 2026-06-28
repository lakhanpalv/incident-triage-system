# TRACE: FR-024, FR-025, FR-026, FR-027, FR-029, TC-145, TC-190, TASK-009
# Canonical RoutingResult Pydantic model mirroring docs/99_schemas/routing.schema.json.
# CDR-002: typed signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field, field_validator


# TRACE: FR-024, FR-027, TC-145 — escalation level enum: exactly three values
class EscalationLevel(str, Enum):
    """Escalation level indicating who gets paged. TRACE: FR-024, FR-027, TC-145."""

    SEV_ESCALATION = "SEV_ESCALATION"
    L2 = "L2"
    L1 = "L1"


# TRACE: FR-027, FR-029, TC-145 — escalation mode enum: four operational modes
class EscalationMode(str, Enum):
    """How escalation proceeds through the pipeline. TRACE: FR-027, FR-029, TC-145."""

    blocking = "blocking"
    non_blocking = "non_blocking"
    degraded = "degraded"
    autonomous = "autonomous"


# TRACE: FR-025, TC-190 — routing confidence as enum: high, medium, low
class RoutingConfidence(str, Enum):
    """Confidence level for the team assignment decision. TRACE: FR-025, TC-190."""

    high = "high"
    medium = "medium"
    low = "low"


# TRACE: FR-024, FR-025, TC-145, TC-190 — RoutingResult output schema
class RoutingResult(BaseModel):
    """
    Routing agent output. All fields validated before return per CDR-002.
    No priority field — priority is orchestrator-computed only (CDR-002, BR-006).
    TRACE: FR-024, FR-025, FR-026, FR-027, FR-029, TC-145, TC-190.
    """

    # Required fields
    incident_id: str
    target_team: str
    escalation_level: EscalationLevel
    escalation_mode: EscalationMode
    routing_confidence: RoutingConfidence

    # Optional fields with defaults
    routing_fallback: bool = False
    routing_reasoning: list[str] = Field(default_factory=list)

    # TRACE: FR-025, FR-026, TC-145 — target_team must be a non-empty, non-whitespace string
    @field_validator("target_team")
    @classmethod
    def validate_target_team_non_empty(cls, value: str) -> str:
        """Enforce target_team is a non-empty, non-whitespace string. TRACE: FR-025, FR-026, TC-145."""
        if not value or not value.strip():
            raise ValueError("target_team must be a non-empty string")
        return value

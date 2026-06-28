# TRACE: FR-030, FR-033, FR-054, FR-058, TC-082, TC-184, TC-185, TASK-010
# Canonical DecisionRecord Pydantic model mirroring docs/99_schemas/decision.schema.json.
# CDR-002: typed signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.
# Decision traces are NOT embedded inline — full agent payloads are NOT in this schema
# (design.md §3.1 entity size constraint). This is a summary record only.

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from src.schemas.routing import EscalationMode, RoutingConfidence  # reuse — do NOT redefine


# TRACE: FR-030, TC-082 — priority enum: exactly P1, P2, P3, P4 — no ranges, no other values
class Priority(str, Enum):
    """Orchestrator-computed priority from severity x urgency matrix. TRACE: FR-030, TC-082."""

    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


# TRACE: FR-033, FR-054 — triage outcome enum: four terminal states
class TriageOutcome(str, Enum):
    """Final disposition of the triage pass. TRACE: FR-033, FR-054."""

    completed = "completed"
    pending_human_review = "pending_human_review"
    degraded_result = "degraded_result"
    validation_failure = "validation_failure"


# TRACE: FR-030, FR-054, TC-082, TC-184 — DecisionRecord summary schema
class DecisionRecord(BaseModel):
    """
    Orchestrator-produced summary record for a completed triage pass.
    Summary only — full agent payloads are NOT embedded (design.md §3.1 entity size constraint).
    EscalationMode and RoutingConfidence are imported from src.schemas.routing (not redefined).
    TRACE: FR-030, FR-033, FR-054, FR-058, TC-082, TC-184, TC-185.
    """

    # Required fields
    incident_id: str
    priority: Priority
    triage_outcome: TriageOutcome
    hitl_required: bool
    escalation_mode: EscalationMode  # TRACE: FR-030 — imported from routing, not redefined
    classification_confidence: float = Field(ge=0.0, le=1.0)  # TRACE: FR-030, TC-082
    written_at: datetime
    target_team: str
    escalation_level: str  # TRACE: FR-030 — references EscalationLevel values from routing

    # Optional fields — nullable for fallback paths where an agent did not complete
    override_applied: bool = False  # TRACE: FR-054
    diagnosis_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)  # TRACE: FR-033
    recommendation_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)  # TRACE: FR-033
    routing_confidence: Optional[RoutingConfidence] = None  # TRACE: FR-033 — imported enum

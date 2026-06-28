# TRACE: FR-043, FR-044, FR-047, TC-133, TC-134, TC-135, TASK-011
# HITLActionEvent and HITLOverrideFields Pydantic v2 models.
# CDR-002: typed signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.
# BR-012: only six bounded fields are overridable — incident_id and timestamp are immutable.

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, model_validator


# TRACE: FR-043, TC-133 — three permitted HITL action types
class HITLAction(str, Enum):
    """Permitted human-in-the-loop action types. TRACE: FR-043, TC-133."""

    approve = "approve"
    override = "override"
    escalate = "escalate"


# TRACE: FR-044, TC-134 — bounded overridable fields per BR-012
class HITLOverrideFields(BaseModel):
    """
    The six bounded fields a human operator may override (BR-012).
    incident_id and timestamp are NOT included — they are immutable and non-overridable.
    TRACE: FR-044, TC-134.
    """

    model_config = {"extra": "forbid"}

    severity: Optional[str] = None
    urgency: Optional[str] = None
    category: Optional[str] = None
    target_team: Optional[str] = None
    escalation_level: Optional[str] = None
    escalation_mode: Optional[str] = None


# TRACE: FR-043, FR-044, TC-133, TC-134 — HITL action event submitted by a human operator
class HITLActionEvent(BaseModel):
    """
    A human-in-the-loop action event submitted by an authorised operator.
    Validates that an override action supplies at least one non-null override field (BR-012).
    TRACE: FR-043, FR-044, TC-133, TC-134.
    """

    incident_id: str
    timestamp: datetime
    action: HITLAction
    approver_id: str
    approver_email: str
    override_fields: Optional[HITLOverrideFields] = None

    # TRACE: BR-012, TC-134 — override action must carry at least one non-null override field
    @model_validator(mode="after")
    def validate_override_fields_present(self) -> "HITLActionEvent":
        """
        Enforce BR-012: if action is override, override_fields must not be None
        and at least one field within override_fields must be non-None.
        TRACE: BR-012, TC-134.
        """
        if self.action == HITLAction.override:
            if self.override_fields is None:
                raise ValueError(
                    "override action requires override_fields to be provided (BR-012)"
                )
            field_values = [
                self.override_fields.severity,
                self.override_fields.urgency,
                self.override_fields.category,
                self.override_fields.target_team,
                self.override_fields.escalation_level,
                self.override_fields.escalation_mode,
            ]
            if all(v is None for v in field_values):
                raise ValueError(
                    "override action requires at least one non-null field in override_fields (BR-012)"
                )
        return self

# TRACE: FR-019, FR-020, FR-022, TASK-008, TC-070
# Canonical RecommendationResult Pydantic model mirroring docs/99_schemas/recommendation.schema.json.
# CDR-002: typed signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# TRACE: FR-019, TC-070 — action priority enum: high, medium, low
class ActionPriority(str, Enum):
    """Remediation action priority level. High is most urgent. TRACE: FR-019, TC-070."""

    high = "high"
    medium = "medium"
    low = "low"


# TRACE: FR-019, FR-020, TC-070 — RemediationAction with priority enum
class RemediationAction(BaseModel):
    """
    A single remediation action with description and priority.
    TRACE: FR-019, FR-020, TC-070.
    """

    description: str
    priority: ActionPriority
    action_id: Optional[str] = None
    estimated_duration: Optional[str] = None
    automated: bool = False


# TRACE: FR-019, FR-020, FR-021, FR-022, FR-023, TC-070, TC-071, TC-072
class RecommendationResult(BaseModel):
    """
    Recommendation agent output. All fields validated before return per CDR-002.
    TRACE: FR-019, FR-020, FR-021, FR-022, FR-023, TC-070, TC-071, TC-072.
    """

    # Required fields
    incident_id: str
    recommended_actions: list[RemediationAction] = Field(..., min_length=1)
    runbook_ref: str
    confidence: float

    # Optional fields with defaults
    rollback_option: Optional[str] = None
    recommendations_unvalidated: bool = False
    reasoning: list[str] = Field(default_factory=list)

    # TRACE: FR-023, TC-070 — confidence must be in [0.0, 1.0]
    @field_validator("confidence")
    @classmethod
    def validate_confidence_range(cls, value: float) -> float:
        """Enforce confidence is within [0.0, 1.0]. TRACE: FR-023, TC-070."""
        if value < 0.0 or value > 1.0:
            raise ValueError(f"confidence must be between 0.0 and 1.0, got {value}")
        return value

    # TRACE: FR-022, TC-070 — runbook_ref must be non-empty
    @field_validator("runbook_ref")
    @classmethod
    def validate_runbook_ref_non_empty(cls, value: str) -> str:
        """Enforce runbook_ref is a non-empty string. TRACE: FR-022, TC-070."""
        if not value or not value.strip():
            raise ValueError("runbook_ref must be a non-empty string")
        return value

    # TRACE: FR-019, TC-070 — at least one action must have high priority
    @model_validator(mode="after")
    def validate_at_least_one_high_priority_action(self) -> RecommendationResult:
        """Enforce at least one recommended_action has priority=high. TRACE: FR-019, TC-070."""
        if self.recommended_actions:
            has_high = any(
                action.priority == ActionPriority.high
                for action in self.recommended_actions
            )
            if not has_high:
                raise ValueError(
                    "At least one recommended action must have priority='high'"
                )
        return self

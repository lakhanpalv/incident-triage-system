# TRACE: FR-006, FR-009, FR-010, TASK-006, TC-013
# Canonical ClassificationResult Pydantic model mirroring docs/99_schemas/classification.schema.json.
# CDR-002: typed signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


# TRACE: FR-006, TC-010 — severity enum; Sev0 most critical, Sev3 lowest
class SeverityLevel(str, Enum):
    """Incident severity level. Sev0 is most critical, Sev3 is lowest. TRACE: FR-006, TC-010."""

    Sev0 = "Sev0"
    Sev1 = "Sev1"
    Sev2 = "Sev2"
    Sev3 = "Sev3"


# TRACE: FR-007, TC-011 — urgency enum with four levels
class UrgencyLevel(str, Enum):
    """Urgency level for incident response. TRACE: FR-007, TC-011."""

    Critical = "Critical"
    High = "High"
    Medium = "Medium"
    Low = "Low"


# TRACE: FR-008, TC-012 — category enum with six values including unknown fallback
class IncidentCategory(str, Enum):
    """Incident category. Includes unknown as a safe fallback. TRACE: FR-008, TC-012."""

    infrastructure = "infrastructure"
    application = "application"
    network = "network"
    security = "security"
    data = "data"
    unknown = "unknown"


# TRACE: FR-009, FR-010, TC-013, TC-014 — ClassificationResult output schema
class ClassificationResult(BaseModel):
    """
    Classification agent output. All fields validated before return per CDR-002.
    TRACE: FR-006, FR-009, FR-010, TC-013, TC-014, TC-015.
    """

    # Required fields
    incident_id: str
    severity: SeverityLevel
    urgency: UrgencyLevel
    category: IncidentCategory
    confidence: float
    reasoning: list[str] = Field(..., min_length=1)

    # Optional fields with defaults
    low_confidence: bool = False
    incident_summary: Optional[str] = None

    # TRACE: FR-009, TC-013 — confidence must be in [0.0, 1.0]
    @field_validator("confidence")
    @classmethod
    def validate_confidence_range(cls, value: float) -> float:
        """Enforce confidence is within [0.0, 1.0]. TRACE: FR-009, TC-013."""
        if value < 0.0 or value > 1.0:
            raise ValueError(f"confidence must be between 0.0 and 1.0, got {value}")
        return value

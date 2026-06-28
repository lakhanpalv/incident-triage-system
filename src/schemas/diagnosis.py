# TRACE: FR-013, FR-014, FR-015, TC-060, TC-061, TASK-007
# DiagnosisResult Pydantic model mirroring docs/99_schemas/diagnosis.schema.json.
# CDR-002: typed classes, no storage SDK imports, TRACE on every file and public class/function,
# functions ≤50 lines, cyclomatic complexity ≤10.

from __future__ import annotations
from enum import Enum
from pydantic import BaseModel, Field, model_validator


# TRACE: FR-015, TC-064 — affected layer controlled vocabulary; six values including unknown fallback
class AffectedLayer(str, Enum):
    """Primary system layer implicated by the diagnosis. TRACE: FR-015, TC-064."""

    infrastructure = "infrastructure"
    application = "application"
    network = "network"
    security = "security"
    data = "data"
    unknown = "unknown"


# TRACE: FR-013, FR-014, TC-061 — hypothesis with non-empty evidence requirement
class Hypothesis(BaseModel):
    """
    A single root-cause hypothesis with supporting evidence.
    evidence min_length=1 enforces TC-061: hypotheses without evidence are invalid.
    TRACE: FR-013, FR-014, TC-061.
    """

    cause: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: list[str] = Field(min_length=1)


# TRACE: FR-013, FR-014, FR-015, TC-060, TC-061, TC-062 — diagnosis agent output schema
class DiagnosisResult(BaseModel):
    """
    Diagnosis agent output. Ranked hypotheses, most likely cause, affected layer.
    TRACE: FR-013, FR-014, FR-015, TC-060, TC-061, TC-062.
    """

    incident_id: str
    hypotheses: list[Hypothesis] = Field(min_length=1)
    most_likely_cause: str
    affected_layer: AffectedLayer
    unknowns: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    low_confidence: bool = False
    diagnosis_unavailable: bool = False

    # TRACE: TC-060, FR-013, TASK-007 — sort hypotheses descending; validate most_likely_cause alignment
    @model_validator(mode="after")
    def sort_hypotheses_and_validate_most_likely(self) -> "DiagnosisResult":
        """
        Sort hypotheses by confidence descending and verify most_likely_cause matches top hypothesis.
        TRACE: TC-060, FR-013, TASK-007.
        """
        self.hypotheses.sort(key=lambda h: h.confidence, reverse=True)
        if self.most_likely_cause != self.hypotheses[0].cause:
            raise ValueError(
                f"most_likely_cause '{self.most_likely_cause}' must match "
                f"hypotheses[0].cause '{self.hypotheses[0].cause}'"
            )
        return self

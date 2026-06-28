# TRACE: FR-009, FR-006, FR-007, FR-008, TASK-012, TC-013, TC-014, TC-015
# Tests for ClassificationResult Pydantic model — classification.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/classification.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-013, FR-009
def test_valid_classification_result_instantiation():
    from src.schemas.classification import ClassificationResult
    result = ClassificationResult(
        incident_id="INC-001",
        severity="Sev1",
        urgency="Critical",
        category="infrastructure",
        confidence=0.85,
        reasoning=["High memory usage detected on primary node", "Multiple metric signals correlated"],
        low_confidence=False,
        incident_summary=None,
    )
    assert result.incident_id == "INC-001"
    assert result.confidence == 0.85
    assert result.low_confidence is False


# TRACE: TC-013, FR-009
def test_confidence_accepts_boundary_values():
    from src.schemas.classification import ClassificationResult
    for confidence_val in [0.0, 0.5, 1.0]:
        result = ClassificationResult(
            incident_id="INC-002",
            severity="Sev2",
            urgency="High",
            category="application",
            confidence=confidence_val,
            reasoning=["Test reasoning entry"],
        )
        assert result.confidence == confidence_val


# TRACE: TC-013, FR-009
def test_confidence_below_zero_raises_validation_error():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-003",
            severity="Sev1",
            urgency="Critical",
            category="infrastructure",
            confidence=-0.1,
            reasoning=["Reasoning entry"],
        )


# TRACE: TC-013, FR-009
def test_confidence_above_one_raises_validation_error():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-004",
            severity="Sev1",
            urgency="High",
            category="network",
            confidence=1.1,
            reasoning=["Reasoning entry"],
        )


# TRACE: TC-014, FR-010
def test_reasoning_must_be_non_empty_list():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-005",
            severity="Sev2",
            urgency="Medium",
            category="application",
            confidence=0.7,
            reasoning=[],  # empty list — must fail min_length=1
        )


# TRACE: TC-015, FR-009
def test_low_confidence_flag_true_when_confidence_below_threshold():
    from src.schemas.classification import ClassificationResult
    result = ClassificationResult(
        incident_id="INC-006",
        severity="Sev3",
        urgency="Low",
        category="unknown",
        confidence=0.4,
        reasoning=["Sparse signals — low confidence"],
        low_confidence=True,
    )
    assert result.low_confidence is True
    assert result.confidence < 0.7


# TRACE: TC-012, FR-008
def test_category_enum_rejects_invalid_value():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-007",
            severity="Sev1",
            urgency="High",
            category="hardware",  # not in permitted enum values
            confidence=0.8,
            reasoning=["Reasoning entry"],
        )


# TRACE: TC-010, FR-006
def test_severity_enum_rejects_invalid_value():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-008",
            severity="critical",  # lowercase — not in enum (must be Sev0/Sev1/Sev2/Sev3)
            urgency="Critical",
            category="infrastructure",
            confidence=0.9,
            reasoning=["Reasoning entry"],
        )


# TRACE: TC-011, FR-007
def test_urgency_enum_rejects_invalid_value():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-009",
            severity="Sev2",
            urgency="urgent",  # not in permitted enum (must be Critical/High/Medium/Low)
            category="application",
            confidence=0.75,
            reasoning=["Reasoning entry"],
        )


# TRACE: TC-013, FR-009
def test_missing_required_field_incident_id_raises_validation_error():
    from src.schemas.classification import ClassificationResult
    with pytest.raises(ValidationError):
        ClassificationResult(
            # incident_id missing
            severity="Sev1",
            urgency="High",
            category="infrastructure",
            confidence=0.85,
            reasoning=["Reasoning entry"],
        )

# TRACE: FR-013, FR-014, FR-015, TASK-012, TC-060, TC-061, TC-062
# Tests for DiagnosisResult Pydantic model — diagnosis.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/diagnosis.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-060, FR-013
def test_valid_diagnosis_result_instantiation():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    hypothesis = Hypothesis(
        cause="Database connection pool exhaustion",
        confidence=0.9,
        evidence=["connection_pool_size metric at 100%", "latency spike in db-service logs"],
    )
    result = DiagnosisResult(
        incident_id="INC-001",
        hypotheses=[hypothesis],
        most_likely_cause="Database connection pool exhaustion",
        affected_layer="infrastructure",
        unknowns=[],
        confidence=0.9,
        low_confidence=False,
        diagnosis_unavailable=False,
    )
    assert result.incident_id == "INC-001"
    assert result.most_likely_cause == "Database connection pool exhaustion"
    assert result.diagnosis_unavailable is False


# TRACE: TC-060, FR-013
def test_hypotheses_ordered_by_confidence_descending():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    h1 = Hypothesis(cause="Root cause A", confidence=0.9, evidence=["evidence-1"])
    h2 = Hypothesis(cause="Root cause B", confidence=0.6, evidence=["evidence-2"])
    h3 = Hypothesis(cause="Root cause C", confidence=0.3, evidence=["evidence-3"])
    result = DiagnosisResult(
        incident_id="INC-002",
        hypotheses=[h1, h2, h3],
        most_likely_cause="Root cause A",
        affected_layer="application",
        unknowns=[],
        confidence=0.9,
    )
    assert result.hypotheses[0].cause == "Root cause A"
    assert result.hypotheses[0].confidence >= result.hypotheses[1].confidence
    assert result.hypotheses[1].confidence >= result.hypotheses[2].confidence


# TRACE: TC-061, FR-014
def test_hypothesis_requires_non_empty_evidence():
    from src.schemas.diagnosis import Hypothesis
    with pytest.raises(ValidationError):
        Hypothesis(
            cause="Memory leak in auth-service",
            confidence=0.75,
            evidence=[],  # empty evidence — must fail min_length=1
        )


# TRACE: TC-062, FR-015
def test_unknowns_field_present_and_defaults_to_empty_list():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    h = Hypothesis(cause="Network packet loss", confidence=0.8, evidence=["packet loss metric"])
    result = DiagnosisResult(
        incident_id="INC-003",
        hypotheses=[h],
        most_likely_cause="Network packet loss",
        affected_layer="network",
        confidence=0.8,
    )
    assert result.unknowns == []
    assert isinstance(result.unknowns, list)


# TRACE: TC-062, FR-015
def test_unknowns_field_accepts_populated_list():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    h = Hypothesis(cause="Unknown dependency failure", confidence=0.4, evidence=["timeout signals"])
    result = DiagnosisResult(
        incident_id="INC-004",
        hypotheses=[h],
        most_likely_cause="Unknown dependency failure",
        affected_layer="unknown",
        unknowns=["Missing telemetry from upstream service", "No recent deployment data available"],
        confidence=0.4,
        low_confidence=True,
    )
    assert len(result.unknowns) == 2


# TRACE: TC-060, FR-013
def test_hypotheses_must_be_non_empty():
    from src.schemas.diagnosis import DiagnosisResult
    with pytest.raises(ValidationError):
        DiagnosisResult(
            incident_id="INC-005",
            hypotheses=[],  # empty list — must fail min_length=1
            most_likely_cause="Unknown",
            affected_layer="unknown",
            confidence=0.0,
        )


# TRACE: TC-060, FR-013
def test_affected_layer_enum_rejects_invalid_value():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    h = Hypothesis(cause="Some cause", confidence=0.5, evidence=["evidence-1"])
    with pytest.raises(ValidationError):
        DiagnosisResult(
            incident_id="INC-006",
            hypotheses=[h],
            most_likely_cause="Some cause",
            affected_layer="hardware",  # not in controlled vocabulary
            confidence=0.5,
        )


# TRACE: TC-060, FR-013
def test_diagnosis_unavailable_flag_defaults_to_false():
    from src.schemas.diagnosis import DiagnosisResult, Hypothesis
    h = Hypothesis(cause="CPU throttling", confidence=0.7, evidence=["cpu_usage metric at 95%"])
    result = DiagnosisResult(
        incident_id="INC-007",
        hypotheses=[h],
        most_likely_cause="CPU throttling",
        affected_layer="infrastructure",
        confidence=0.7,
    )
    assert result.diagnosis_unavailable is False


# TRACE: TC-061, FR-013
def test_missing_required_field_raises_validation_error():
    from src.schemas.diagnosis import DiagnosisResult
    with pytest.raises(ValidationError):
        DiagnosisResult(
            # incident_id missing
            hypotheses=[],
            most_likely_cause="Unknown",
            affected_layer="unknown",
            confidence=0.5,
        )

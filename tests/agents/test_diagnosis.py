# TRACE: FR-013, FR-014, FR-015, TASK-022, TC-060, TC-061, TC-062, TC-063,
# TC-064, TC-065, TC-066

"""
Diagnosis Agent test stubs — Gate 3 RED phase.

All tests import from src.agents.diagnosis, which does not exist yet
(created in TASK-023). Tests fail with ImportError until TASK-023 is done.

Test coverage:
  TC-060: hypotheses ranked by confidence descending; most_likely_cause matches hypotheses[0]
  TC-061: each hypothesis has non-empty evidence array
  TC-062: unknowns always present (may be empty list, not null)
  TC-063: sparse signal handling — low_confidence=True, unknowns non-empty, no fabricated values
  TC-064: affected_layer from controlled vocabulary (AffectedLayer enum)
  TC-065: cascading failure — root trigger identified, not downstream cascade
  TC-066: diagnosis failure fallback — diagnosis_unavailable=True on double LLM failure
"""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from src.llm.client import MockLLMClient
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.diagnosis import AffectedLayer, DiagnosisResult, Hypothesis
from src.schemas.incident import (
    IncidentEnvironment,
    IncidentRecord,
    IncidentSource,
)
from tests.fixtures.mock_responses import MOCK_RESPONSES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_incident(
    incident_id: str = "INC-TEST-060",
    description: str = "Database queries timing out across all services",
    service: str = "database-service",
) -> IncidentRecord:
    """Build minimal IncidentRecord for diagnosis tests. TRACE: TASK-022."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service=service,
        environment=IncidentEnvironment.production,
        description=description,
    )


def _make_classification(
    incident_id: str = "INC-TEST-060",
    severity: SeverityLevel = SeverityLevel.Sev1,
    category: IncidentCategory = IncidentCategory.infrastructure,
) -> ClassificationResult:
    """Build a ClassificationResult fixture. TRACE: TASK-022."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=UrgencyLevel.High,
        category=category,
        confidence=0.88,
        reasoning=["Elevated error rate", "PagerDuty P1 fired"],
        low_confidence=False,
    )


def _valid_diagnosis_json(
    incident_id: str = "INC-TEST-060",
    hypotheses: list[dict] | None = None,
    most_likely_cause: str = "Memory leak in payment processor",
    affected_layer: str = "application",
    unknowns: list[str] | None = None,
    confidence: float = 0.88,
    low_confidence: bool = False,
    diagnosis_unavailable: bool = False,
) -> str:
    """Return a valid JSON diagnosis response string. TRACE: TASK-022."""
    if hypotheses is None:
        hypotheses = [
            {
                "cause": "Memory leak in payment processor",
                "confidence": 0.88,
                "evidence": ["Heap usage growing 15%/min", "GC pause >500ms"],
            }
        ]
    if unknowns is None:
        unknowns = []
    return json.dumps({
        "incident_id": incident_id,
        "hypotheses": hypotheses,
        "most_likely_cause": most_likely_cause,
        "affected_layer": affected_layer,
        "unknowns": unknowns,
        "confidence": confidence,
        "low_confidence": low_confidence,
        "diagnosis_unavailable": diagnosis_unavailable,
    })


# ---------------------------------------------------------------------------
# TC-060: Hypotheses ranked descending; most_likely_cause matches hypotheses[0]
# ---------------------------------------------------------------------------

# TRACE: TC-060, FR-013, TASK-022
def test_tc_060_hypotheses_ranked_descending():
    """DiagnosisAgent returns hypotheses sorted by confidence descending."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident("INC-TEST-060")
    classification = _make_classification("INC-TEST-060")
    mock_client = MockLLMClient()

    # Provide hypotheses in wrong order — agent must sort them
    mock_client.set_default_response(
        _valid_diagnosis_json(
            incident_id="INC-TEST-060",
            hypotheses=[
                {
                    "cause": "Database connection pool exhaustion",
                    "confidence": 0.65,
                    "evidence": ["Connection timeout errors"],
                },
                {
                    "cause": "Memory leak in payment processor",
                    "confidence": 0.88,
                    "evidence": ["Heap usage growing"],
                },
            ],
            most_likely_cause="Memory leak in payment processor",
            confidence=0.88,
        )
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert isinstance(result, DiagnosisResult)
    # Hypotheses must be sorted descending by confidence
    for i in range(len(result.hypotheses) - 1):
        assert result.hypotheses[i].confidence >= result.hypotheses[i + 1].confidence
    # most_likely_cause must match top hypothesis
    assert result.most_likely_cause == result.hypotheses[0].cause


# ---------------------------------------------------------------------------
# TC-061: Each hypothesis has non-empty evidence array
# ---------------------------------------------------------------------------

# TRACE: TC-061, FR-013, TASK-022
def test_tc_061_each_hypothesis_has_evidence():
    """Every hypothesis in DiagnosisResult has at least one evidence item."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident("INC-TEST-061")
    classification = _make_classification("INC-TEST-061")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_diagnosis_json(
            incident_id="INC-TEST-061",
            hypotheses=[
                {
                    "cause": "Disk I/O saturation",
                    "confidence": 0.80,
                    "evidence": ["iowait >90%", "disk queue depth >100"],
                },
                {
                    "cause": "Network congestion",
                    "confidence": 0.60,
                    "evidence": ["Packet loss 5%"],
                },
            ],
            most_likely_cause="Disk I/O saturation",
            confidence=0.80,
        )
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    for hypothesis in result.hypotheses:
        assert len(hypothesis.evidence) >= 1


# ---------------------------------------------------------------------------
# TC-062: unknowns always present (may be empty list, not null)
# ---------------------------------------------------------------------------

# TRACE: TC-062, FR-014, TASK-022
def test_tc_062_unknowns_always_present():
    """DiagnosisResult.unknowns is always a list, never None."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident("INC-TEST-062")
    classification = _make_classification("INC-TEST-062")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_diagnosis_json("INC-TEST-062", unknowns=[])
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert result.unknowns is not None
    assert isinstance(result.unknowns, list)


# ---------------------------------------------------------------------------
# TC-063: Sparse signals — low_confidence=True, unknowns non-empty, no fabrication
# ---------------------------------------------------------------------------

# TRACE: TC-063, FR-014, TASK-022
def test_tc_063_sparse_signals_low_confidence():
    """Sparse signal incident returns low_confidence=True and non-empty unknowns."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident(
        "INC-TEST-063",
        description="Something seems wrong but no details available",
    )
    classification = _make_classification(
        "INC-TEST-063",
        category=IncidentCategory.unknown,
    )
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_diagnosis_json(
            incident_id="INC-TEST-063",
            hypotheses=[
                {
                    "cause": "Unknown root cause",
                    "confidence": 0.40,
                    "evidence": ["Insufficient telemetry"],
                }
            ],
            most_likely_cause="Unknown root cause",
            affected_layer="unknown",
            unknowns=["CPU metrics unavailable", "No trace data"],
            confidence=0.40,
            low_confidence=True,
        )
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert result.low_confidence is True
    assert len(result.unknowns) > 0
    assert result.confidence < 0.7


# ---------------------------------------------------------------------------
# TC-064: affected_layer from controlled vocabulary
# ---------------------------------------------------------------------------

# TRACE: TC-064, FR-015, TASK-022
@pytest.mark.parametrize("layer", [layer.value for layer in AffectedLayer])
def test_tc_064_affected_layer_from_enum(layer: str):
    """DiagnosisResult.affected_layer must be a valid AffectedLayer value."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident(f"INC-TEST-064-{layer}")
    classification = _make_classification(f"INC-TEST-064-{layer}")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_diagnosis_json(
            incident_id=f"INC-TEST-064-{layer}",
            affected_layer=layer,
        )
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert result.affected_layer == AffectedLayer(layer)


# ---------------------------------------------------------------------------
# TC-065: Cascading failure — root trigger identified, not downstream cascade
# ---------------------------------------------------------------------------

# TRACE: TC-065, FR-013, TASK-022
def test_tc_065_cascading_failure_root_trigger():
    """For cascading failure, most_likely_cause is the root trigger, not a downstream effect."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident(
        "INC-TEST-065",
        description="Redis OOM at T-5min; DB connections spiked; downstream services timed out",
        service="redis-cache",
    )
    classification = _make_classification("INC-TEST-065", category=IncidentCategory.data)
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_diagnosis_json(
            incident_id="INC-TEST-065",
            hypotheses=[
                {
                    "cause": "Redis cache failure causing DB overload",
                    "confidence": 0.90,
                    "evidence": [
                        "Redis OOM error at T-5min",
                        "DB connections spiked after cache miss",
                    ],
                },
                {
                    "cause": "Database primary overload (downstream effect)",
                    "confidence": 0.45,
                    "evidence": ["DB CPU at 100%"],
                },
            ],
            most_likely_cause="Redis cache failure causing DB overload",
            affected_layer="data",
            unknowns=["Initial Redis failure cause unknown"],
            confidence=0.90,
        )
    )

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert result.most_likely_cause == result.hypotheses[0].cause
    # Root trigger confidence must be higher than downstream effect
    assert result.hypotheses[0].confidence > result.hypotheses[1].confidence
    assert len(result.unknowns) > 0


# ---------------------------------------------------------------------------
# TC-066: Diagnosis failure fallback — diagnosis_unavailable=True
# ---------------------------------------------------------------------------

# TRACE: TC-066, FR-014, TASK-022
def test_tc_066_fallback_on_double_llm_failure():
    """On double LLM failure, agent returns fallback with diagnosis_unavailable=True."""
    from src.agents.diagnosis import DiagnosisAgent

    incident = _make_incident("INC-TEST-066")
    classification = _make_classification("INC-TEST-066")
    mock_client = MockLLMClient()
    # Return invalid JSON on both attempts
    mock_client.set_default_response('{"invalid": "not a diagnosis"}')

    result = DiagnosisAgent.run(incident, classification, mock_client)

    assert result.diagnosis_unavailable is True
    assert result.most_likely_cause == "Unavailable"
    assert result.hypotheses[0].cause == "Unavailable"
    assert result.hypotheses[0].confidence == 0.0

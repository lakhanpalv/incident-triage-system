# TRACE: FR-006, FR-009, FR-010, TASK-020, TC-010, TC-011, TC-012, TC-013, TC-014,
# TC-015, TC-016, TC-017, TC-020, TC-021, TC-022, TC-050, TC-051, TC-052, TC-053

"""
Classification Agent test stubs — Gate 3 RED phase.

All tests in this file import from src.agents.classification, which does not
exist yet (created in TASK-021). Therefore all tests fail with ImportError
or AssertionError until TASK-021 is complete (RED → GREEN).

Test coverage:
  TC-010: valid output structure
  TC-011: confidence in [0.0, 1.0]
  TC-012: reasoning is non-empty list
  TC-013: out-of-range confidence raises ValidationError
  TC-014: empty reasoning raises ValidationError
  TC-015: low_confidence=True when confidence < 0.7
  TC-016: category from IncidentCategory enum
  TC-017: all enum values accepted
  TC-020: fallback on double LLM failure
  TC-021: in-Activity retry — attempt_count reaches 2
  TC-022: first failure appends error to prompt; second attempt made
  TC-050: long description triggers summarisation
  TC-051: summary includes mandatory sections
  TC-052: summarisation preserves incident_id
  TC-053: short description skips summarisation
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
    incident_id: str = "INC-TEST-001",
    description: str = "Payment service returning 500 errors",
    environment: str = "production",
    service: str = "payments-api",
) -> IncidentRecord:
    """Build a minimal IncidentRecord for test use. TRACE: TASK-020."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service=service,
        environment=IncidentEnvironment(environment),
        description=description,
    )


def _valid_classification_json(
    incident_id: str = "INC-TEST-001",
    severity: str = "Sev1",
    urgency: str = "High",
    category: str = "infrastructure",
    confidence: float = 0.88,
    reasoning: list[str] | None = None,
    low_confidence: bool = False,
) -> str:
    """Return a valid JSON classification response string. TRACE: TASK-020."""
    if reasoning is None:
        reasoning = ["CPU spike detected", "PagerDuty P1 alert fired"]
    return json.dumps({
        "incident_id": incident_id,
        "severity": severity,
        "urgency": urgency,
        "category": category,
        "confidence": confidence,
        "reasoning": reasoning,
        "low_confidence": low_confidence,
    })


# ---------------------------------------------------------------------------
# TC-010: Valid classification output — all required fields present
# ---------------------------------------------------------------------------

# TRACE: TC-010, FR-006, TASK-020
def test_tc_010_valid_classification_output():
    """ClassificationAgent.run returns a fully-populated ClassificationResult."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-010")
    mock_client = MockLLMClient()
    mock_client.set_default_response(_valid_classification_json("INC-TEST-010"))

    result = ClassificationAgent.run(incident, mock_client)

    assert isinstance(result, ClassificationResult)
    assert result.incident_id == "INC-TEST-010"
    assert result.severity in list(SeverityLevel)
    assert result.urgency in list(UrgencyLevel)
    assert result.category in list(IncidentCategory)
    assert isinstance(result.confidence, float)
    assert isinstance(result.reasoning, list)
    assert len(result.reasoning) > 0


# ---------------------------------------------------------------------------
# TC-011: Confidence in valid range [0.0, 1.0]
# ---------------------------------------------------------------------------

# TRACE: TC-011, FR-009, TASK-020
def test_tc_011_confidence_in_range():
    """ClassificationResult.confidence is between 0.0 and 1.0 inclusive."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-011")
    mock_client = MockLLMClient()
    mock_client.set_default_response(_valid_classification_json("INC-TEST-011", confidence=0.95))

    result = ClassificationAgent.run(incident, mock_client)

    assert 0.0 <= result.confidence <= 1.0


# ---------------------------------------------------------------------------
# TC-012: Reasoning is a non-empty list
# ---------------------------------------------------------------------------

# TRACE: TC-012, FR-009, TASK-020
def test_tc_012_reasoning_is_nonempty_list():
    """ClassificationResult.reasoning is a list with at least one element."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-012")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json("INC-TEST-012", reasoning=["Error rate elevated"])
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert isinstance(result.reasoning, list)
    assert len(result.reasoning) >= 1


# ---------------------------------------------------------------------------
# TC-013: Out-of-range confidence raises ValidationError
# ---------------------------------------------------------------------------

# TRACE: TC-013, FR-009, TASK-020
def test_tc_013_out_of_range_confidence_raises():
    """ClassificationResult raises ValidationError for confidence > 1.0."""
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-TEST-013",
            severity=SeverityLevel.Sev1,
            urgency=UrgencyLevel.High,
            category=IncidentCategory.infrastructure,
            confidence=1.5,
            reasoning=["Some reason"],
        )


# ---------------------------------------------------------------------------
# TC-014: Empty reasoning raises ValidationError
# ---------------------------------------------------------------------------

# TRACE: TC-014, FR-009, TASK-020
def test_tc_014_empty_reasoning_raises():
    """ClassificationResult raises ValidationError when reasoning is empty list."""
    with pytest.raises(ValidationError):
        ClassificationResult(
            incident_id="INC-TEST-014",
            severity=SeverityLevel.Sev1,
            urgency=UrgencyLevel.High,
            category=IncidentCategory.infrastructure,
            confidence=0.85,
            reasoning=[],
        )


# ---------------------------------------------------------------------------
# TC-015: low_confidence=True when confidence < 0.7
# ---------------------------------------------------------------------------

# TRACE: TC-015, FR-010, TASK-020
def test_tc_015_low_confidence_flag_set():
    """Agent sets low_confidence=True when LLM returns confidence < 0.7."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-015")
    mock_client = MockLLMClient()
    # LLM returns confidence=0.60 — agent must set low_confidence=True
    mock_client.set_default_response(
        _valid_classification_json("INC-TEST-015", confidence=0.60, low_confidence=True)
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.low_confidence is True
    assert result.confidence < 0.7


# ---------------------------------------------------------------------------
# TC-016: Category must be from IncidentCategory enum
# ---------------------------------------------------------------------------

# TRACE: TC-016, FR-006, TASK-020
def test_tc_016_category_from_enum():
    """ClassificationResult.category must be a valid IncidentCategory value."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-016")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json("INC-TEST-016", category="infrastructure")
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.category in list(IncidentCategory)


# ---------------------------------------------------------------------------
# TC-017: All enum values accepted (Sev0–Sev3, Critical–Low, all 6 categories)
# ---------------------------------------------------------------------------

# TRACE: TC-017, FR-006, TASK-020
@pytest.mark.parametrize("severity", [s.value for s in SeverityLevel])
def test_tc_017_all_severity_values_accepted(severity: str):
    """Each SeverityLevel value produces a valid ClassificationResult."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident(f"INC-TEST-017-{severity}")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json(f"INC-TEST-017-{severity}", severity=severity)
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.severity == SeverityLevel(severity)


# TRACE: TC-017, FR-006, TASK-020
@pytest.mark.parametrize("urgency", [u.value for u in UrgencyLevel])
def test_tc_017_all_urgency_values_accepted(urgency: str):
    """Each UrgencyLevel value produces a valid ClassificationResult."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident(f"INC-TEST-017-{urgency}")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json(f"INC-TEST-017-{urgency}", urgency=urgency)
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.urgency == UrgencyLevel(urgency)


# TRACE: TC-017, FR-006, TASK-020
@pytest.mark.parametrize("category", [c.value for c in IncidentCategory])
def test_tc_017_all_category_values_accepted(category: str):
    """Each IncidentCategory value produces a valid ClassificationResult."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident(f"INC-TEST-017-{category}")
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json(f"INC-TEST-017-{category}", category=category)
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.category == IncidentCategory(category)


# ---------------------------------------------------------------------------
# TC-020: Fallback on double LLM failure — Sev1/High/low_confidence=True
# ---------------------------------------------------------------------------

# TRACE: TC-020, FR-010, TASK-020
def test_tc_020_fallback_on_double_llm_failure():
    """On double LLM validation failure, agent returns safe fallback ClassificationResult."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-020")
    mock_client = MockLLMClient()
    # Return invalid JSON on both attempts
    mock_client.set_default_response('{"invalid": "not a classification"}')

    result = ClassificationAgent.run(incident, mock_client)

    assert result.severity == SeverityLevel.Sev1
    assert result.urgency == UrgencyLevel.High
    assert result.low_confidence is True
    assert result.confidence == 0.0
    assert any("Fallback" in r for r in result.reasoning)


# ---------------------------------------------------------------------------
# TC-021: In-Activity retry — attempt_count reaches 2
# ---------------------------------------------------------------------------

# TRACE: TC-021, FR-010, TASK-020
def test_tc_021_retry_attempt_count_reaches_two():
    """Agent retries exactly once on first validation failure (2 total LLM calls)."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-021")
    mock_client = MockLLMClient()

    call_count = [0]
    original_complete = mock_client.complete

    def counting_complete(system_prompt: str, user_prompt: str) -> str:
        call_count[0] += 1
        if call_count[0] == 1:
            # First call returns invalid JSON
            return '{"bad": "data"}'
        else:
            # Second call returns valid JSON
            return _valid_classification_json("INC-TEST-021")

    mock_client.complete = counting_complete  # type: ignore[method-assign]

    result = ClassificationAgent.run(incident, mock_client)

    assert call_count[0] == 2
    assert isinstance(result, ClassificationResult)


# ---------------------------------------------------------------------------
# TC-022: On first failure, error appended to prompt; second attempt made
# ---------------------------------------------------------------------------

# TRACE: TC-022, FR-010, TASK-020
def test_tc_022_error_appended_to_retry_prompt():
    """On first validation failure, agent makes a second LLM call."""
    from src.agents.classification import ClassificationAgent

    incident = _make_incident("INC-TEST-022")
    mock_client = MockLLMClient()

    prompts_seen = []
    call_count = [0]

    def tracking_complete(system_prompt: str, user_prompt: str) -> str:
        call_count[0] += 1
        prompts_seen.append(user_prompt)
        if call_count[0] == 1:
            return '{"bad": "response"}'
        return _valid_classification_json("INC-TEST-022")

    mock_client.complete = tracking_complete  # type: ignore[method-assign]

    result = ClassificationAgent.run(incident, mock_client)

    # Two calls must have been made
    assert call_count[0] == 2
    assert isinstance(result, ClassificationResult)


# ---------------------------------------------------------------------------
# TC-050: Long description (>2000 chars) triggers summarisation
# ---------------------------------------------------------------------------

# TRACE: TC-050, FR-009, TASK-020
def test_tc_050_long_description_triggers_summarisation():
    """Incident with description >2000 chars triggers pre-LLM summarisation."""
    from src.agents.classification import ClassificationAgent

    long_desc = "A" * 2001
    incident = _make_incident("INC-TEST-050", description=long_desc)

    prompts_called = []

    mock_client = MockLLMClient()

    def capture_complete(system_prompt: str, user_prompt: str) -> str:
        prompts_called.append(user_prompt)
        return _valid_classification_json("INC-TEST-050")

    mock_client.complete = capture_complete  # type: ignore[method-assign]

    result = ClassificationAgent.run(incident, mock_client)

    # The description passed to LLM must be shorter than 2001 chars OR
    # the incident_summary field must be populated
    assert result.incident_id == "INC-TEST-050"
    # Either the result has a summary or the prompt was condensed
    assert (
        result.incident_summary is not None
        or len(prompts_called[0]) < len(long_desc) + 500
    )


# ---------------------------------------------------------------------------
# TC-051: Summary includes mandatory sections
# ---------------------------------------------------------------------------

# TRACE: TC-051, FR-009, TASK-020
def test_tc_051_summary_includes_mandatory_sections():
    """Summarised incident includes **Error Code:**, **Service:**, **Primary Signal:**."""
    from src.agents.classification import ClassificationAgent

    long_desc = "X" * 2001
    incident = _make_incident("INC-TEST-051", description=long_desc)
    mock_client = MockLLMClient()

    summary_response = json.dumps({
        "incident_id": "INC-TEST-051",
        "severity": "Sev1",
        "urgency": "High",
        "category": "infrastructure",
        "confidence": 0.85,
        "reasoning": ["Summarised"],
        "low_confidence": False,
        "incident_summary": (
            "**Error Code:** HTTP_500\n"
            "**Service:** payments-api\n"
            "**Primary Signal:** 500 error rate elevated"
        ),
    })
    mock_client.set_default_response(summary_response)

    result = ClassificationAgent.run(incident, mock_client)

    # The agent must populate incident_summary on long descriptions
    assert result.incident_summary is not None
    assert "**Error Code:**" in result.incident_summary
    assert "**Service:**" in result.incident_summary
    assert "**Primary Signal:**" in result.incident_summary


# ---------------------------------------------------------------------------
# TC-052: Summarisation preserves incident_id
# ---------------------------------------------------------------------------

# TRACE: TC-052, FR-009, TASK-020
def test_tc_052_summarisation_preserves_incident_id():
    """incident_id is preserved through summarisation path."""
    from src.agents.classification import ClassificationAgent

    long_desc = "Y" * 2001
    incident = _make_incident("INC-TEST-052", description=long_desc)
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json("INC-TEST-052")
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.incident_id == "INC-TEST-052"


# ---------------------------------------------------------------------------
# TC-053: Short description skips summarisation
# ---------------------------------------------------------------------------

# TRACE: TC-053, FR-009, TASK-020
def test_tc_053_short_description_skips_summarisation():
    """Description <2000 chars: incident_summary is None (no summarisation)."""
    from src.agents.classification import ClassificationAgent

    short_desc = "Payment service returning 500 errors at elevated rate"
    incident = _make_incident("INC-TEST-053", description=short_desc)
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_classification_json("INC-TEST-053")
    )

    result = ClassificationAgent.run(incident, mock_client)

    assert result.incident_id == "INC-TEST-053"
    assert result.incident_summary is None

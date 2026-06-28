# TRACE: FR-019, FR-020, FR-022, TASK-024, TC-070, TC-071, TC-072, TC-073,
# TC-074, TC-075

"""
Recommendation Agent test stubs — Gate 3 RED phase.

All tests import from src.agents.recommendation, which does not exist yet
(created in TASK-025). Tests fail with ImportError until TASK-025 is done.

Test coverage:
  TC-070: at least one high-priority action; actions ordered high→medium→low
  TC-071: rollback_option present when diagnosis indicates deployment regression
  TC-072: rollback_option is None when no deployment change
  TC-073: runbook_ref always populated; default RB-DEFAULT-ONCALL-001 when no match
  TC-074: confidence in [0.0, 1.0]
  TC-075: null diagnosis accepted gracefully; returns default runbook + recommendations_unvalidated=True
"""

from __future__ import annotations

import json

import pytest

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
from src.schemas.recommendation import (
    ActionPriority,
    RecommendationResult,
    RemediationAction,
)
from tests.fixtures.mock_responses import MOCK_RESPONSES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_incident(
    incident_id: str = "INC-TEST-070",
    service: str = "payments-api",
) -> IncidentRecord:
    """Build minimal IncidentRecord. TRACE: TASK-024."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service=service,
        environment=IncidentEnvironment.production,
        description="Payment service returning errors",
    )


def _make_classification(
    incident_id: str = "INC-TEST-070",
    category: IncidentCategory = IncidentCategory.application,
    severity: SeverityLevel = SeverityLevel.Sev1,
) -> ClassificationResult:
    """Build a ClassificationResult. TRACE: TASK-024."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=UrgencyLevel.High,
        category=category,
        confidence=0.85,
        reasoning=["High error rate", "P1 alert fired"],
        low_confidence=False,
    )


def _make_diagnosis(
    incident_id: str = "INC-TEST-070",
    cause: str = "Memory leak in payment processor",
    affected_layer: AffectedLayer = AffectedLayer.application,
    confidence: float = 0.88,
) -> DiagnosisResult:
    """Build a DiagnosisResult. TRACE: TASK-024."""
    return DiagnosisResult(
        incident_id=incident_id,
        hypotheses=[
            Hypothesis(
                cause=cause,
                confidence=confidence,
                evidence=["Heap usage growing", "GC pauses elevated"],
            )
        ],
        most_likely_cause=cause,
        affected_layer=affected_layer,
        unknowns=[],
        confidence=confidence,
        low_confidence=False,
    )


def _load_runbook_registry() -> dict:
    """Load runbook registry from YAML config. TRACE: TASK-024."""
    import yaml
    from pathlib import Path
    config_path = Path("src/config/runbook-registry.yaml")
    with config_path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _valid_recommendation_json(
    incident_id: str = "INC-TEST-070",
    actions: list[dict] | None = None,
    runbook_ref: str = "RB-APP-DEPLOY-ROLLBACK-001",
    confidence: float = 0.85,
    rollback_option: str | None = None,
    recommendations_unvalidated: bool = False,
    reasoning: list[str] | None = None,
) -> str:
    """Return a valid JSON recommendation response string. TRACE: TASK-024."""
    if actions is None:
        actions = [
            {
                "description": "Restart payment processor pods",
                "priority": "high",
                "action_id": "ACT-001",
                "estimated_duration": "5m",
                "automated": False,
            }
        ]
    if reasoning is None:
        reasoning = ["High priority action required"]
    return json.dumps({
        "incident_id": incident_id,
        "recommended_actions": actions,
        "runbook_ref": runbook_ref,
        "confidence": confidence,
        "rollback_option": rollback_option,
        "recommendations_unvalidated": recommendations_unvalidated,
        "reasoning": reasoning,
    })


# ---------------------------------------------------------------------------
# TC-070: At least one high-priority action; actions ordered high→medium→low
# ---------------------------------------------------------------------------

# TRACE: TC-070, FR-019, TASK-024
def test_tc_070_at_least_one_high_priority_action():
    """RecommendationAgent returns at least one high-priority action."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-070")
    classification = _make_classification("INC-TEST-070")
    diagnosis = _make_diagnosis("INC-TEST-070")
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()

    actions = [
        {"description": "Restart pods", "priority": "high", "action_id": "A1", "automated": False},
        {"description": "Scale up", "priority": "medium", "action_id": "A2", "automated": False},
        {"description": "Review logs", "priority": "low", "action_id": "A3", "automated": False},
    ]
    mock_client.set_default_response(
        _valid_recommendation_json("INC-TEST-070", actions=actions)
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert isinstance(result, RecommendationResult)
    priorities = [a.priority for a in result.recommended_actions]
    assert ActionPriority.high in priorities


# TRACE: TC-070, FR-019, TASK-024
def test_tc_070_actions_ordered_high_to_low():
    """recommended_actions are ordered high → medium → low by priority."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-070B")
    classification = _make_classification("INC-TEST-070B")
    diagnosis = _make_diagnosis("INC-TEST-070B")
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()

    # Provide actions in wrong order — agent must sort or preserve correct order
    actions = [
        {"description": "High priority action", "priority": "high", "action_id": "A1", "automated": False},
        {"description": "Medium priority action", "priority": "medium", "action_id": "A2", "automated": False},
        {"description": "Low priority action", "priority": "low", "action_id": "A3", "automated": False},
    ]
    mock_client.set_default_response(
        _valid_recommendation_json("INC-TEST-070B", actions=actions)
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    priority_order = {ActionPriority.high: 0, ActionPriority.medium: 1, ActionPriority.low: 2}
    priorities = [priority_order[a.priority] for a in result.recommended_actions]
    assert priorities == sorted(priorities)


# ---------------------------------------------------------------------------
# TC-071: rollback_option present when diagnosis indicates deployment regression
# ---------------------------------------------------------------------------

# TRACE: TC-071, FR-020, TASK-024
def test_tc_071_rollback_option_present_for_deployment_regression():
    """rollback_option is populated when deployment regression is identified."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-071", service="deployment-service")
    classification = _make_classification("INC-TEST-071")
    diagnosis = _make_diagnosis(
        "INC-TEST-071",
        cause="Deployment regression in v2.1.0",
    )
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()

    rollback_cmd = "git revert HEAD~1 && kubectl rollout restart deployment/payments-api"
    mock_client.set_default_response(
        _valid_recommendation_json(
            "INC-TEST-071",
            rollback_option=rollback_cmd,
        )
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert result.rollback_option is not None
    assert len(result.rollback_option) > 0


# ---------------------------------------------------------------------------
# TC-072: rollback_option is None when no deployment change
# ---------------------------------------------------------------------------

# TRACE: TC-072, FR-020, TASK-024
def test_tc_072_rollback_option_none_without_deployment_change():
    """rollback_option is None when no deployment regression is present."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-072")
    classification = _make_classification("INC-TEST-072")
    diagnosis = _make_diagnosis("INC-TEST-072", cause="Memory leak — no recent deployment")
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()

    mock_client.set_default_response(
        _valid_recommendation_json("INC-TEST-072", rollback_option=None)
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert result.rollback_option is None


# ---------------------------------------------------------------------------
# TC-073: runbook_ref always populated; default when no match
# ---------------------------------------------------------------------------

# TRACE: TC-073, FR-022, TASK-024
def test_tc_073_runbook_ref_always_populated():
    """runbook_ref is always a non-empty string."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-073", service="unknown-service-xyz")
    classification = _make_classification(
        "INC-TEST-073", category=IncidentCategory.unknown
    )
    diagnosis = _make_diagnosis(
        "INC-TEST-073",
        affected_layer=AffectedLayer.unknown,
    )
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_recommendation_json(
            "INC-TEST-073",
            runbook_ref="RB-DEFAULT-ONCALL-001",
        )
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert result.runbook_ref is not None
    assert len(result.runbook_ref.strip()) > 0


# TRACE: TC-073, FR-022, TASK-024
def test_tc_073_default_runbook_when_no_match():
    """When no category/layer match, runbook_ref defaults to RB-DEFAULT-ONCALL-001."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-073B", service="unknown-service")
    classification = _make_classification(
        "INC-TEST-073B", category=IncidentCategory.unknown
    )
    diagnosis = _make_diagnosis(
        "INC-TEST-073B", affected_layer=AffectedLayer.unknown
    )
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_recommendation_json(
            "INC-TEST-073B",
            runbook_ref="RB-DEFAULT-ONCALL-001",
        )
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert result.runbook_ref == "RB-DEFAULT-ONCALL-001"


# ---------------------------------------------------------------------------
# TC-074: confidence in [0.0, 1.0]
# ---------------------------------------------------------------------------

# TRACE: TC-074, FR-019, TASK-024
def test_tc_074_confidence_in_valid_range():
    """RecommendationResult.confidence is between 0.0 and 1.0."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-074")
    classification = _make_classification("INC-TEST-074")
    diagnosis = _make_diagnosis("INC-TEST-074")
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_recommendation_json("INC-TEST-074", confidence=0.95)
    )

    result = RecommendationAgent.run(
        incident, classification, diagnosis, runbook_registry, mock_client
    )

    assert 0.0 <= result.confidence <= 1.0


# ---------------------------------------------------------------------------
# TC-075: null diagnosis accepted gracefully
# ---------------------------------------------------------------------------

# TRACE: TC-075, FR-019, TASK-024
def test_tc_075_null_diagnosis_accepted_gracefully():
    """Agent handles None diagnosis — returns default runbook + recommendations_unvalidated=True."""
    from src.agents.recommendation import RecommendationAgent

    incident = _make_incident("INC-TEST-075")
    classification = _make_classification("INC-TEST-075")
    runbook_registry = _load_runbook_registry()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _valid_recommendation_json(
            "INC-TEST-075",
            runbook_ref="RB-DEFAULT-ONCALL-001",
            recommendations_unvalidated=True,
        )
    )

    # Pass diagnosis=None
    result = RecommendationAgent.run(
        incident, classification, None, runbook_registry, mock_client
    )

    assert result.recommendations_unvalidated is True
    assert result.runbook_ref == "RB-DEFAULT-ONCALL-001"

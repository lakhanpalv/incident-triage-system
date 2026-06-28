# TRACE: FR-019, FR-020, FR-021, FR-022, TASK-012, TC-070, TC-071, TC-072
# Tests for RecommendationResult Pydantic model — recommendation.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/recommendation.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-070, FR-019
def test_valid_recommendation_result_instantiation():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(
        description="Scale out payments-api deployment to 10 replicas",
        priority="high",
    )
    result = RecommendationResult(
        incident_id="INC-001",
        recommended_actions=[action],
        rollback_option=None,
        runbook_ref="RB-APP-SCALE-001",
        confidence=0.88,
        recommendations_unvalidated=False,
    )
    assert result.incident_id == "INC-001"
    assert result.runbook_ref == "RB-APP-SCALE-001"
    assert result.recommendations_unvalidated is False


# TRACE: TC-070, FR-019
def test_recommended_actions_must_be_non_empty():
    from src.schemas.recommendation import RecommendationResult
    with pytest.raises(ValidationError):
        RecommendationResult(
            incident_id="INC-002",
            recommended_actions=[],  # empty list — must fail min_length=1
            rollback_option=None,
            runbook_ref="RB-DEFAULT-ONCALL-001",
            confidence=0.5,
        )


# TRACE: TC-070, FR-019
def test_at_least_one_high_priority_action_required():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    # All actions are medium — validator should reject (no high-priority action)
    actions = [
        RemediationAction(description="Check error logs", priority="medium"),
        RemediationAction(description="Notify on-call team", priority="low"),
    ]
    with pytest.raises(ValidationError):
        RecommendationResult(
            incident_id="INC-003",
            recommended_actions=actions,
            rollback_option=None,
            runbook_ref="RB-APP-001",
            confidence=0.6,
        )


# TRACE: TC-071, FR-021
def test_rollback_option_populated_when_deployment_regression():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(description="Rollback service to v2.1.0", priority="high")
    result = RecommendationResult(
        incident_id="INC-004",
        recommended_actions=[action],
        rollback_option="Rollback payments-api to version 2.1.0",
        runbook_ref="RB-APP-ROLLBACK-001",
        confidence=0.9,
    )
    assert result.rollback_option is not None
    assert "rollback" in result.rollback_option.lower()


# TRACE: TC-072, FR-021
def test_rollback_option_is_none_when_no_deployment_regression():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(description="Restart service pods", priority="high")
    result = RecommendationResult(
        incident_id="INC-005",
        recommended_actions=[action],
        rollback_option=None,
        runbook_ref="RB-INFRA-RESTART-001",
        confidence=0.75,
    )
    assert result.rollback_option is None


# TRACE: TC-070, FR-022
def test_runbook_ref_must_be_non_empty():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(description="Investigate root cause", priority="high")
    with pytest.raises(ValidationError):
        RecommendationResult(
            incident_id="INC-006",
            recommended_actions=[action],
            rollback_option=None,
            runbook_ref="",  # empty string — must be rejected
            confidence=0.7,
        )


# TRACE: TC-070, FR-019
def test_action_priority_enum_rejects_invalid_value():
    from src.schemas.recommendation import RemediationAction
    with pytest.raises(ValidationError):
        RemediationAction(
            description="Some action",
            priority="critical",  # not in enum (must be high/medium/low)
        )


# TRACE: TC-070, FR-023
def test_confidence_out_of_range_raises_validation_error():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(description="Scale database connections", priority="high")
    with pytest.raises(ValidationError):
        RecommendationResult(
            incident_id="INC-007",
            recommended_actions=[action],
            rollback_option=None,
            runbook_ref="RB-DB-SCALE-001",
            confidence=1.5,  # out of range — must be [0.0, 1.0]
        )


# TRACE: TC-070, FR-019
def test_recommendations_unvalidated_flag_defaults_to_false():
    from src.schemas.recommendation import RecommendationResult, RemediationAction
    action = RemediationAction(description="Check connectivity", priority="high")
    result = RecommendationResult(
        incident_id="INC-008",
        recommended_actions=[action],
        rollback_option=None,
        runbook_ref="RB-NET-CONN-001",
        confidence=0.8,
    )
    assert result.recommendations_unvalidated is False

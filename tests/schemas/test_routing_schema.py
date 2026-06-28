# TRACE: FR-025, FR-024, FR-026, FR-027, TASK-012, TC-080, TC-081, TC-082
# Tests for RoutingResult Pydantic model — routing.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/routing.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-082, FR-025
def test_valid_routing_result_instantiation():
    from src.schemas.routing import RoutingResult
    result = RoutingResult(
        incident_id="INC-001",
        target_team="app-ops",
        escalation_level="L1",
        escalation_mode="autonomous",
        routing_confidence="high",
        routing_fallback=False,
        routing_reasoning=["Service payments-api mapped to app-ops team"],
    )
    assert result.incident_id == "INC-001"
    assert result.target_team == "app-ops"
    assert result.routing_fallback is False


# TRACE: TC-082, FR-025
def test_target_team_must_be_non_empty():
    from src.schemas.routing import RoutingResult
    with pytest.raises(ValidationError):
        RoutingResult(
            incident_id="INC-002",
            target_team="",  # empty string — must be rejected
            escalation_level="L2",
            escalation_mode="blocking",
            routing_confidence="medium",
            routing_fallback=False,
        )


# TRACE: TC-081, FR-030
def test_routing_result_has_no_priority_field():
    from src.schemas.routing import RoutingResult
    result = RoutingResult(
        incident_id="INC-003",
        target_team="network-ops",
        escalation_level="SEV_ESCALATION",
        escalation_mode="blocking",
        routing_confidence="high",
        routing_fallback=False,
    )
    assert not hasattr(result, "priority"), "priority field must not exist in RoutingResult (BR-006)"


# TRACE: TC-082, FR-024
def test_escalation_level_rejects_invalid_value():
    from src.schemas.routing import RoutingResult
    with pytest.raises(ValidationError):
        RoutingResult(
            incident_id="INC-004",
            target_team="app-ops",
            escalation_level="L3",  # not in enum (must be SEV_ESCALATION, L2, L1)
            escalation_mode="autonomous",
            routing_confidence="low",
            routing_fallback=False,
        )


# TRACE: TC-082, FR-024
def test_escalation_level_accepts_all_three_valid_values():
    from src.schemas.routing import RoutingResult
    for level in ["SEV_ESCALATION", "L2", "L1"]:
        result = RoutingResult(
            incident_id=f"INC-{level}",
            target_team="default-oncall",
            escalation_level=level,
            escalation_mode="autonomous",
            routing_confidence="low",
            routing_fallback=True,
        )
        assert result.escalation_level.value == level or result.escalation_level == level


# TRACE: TC-082, FR-025
def test_escalation_mode_rejects_invalid_value():
    from src.schemas.routing import RoutingResult
    with pytest.raises(ValidationError):
        RoutingResult(
            incident_id="INC-005",
            target_team="security-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="manual",  # not in enum (must be blocking/non_blocking/degraded/autonomous)
            routing_confidence="high",
            routing_fallback=False,
        )


# TRACE: TC-082, FR-025
def test_routing_fallback_defaults_to_false():
    from src.schemas.routing import RoutingResult
    result = RoutingResult(
        incident_id="INC-006",
        target_team="database-ops",
        escalation_level="L2",
        escalation_mode="non_blocking",
        routing_confidence="medium",
    )
    assert result.routing_fallback is False


# TRACE: TC-082, FR-025
def test_routing_reasoning_defaults_to_empty_list():
    from src.schemas.routing import RoutingResult
    result = RoutingResult(
        incident_id="INC-007",
        target_team="app-ops",
        escalation_level="L1",
        escalation_mode="autonomous",
        routing_confidence="high",
    )
    assert result.routing_reasoning == []


# TRACE: TC-082, FR-025
def test_missing_required_field_raises_validation_error():
    from src.schemas.routing import RoutingResult
    with pytest.raises(ValidationError):
        RoutingResult(
            # incident_id missing
            target_team="app-ops",
            escalation_level="L1",
            escalation_mode="autonomous",
            routing_confidence="high",
        )

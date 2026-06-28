# TRACE: FR-043, FR-044, FR-047, TASK-012, TC-134, TC-135
# Tests for HITLActionEvent and HITLOverrideFields Pydantic models — hitl.py schema.
# RED phase: these tests fail with ImportError until src/schemas/hitl.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-134, FR-043
def test_valid_hitl_approve_action_instantiation():
    from src.schemas.hitl import HITLActionEvent
    event = HITLActionEvent(
        incident_id="INC-001",
        timestamp="2026-06-25T10:05:00Z",
        action="approve",
        approver_id="user-123",
        approver_email="responder@example.com",
        override_fields=None,
    )
    assert event.incident_id == "INC-001"
    assert event.action == "approve" or event.action.value == "approve"
    assert event.override_fields is None


# TRACE: TC-134, FR-043
def test_valid_hitl_override_action_with_severity():
    from src.schemas.hitl import HITLActionEvent, HITLOverrideFields
    override = HITLOverrideFields(severity="Sev0")
    event = HITLActionEvent(
        incident_id="INC-002",
        timestamp="2026-06-25T10:06:00Z",
        action="override",
        approver_id="user-456",
        approver_email="commander@example.com",
        override_fields=override,
    )
    assert event.action == "override" or event.action.value == "override"
    assert event.override_fields is not None


# TRACE: TC-134, FR-043
def test_action_enum_rejects_invalid_value():
    from src.schemas.hitl import HITLActionEvent
    with pytest.raises(ValidationError):
        HITLActionEvent(
            incident_id="INC-003",
            timestamp="2026-06-25T10:07:00Z",
            action="complete",  # not in enum (must be approve/override/escalate)
            approver_id="user-789",
            approver_email="responder@example.com",
        )


# TRACE: TC-134, FR-043
def test_override_action_with_all_null_fields_raises_validation_error():
    from src.schemas.hitl import HITLActionEvent, HITLOverrideFields
    # All override fields are None — override action with no actual changes must be rejected (BR-012)
    all_null_override = HITLOverrideFields(
        severity=None,
        urgency=None,
        category=None,
        target_team=None,
        escalation_level=None,
        escalation_mode=None,
    )
    with pytest.raises(ValidationError):
        HITLActionEvent(
            incident_id="INC-004",
            timestamp="2026-06-25T10:08:00Z",
            action="override",
            approver_id="user-001",
            approver_email="commander@example.com",
            override_fields=all_null_override,
        )


# TRACE: TC-134, FR-043
def test_hitl_override_fields_contains_only_bounded_fields():
    from src.schemas.hitl import HITLOverrideFields
    # The six bounded overridable fields must exist
    override = HITLOverrideFields(
        severity="Sev1",
        urgency="High",
        category="security",
        target_team="security-ops",
        escalation_level="SEV_ESCALATION",
        escalation_mode="blocking",
    )
    assert override.severity == "Sev1" or override.severity is not None
    assert override.urgency == "High" or override.urgency is not None
    # incident_id and timestamp must NOT be present as fields on HITLOverrideFields
    assert not hasattr(override, "incident_id"), "incident_id must not be overridable (BR-012)"
    assert not hasattr(override, "timestamp"), "timestamp must not be overridable (BR-012)"


# TRACE: TC-134, FR-043
def test_incident_id_is_not_an_overridable_field():
    from src.schemas.hitl import HITLOverrideFields
    # Attempting to pass incident_id to HITLOverrideFields must be rejected
    with pytest.raises((ValidationError, TypeError)):
        HITLOverrideFields(incident_id="TAMPERED")  # must fail — not a defined field


# TRACE: TC-135, FR-043
def test_valid_escalate_action():
    from src.schemas.hitl import HITLActionEvent
    event = HITLActionEvent(
        incident_id="INC-005",
        timestamp="2026-06-25T10:09:00Z",
        action="escalate",
        approver_id="user-999",
        approver_email="escalation@example.com",
    )
    assert event.action == "escalate" or event.action.value == "escalate"


# TRACE: TC-134, FR-043
def test_missing_required_field_incident_id_raises_validation_error():
    from src.schemas.hitl import HITLActionEvent
    with pytest.raises(ValidationError):
        HITLActionEvent(
            # incident_id missing
            timestamp="2026-06-25T10:10:00Z",
            action="approve",
            approver_id="user-001",
            approver_email="responder@example.com",
        )


# TRACE: TC-134, FR-043
def test_missing_required_field_timestamp_raises_validation_error():
    from src.schemas.hitl import HITLActionEvent
    with pytest.raises(ValidationError):
        HITLActionEvent(
            incident_id="INC-006",
            # timestamp missing
            action="approve",
            approver_id="user-002",
            approver_email="responder@example.com",
        )

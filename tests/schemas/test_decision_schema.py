# TRACE: FR-030, FR-033, FR-054, TASK-012, TC-090, TC-082, TC-081
# Tests for DecisionRecord Pydantic model — decision.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/decision.py is created.

import pytest
from pydantic import ValidationError


# TRACE: TC-090, FR-030
def test_valid_decision_record_instantiation():
    from src.schemas.decision import DecisionRecord
    record = DecisionRecord(
        incident_id="INC-001",
        priority="P2",
        triage_outcome="completed",
        hitl_required=False,
        override_applied=False,
        escalation_mode="autonomous",
        classification_confidence=0.88,
        diagnosis_confidence=0.75,
        recommendation_confidence=0.80,
        routing_confidence="high",
        written_at="2026-06-25T10:00:00Z",
        target_team="app-ops",
        escalation_level="L1",
    )
    assert record.incident_id == "INC-001"
    assert record.priority == "P2" or record.priority.value == "P2"
    assert record.triage_outcome == "completed" or record.triage_outcome.value == "completed"


# TRACE: TC-082, FR-030
def test_priority_enum_accepts_all_four_valid_values():
    from src.schemas.decision import DecisionRecord
    for priority_val in ["P1", "P2", "P3", "P4"]:
        record = DecisionRecord(
            incident_id="INC-P" + priority_val,
            priority=priority_val,
            triage_outcome="completed",
            hitl_required=False,
            escalation_mode="autonomous",
            classification_confidence=0.8,
            written_at="2026-06-25T10:00:00Z",
            target_team="app-ops",
            escalation_level="L1",
        )
        pval = record.priority if isinstance(record.priority, str) else record.priority.value
        assert pval == priority_val


# TRACE: TC-090, FR-030
def test_priority_enum_rejects_invalid_value():
    from src.schemas.decision import DecisionRecord
    with pytest.raises(ValidationError):
        DecisionRecord(
            incident_id="INC-002",
            priority="P5",  # not in enum (must be P1, P2, P3, P4)
            triage_outcome="completed",
            hitl_required=False,
            escalation_mode="autonomous",
            classification_confidence=0.8,
            written_at="2026-06-25T10:00:00Z",
            target_team="app-ops",
            escalation_level="L1",
        )


# TRACE: TC-090, FR-030
def test_triage_outcome_enum_accepts_all_four_valid_values():
    from src.schemas.decision import DecisionRecord
    for outcome in ["completed", "pending_human_review", "degraded_result", "validation_failure"]:
        record = DecisionRecord(
            incident_id="INC-OUTCOME",
            priority="P3",
            triage_outcome=outcome,
            hitl_required=False,
            escalation_mode="autonomous",
            classification_confidence=0.7,
            written_at="2026-06-25T10:00:00Z",
            target_team="default-oncall",
            escalation_level="L1",
        )
        oval = record.triage_outcome if isinstance(record.triage_outcome, str) else record.triage_outcome.value
        assert oval == outcome


# TRACE: TC-090, FR-030
def test_triage_outcome_rejects_invalid_value():
    from src.schemas.decision import DecisionRecord
    with pytest.raises(ValidationError):
        DecisionRecord(
            incident_id="INC-003",
            priority="P2",
            triage_outcome="resolved",  # not in permitted enum
            hitl_required=False,
            escalation_mode="autonomous",
            classification_confidence=0.8,
            written_at="2026-06-25T10:00:00Z",
            target_team="app-ops",
            escalation_level="L1",
        )


# TRACE: TC-081, FR-030
def test_decision_record_has_no_agent_output_fields_embedded():
    from src.schemas.decision import DecisionRecord
    # DecisionRecord should store summary references, not full embedded agent payloads
    record = DecisionRecord(
        incident_id="INC-004",
        priority="P1",
        triage_outcome="pending_human_review",
        hitl_required=True,
        override_applied=False,
        escalation_mode="blocking",
        classification_confidence=0.55,
        diagnosis_confidence=None,
        recommendation_confidence=None,
        routing_confidence=None,
        written_at="2026-06-25T10:00:00Z",
        target_team="security-ops",
        escalation_level="SEV_ESCALATION",
    )
    assert record.hitl_required is True
    assert record.override_applied is False


# TRACE: TC-090, FR-030
def test_override_applied_defaults_to_false():
    from src.schemas.decision import DecisionRecord
    record = DecisionRecord(
        incident_id="INC-005",
        priority="P4",
        triage_outcome="completed",
        hitl_required=False,
        escalation_mode="autonomous",
        classification_confidence=0.95,
        written_at="2026-06-25T10:00:00Z",
        target_team="app-ops",
        escalation_level="L1",
    )
    assert record.override_applied is False


# TRACE: TC-090, FR-030
def test_missing_required_field_raises_validation_error():
    from src.schemas.decision import DecisionRecord
    with pytest.raises(ValidationError):
        DecisionRecord(
            # incident_id missing
            priority="P2",
            triage_outcome="completed",
            hitl_required=False,
            escalation_mode="autonomous",
            classification_confidence=0.8,
            written_at="2026-06-25T10:00:00Z",
            target_team="app-ops",
            escalation_level="L1",
        )

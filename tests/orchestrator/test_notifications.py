# TRACE: TC-160, TC-161, TC-162, TC-163, TC-164, TC-165, TC-166, TC-167, TC-168,
#        FR-066, FR-039, FR-042, FR-067, TASK-037
# Gate 3 RED — NotificationPublisher test stubs.
# All tests in this file are expected to FAIL until TASK-038 (publisher.py) is implemented.
# CDR-002: TRACE comments on every file and public function; typed fixtures.
# CDR-001 STRICT: No azure.eventhub imports in this test file — mock client only.

"""
Notification Publisher test stubs — Gate 3 RED phase.

These tests exercise src.notifications.publisher.NotificationPublisher, which
does not exist yet (created in TASK-038). All tests fail with ImportError until
TASK-038 is implemented.

The NotificationPublisher is tested by injecting a MockNotificationClient so
that no real Azure Event Hub connection is required in tests.

Test coverage:
  TC-160: all five event types are emitted across five scenarios
  TC-161: routing_fallback=True included in Triage_Decision_Completed payload
  TC-162: dashboard_url constructed as {DASHBOARD_BASE_URL}/incidents/{incident_id}
  TC-163: DASHBOARD_BASE_URL missing → EnvironmentError raised at construction
  TC-164: emit_hitl_timeout_escalation() payload correctness
  TC-165: emit_correction_event() changed_fields list
  TC-166: emit_degraded_mode_activated() payload
  TC-167: degraded_mode_activated NOT emitted when HITL override fires (correction event instead)
  TC-168: all five methods callable with valid DecisionRecord input
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any
from unittest.mock import patch

import pytest

from src.schemas.decision import DecisionRecord, Priority, TriageOutcome
from src.schemas.routing import EscalationMode, RoutingConfidence


# ---------------------------------------------------------------------------
# Mock Event Hub client — injected into publisher; no azure.eventhub import
# ---------------------------------------------------------------------------

class MockNotificationClient:
    """Test double for NotificationClientProtocol.

    Records all events sent for assertion. Thread-unsafe by design — tests are
    single-threaded.

    TRACE: TC-160, FR-066, TASK-037.
    """

    def __init__(self) -> None:
        # TRACE: TC-160 — record all sent events for assertion
        self.sent_events: list[dict[str, Any]] = []

    def send_event(self, event_type: str, payload: dict[str, Any]) -> None:
        """Record *payload* under *event_type*. TRACE: TC-160, TASK-037."""
        self.sent_events.append({"event_type": event_type, "payload": payload})


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# TRACE: TC-160, TC-168, TASK-037
@pytest.fixture()
def mock_client() -> MockNotificationClient:
    """Return a fresh MockNotificationClient. TRACE: TC-160, TASK-037."""
    return MockNotificationClient()


# TRACE: TC-160, TC-168, TASK-037
@pytest.fixture()
def decision_record() -> DecisionRecord:
    """Return a minimal valid DecisionRecord for notification tests. TRACE: TC-160, TASK-037."""
    return DecisionRecord(
        incident_id="INC-TEST-001",
        priority=Priority.P2,
        triage_outcome=TriageOutcome.completed,
        hitl_required=False,
        escalation_mode=EscalationMode.non_blocking,
        classification_confidence=0.88,
        written_at=datetime(2026, 6, 27, 10, 0, 0, tzinfo=timezone.utc),
        target_team="app-ops",
        escalation_level="L2",
        routing_confidence=RoutingConfidence.high,
    )


# TRACE: TC-160, TC-168, TASK-037
@pytest.fixture()
def publisher_with_env(mock_client: MockNotificationClient, monkeypatch: pytest.MonkeyPatch):
    """Construct NotificationPublisher with DASHBOARD_BASE_URL set. TRACE: TC-162, TASK-037."""
    monkeypatch.setenv("DASHBOARD_BASE_URL", "https://dashboard.example.com")
    from src.notifications.publisher import NotificationPublisher
    return NotificationPublisher(client=mock_client)


# ---------------------------------------------------------------------------
# TC-160: all five event types emitted
# ---------------------------------------------------------------------------

# TRACE: TC-160, FR-066, TASK-037
def test_tc_160_all_five_event_types_emitted(
    publisher_with_env,
    mock_client: MockNotificationClient,
    decision_record: DecisionRecord,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TC-160: all five event-type methods produce send_event() calls.

    Verifies that NotificationPublisher exposes all five emission methods and
    that each produces exactly one event in the mock client's sent_events list.

    TRACE: TC-160, FR-066, TASK-037.
    """
    publisher = publisher_with_env

    publisher.emit_triage_completed(decision_record, routing_fallback=False)
    publisher.emit_hitl_review_required(
        incident_id="INC-TEST-001",
        priority="P2",
        escalation_level="L2",
        hitl_mode="non_blocking",
    )
    publisher.emit_hitl_timeout_escalation(
        incident_id="INC-TEST-001",
        timeout_elapsed_seconds=300,
        new_escalation_level="SEV_ESCALATION",
    )
    publisher.emit_correction_event(
        incident_id="INC-TEST-001",
        changed_fields=["severity", "target_team"],
        superseded_at="2026-06-27T10:05:00Z",
    )
    publisher.emit_degraded_mode_activated(
        incident_id="INC-TEST-001",
        priority="P2",
        severity="Sev1",
        urgency="High",
        target_team="app-ops",
        escalation_level="L2",
        timestamp="2026-06-27T10:00:00Z",
    )

    event_types = [e["event_type"] for e in mock_client.sent_events]
    assert "Triage_Decision_Completed" in event_types
    assert "HITL_Review_Required" in event_types
    assert "HITL_Timeout_Escalation" in event_types
    assert "Correction_Applied" in event_types
    assert "Degraded_Mode_Activated" in event_types
    assert len(mock_client.sent_events) == 5


# ---------------------------------------------------------------------------
# TC-161: routing_fallback=True included in Triage_Decision_Completed payload
# ---------------------------------------------------------------------------

# TRACE: TC-161, FR-039, TASK-037
def test_tc_161_routing_fallback_in_triage_completed_payload(
    publisher_with_env,
    mock_client: MockNotificationClient,
    decision_record: DecisionRecord,
) -> None:
    """TC-161: routing_fallback=True is present in Triage_Decision_Completed payload.

    When routing_fallback=True is passed to emit_triage_completed(), the
    event payload must include 'routing_fallback: true'.

    TRACE: TC-161, FR-039, TASK-037.
    """
    publisher_with_env.emit_triage_completed(decision_record, routing_fallback=True)

    assert len(mock_client.sent_events) == 1
    event = mock_client.sent_events[0]
    assert event["event_type"] == "Triage_Decision_Completed"
    assert event["payload"]["routing_fallback"] is True


# ---------------------------------------------------------------------------
# TC-162: dashboard_url constructed from DASHBOARD_BASE_URL env var
# ---------------------------------------------------------------------------

# TRACE: TC-162, FR-042, TASK-037
def test_tc_162_dashboard_url_constructed_correctly(
    publisher_with_env,
    mock_client: MockNotificationClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TC-162: dashboard_url = {DASHBOARD_BASE_URL}/incidents/{incident_id}.

    emit_hitl_review_required() must construct the URL from the env var.

    TRACE: TC-162, FR-042, TASK-037.
    """
    publisher_with_env.emit_hitl_review_required(
        incident_id="INC-TEST-999",
        priority="P1",
        escalation_level="SEV_ESCALATION",
        hitl_mode="blocking",
    )

    assert len(mock_client.sent_events) == 1
    payload = mock_client.sent_events[0]["payload"]
    assert payload["dashboard_url"] == "https://dashboard.example.com/incidents/INC-TEST-999"


# ---------------------------------------------------------------------------
# TC-163: DASHBOARD_BASE_URL missing → EnvironmentError
# ---------------------------------------------------------------------------

# TRACE: TC-163, FR-042, TASK-037
def test_tc_163_missing_dashboard_base_url_raises_environment_error(
    mock_client: MockNotificationClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TC-163: constructing NotificationPublisher without DASHBOARD_BASE_URL raises EnvironmentError.

    The error must surface at construction time (startup check), not at
    first method call.

    TRACE: TC-163, FR-042, TASK-037.
    """
    monkeypatch.delenv("DASHBOARD_BASE_URL", raising=False)

    with pytest.raises(EnvironmentError, match="DASHBOARD_BASE_URL"):
        from src.notifications.publisher import NotificationPublisher
        NotificationPublisher(client=mock_client)


# ---------------------------------------------------------------------------
# TC-164: emit_hitl_timeout_escalation() payload correctness
# ---------------------------------------------------------------------------

# TRACE: TC-164, FR-067, TASK-037
def test_tc_164_hitl_timeout_escalation_payload(
    publisher_with_env,
    mock_client: MockNotificationClient,
) -> None:
    """TC-164: emit_hitl_timeout_escalation() includes all required payload fields.

    Required fields: incident_id, timeout_elapsed_seconds, new_escalation_level.

    TRACE: TC-164, FR-067, TASK-037.
    """
    publisher_with_env.emit_hitl_timeout_escalation(
        incident_id="INC-TIMEOUT-001",
        timeout_elapsed_seconds=600,
        new_escalation_level="SEV_ESCALATION",
    )

    assert len(mock_client.sent_events) == 1
    payload = mock_client.sent_events[0]["payload"]
    assert payload["incident_id"] == "INC-TIMEOUT-001"
    assert payload["timeout_elapsed_seconds"] == 600
    assert payload["new_escalation_level"] == "SEV_ESCALATION"


# ---------------------------------------------------------------------------
# TC-165: emit_correction_event() includes changed_fields list
# ---------------------------------------------------------------------------

# TRACE: TC-165, FR-066, TASK-037
def test_tc_165_correction_event_changed_fields(
    publisher_with_env,
    mock_client: MockNotificationClient,
) -> None:
    """TC-165: emit_correction_event() payload includes the changed_fields list.

    TRACE: TC-165, FR-066, TASK-037.
    """
    changed = ["severity", "target_team", "priority"]
    publisher_with_env.emit_correction_event(
        incident_id="INC-CORR-001",
        changed_fields=changed,
        superseded_at="2026-06-27T11:00:00Z",
    )

    assert len(mock_client.sent_events) == 1
    payload = mock_client.sent_events[0]["payload"]
    assert payload["incident_id"] == "INC-CORR-001"
    assert payload["changed_fields"] == changed
    assert payload["superseded_at"] == "2026-06-27T11:00:00Z"


# ---------------------------------------------------------------------------
# TC-166: emit_degraded_mode_activated() payload
# ---------------------------------------------------------------------------

# TRACE: TC-166, FR-066, TASK-037
def test_tc_166_degraded_mode_activated_payload(
    publisher_with_env,
    mock_client: MockNotificationClient,
) -> None:
    """TC-166: emit_degraded_mode_activated() payload includes all required fields.

    Required: incident_id, priority, severity, urgency, target_team,
              escalation_level, timestamp.

    TRACE: TC-166, FR-066, TASK-037.
    """
    publisher_with_env.emit_degraded_mode_activated(
        incident_id="INC-DEG-001",
        priority="P2",
        severity="Sev1",
        urgency="High",
        target_team="infra-ops",
        escalation_level="L2",
        timestamp="2026-06-27T09:00:00Z",
    )

    assert len(mock_client.sent_events) == 1
    payload = mock_client.sent_events[0]["payload"]
    assert payload["incident_id"] == "INC-DEG-001"
    assert payload["priority"] == "P2"
    assert payload["severity"] == "Sev1"
    assert payload["urgency"] == "High"
    assert payload["target_team"] == "infra-ops"
    assert payload["escalation_level"] == "L2"
    assert payload["timestamp"] == "2026-06-27T09:00:00Z"


# ---------------------------------------------------------------------------
# TC-167: degraded_mode_activated NOT emitted on HITL override
# ---------------------------------------------------------------------------

# TRACE: TC-167, FR-039, TASK-037
def test_tc_167_degraded_not_emitted_on_hitl_override(
    publisher_with_env,
    mock_client: MockNotificationClient,
    decision_record: DecisionRecord,
) -> None:
    """TC-167: when HITL override fires, emit_correction_event — NOT degraded_mode_activated.

    The caller (orchestrator) is responsible for calling the right method. This
    test verifies that after emit_correction_event(), only one Correction_Applied
    event is recorded and no Degraded_Mode_Activated event is present.

    TRACE: TC-167, FR-039, TASK-037.
    """
    publisher_with_env.emit_correction_event(
        incident_id="INC-OVERRIDE-001",
        changed_fields=["severity"],
        superseded_at="2026-06-27T10:30:00Z",
    )

    event_types = [e["event_type"] for e in mock_client.sent_events]
    assert "Correction_Applied" in event_types
    assert "Degraded_Mode_Activated" not in event_types
    assert len(mock_client.sent_events) == 1


# ---------------------------------------------------------------------------
# TC-168: all five methods callable with valid DecisionRecord input
# ---------------------------------------------------------------------------

# TRACE: TC-168, FR-066, TASK-037
def test_tc_168_all_methods_callable_with_valid_decision_record(
    publisher_with_env,
    mock_client: MockNotificationClient,
    decision_record: DecisionRecord,
) -> None:
    """TC-168: all five methods accept valid inputs without raising exceptions.

    This is a smoke test verifying the public API surface is complete and
    does not raise on well-formed inputs.

    TRACE: TC-168, FR-066, TASK-037.
    """
    # Should not raise
    publisher_with_env.emit_triage_completed(decision_record, routing_fallback=False)
    publisher_with_env.emit_hitl_review_required(
        incident_id=decision_record.incident_id,
        priority=decision_record.priority.value,
        escalation_level=decision_record.escalation_level,
        hitl_mode=decision_record.escalation_mode.value,
    )
    publisher_with_env.emit_hitl_timeout_escalation(
        incident_id=decision_record.incident_id,
        timeout_elapsed_seconds=120,
        new_escalation_level="SEV_ESCALATION",
    )
    publisher_with_env.emit_correction_event(
        incident_id=decision_record.incident_id,
        changed_fields=["priority"],
        superseded_at="2026-06-27T10:00:00Z",
    )
    publisher_with_env.emit_degraded_mode_activated(
        incident_id=decision_record.incident_id,
        priority=decision_record.priority.value,
        severity="Sev1",
        urgency="High",
        target_team=decision_record.target_team,
        escalation_level=decision_record.escalation_level,
        timestamp="2026-06-27T10:00:00Z",
    )

    assert len(mock_client.sent_events) == 5

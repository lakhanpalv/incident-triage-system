# TRACE: CDR-002, TASK-033a

"""
MockOrchestratorContext — test double for OrchestratorContext Protocol.

Pre-configure return values per activity name. Records all call_activity()
invocations so tests can make assertions on call sequence and count.

Usage::

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", classification_result)
    ctx.register_activity("diagnose", diagnosis_result)
    ctx.set_external_event({"action": "approve", "approver_id": "user-1"})

    result = runtime_handle_incident(incident_id, repo, llm, routing, runbooks, ctx)

    # Assert call sequence
    assert ctx.activity_calls[0][0] == "classify"
    assert len([n for n, _ in ctx.activity_calls if n == "classify"]) == 1

CDR-002 compliance:
  - TRACE comments on every file and public class/function
  - No Azure SDK imports
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


# TRACE: CDR-002, TASK-033a — test double for OrchestratorContext
class MockOrchestratorContext:
    """Test double for OrchestratorContext Protocol.

    Pre-configure return values per activity name via register_activity().
    Records all call_activity() invocations in activity_calls for assertion.

    NOT for production use.

    TRACE: CDR-002, TASK-033a.
    """

    def __init__(self) -> None:
        # TRACE: CDR-002 — pre-configured responses keyed by activity name
        self._activity_responses: dict[str, Any] = {}
        # TRACE: CDR-002 — pre-configured external event response (HITL approval)
        self._external_event_response: Any = None
        # TRACE: CDR-002 — ordered list of (activity_name, input_) for assertion
        self.activity_calls: list[tuple[str, Any]] = []
        # TRACE: CDR-002, TASK-035 — ordered list of (event_name, instance_id, data) for assertion
        self.raised_events: list[tuple[str, str, Any]] = []

    # TRACE: CDR-002, TASK-033a — register a canned response for an activity name
    def register_activity(self, name: str, response: Any) -> None:
        """Pre-configure the return value for a named activity.

        Args:
            name:     Activity name (e.g. "classify", "diagnose").
            response: Value returned by call_activity() for this name.
                      May be a Pydantic model, dict, None, or any type.

        TRACE: CDR-002, TASK-033a.
        """
        self._activity_responses[name] = response

    # TRACE: CDR-002, TASK-033a — set external event payload (HITL approval)
    def set_external_event(self, response: Any) -> None:
        """Pre-configure the payload returned by wait_for_external_event().

        Args:
            response: Payload returned when the orchestrator waits for an event.

        TRACE: CDR-002, TASK-033a.
        """
        self._external_event_response = response

    # TRACE: CDR-002, TASK-033a — record invocation and return pre-configured response
    def call_activity(self, name: str, input_: Any) -> Any:
        """Record this invocation and return the pre-configured response.

        Args:
            name:   Activity function name.
            input_: Activity input payload.

        Returns:
            Pre-configured response, or None if none registered.

        TRACE: CDR-002, TASK-033a.
        """
        self.activity_calls.append((name, input_))
        return self._activity_responses.get(name)

    # TRACE: CDR-002, TASK-033a — return pre-configured external event payload
    def wait_for_external_event(self, name: str) -> Any:
        """Return the pre-configured external event payload immediately.

        In production this blocks until the event arrives. In tests it
        returns immediately with the pre-configured payload (or None).

        Args:
            name: Event name (e.g. "HumanApproval").

        Returns:
            Pre-configured event payload.

        TRACE: CDR-002, TASK-033a.
        """
        return self._external_event_response

    # TRACE: CDR-002, TASK-033a — return immediately (no actual wait)
    def create_timer(self, fire_at: datetime) -> Any:
        """Return immediately — no actual timer created in tests.

        Args:
            fire_at: Ignored in test context.

        Returns:
            None (timer is a no-op in test mode).

        TRACE: CDR-002, TASK-033a.
        """
        return None

    # TRACE: CDR-002, TASK-035 — record raise_event call for assertion
    def raise_event(self, instance_id: str, event_name: str, data: Any) -> None:
        """Record this raise_event call in raised_events for assertion.

        Args:
            instance_id: Orchestration instance ID.
            event_name:  Event name (e.g. "HumanApproval").
            data:        Event payload dict.

        TRACE: CDR-002, TASK-035.
        """
        self.raised_events.append((event_name, instance_id, data))

    # TRACE: CDR-002, TASK-033a — return current UTC time
    def get_current_utc_datetime(self) -> datetime:
        """Return the current UTC datetime.

        Args: None.

        Returns:
            Current UTC datetime (datetime.now(tz=timezone.utc)).

        TRACE: CDR-002, TASK-033a.
        """
        return datetime.now(tz=timezone.utc)

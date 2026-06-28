# TRACE: CDR-001, CDR-002, TASK-033a

"""
OrchestratorContext Protocol — abstraction over Azure Durable Functions context.

Defines the minimal interface the orchestrator needs from its execution context,
making runtime_handle_incident() fully testable without the azure-durable-functions
package installed (CDR-002 item 3: no storage SDK imports outside designated modules).

The real Azure Functions adapter in function_app.py wraps the actual DurableOrchestration
context to satisfy this protocol. Tests use MockOrchestratorContext from tests/fixtures/.

CDR-002 compliance:
  - TRACE comments on every file and public class/function
  - No Azure SDK imports in this file
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol, runtime_checkable


# TRACE: CDR-002, TASK-033a — OrchestratorContext Protocol for Durable Functions context
@runtime_checkable
class OrchestratorContext(Protocol):
    """Protocol for Durable Functions orchestration context.

    The orchestrator depends on this protocol, not on concrete Azure SDK types.
    This enables testing without azure-durable-functions installed (CDR-002).

    Implementations:
      - MockOrchestratorContext (tests/fixtures/) — test double
      - Azure Functions adapter in function_app.py — production wrapper

    TRACE: CDR-002, TASK-033a.
    """

    # TRACE: CDR-002, TASK-033a — activity function invocation
    def call_activity(self, name: str, input_: Any) -> Any:
        """Invoke an activity function and return its result synchronously.

        In production (Azure Durable Functions) this yields until the activity
        completes. In tests (MockOrchestratorContext) it returns a pre-configured
        value immediately.

        Args:
            name:   Name of the activity function to invoke.
            input_: Input payload to pass to the activity (typically a dict).

        Returns:
            Activity result (type depends on activity).

        TRACE: CDR-002, TASK-033a.
        """
        ...

    # TRACE: CDR-002, TASK-033a — external event wait (HITL approval)
    def wait_for_external_event(self, name: str) -> Any:
        """Wait for an external event with the given name.

        Used for HITL blocking mode: waits for "HumanApproval" event.
        In tests returns a pre-configured payload immediately.

        Args:
            name: Event name (e.g. "HumanApproval").

        Returns:
            Event payload dict.

        TRACE: CDR-002, TASK-033a.
        """
        ...

    # TRACE: CDR-002, TASK-033a — durable timer (HITL timeout)
    def create_timer(self, fire_at: datetime) -> Any:
        """Create a durable timer that fires at the given UTC datetime.

        Used for HITL timeout logic. In tests returns immediately (no wait).

        Args:
            fire_at: UTC datetime when the timer should fire.

        Returns:
            Timer task (implementation-specific).

        TRACE: CDR-002, TASK-033a.
        """
        ...

    # TRACE: CDR-002, TASK-033a — current UTC time from orchestrator clock
    def get_current_utc_datetime(self) -> datetime:
        """Return the current UTC datetime from the orchestration context.

        In Azure Durable Functions this is the replay-safe deterministic clock.
        In tests returns datetime.utcnow().

        Returns:
            Current UTC datetime.

        TRACE: CDR-002, TASK-033a.
        """
        ...

    # TRACE: CDR-002, TASK-035 — raise an external event on a running orchestration instance
    def raise_event(self, instance_id: str, event_name: str, data: Any) -> None:
        """Raise an external event on the named orchestration instance.

        Used by the HITL API to signal a human decision back into the running
        orchestration (e.g. HumanApproval). In production this calls the Durable
        Functions management API. In tests it is recorded for assertion.

        Args:
            instance_id: The durable orchestration instance ID.
            event_name:  Name of the event (e.g. "HumanApproval").
            data:        Event payload (typically a dict serialised from HITLActionEvent).

        TRACE: CDR-002, TASK-035.
        """
        ...

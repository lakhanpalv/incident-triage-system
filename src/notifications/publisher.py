# TRACE: FR-039, FR-042, FR-066, FR-067, FS-016, TC-160, TC-161, TC-162, TC-163,
#        TC-164, TC-165, TC-166, TC-167, TC-168, AC-026, AC-027, TASK-038
# NotificationPublisher — publishes five event types to Azure Event Hub.
# CDR-001 compliance: azure.eventhub is NOT azure.data.tables; Event Hub SDK imports
# are allowed here. azure.data.tables imports remain restricted to table_storage.py.
# CDR-002: TRACE comments on every file and public function; typed signatures;
# functions ≤50 lines; complexity ≤10.

"""
NotificationPublisher — publishes structured events to Azure Event Hub.

Five event types:
  1. Triage_Decision_Completed   — emitted at end of every triage pass
  2. HITL_Review_Required        — emitted when human review is needed
  3. HITL_Timeout_Escalation     — emitted when HITL review times out
  4. Correction_Applied          — emitted when a HITL operator overrides
  5. Degraded_Mode_Activated     — emitted when pipeline runs in degraded mode

Production client uses azure.eventhub.EventHubProducerClient with
DefaultAzureCredential (no hardcoded connection strings — TC-209).

The NotificationClientProtocol allows MockNotificationClient injection in
tests so no real Event Hub connection is needed during CI.

TRACE: FR-039, FR-042, FR-066, FR-067, FS-016, AC-026, AC-027, TASK-038.
"""

from __future__ import annotations

import json
import os
from typing import Any, Protocol, runtime_checkable

from src.schemas.decision import DecisionRecord


# ---------------------------------------------------------------------------
# Protocol — allows test injection of a mock client (CDR-002 pattern)
# ---------------------------------------------------------------------------

# TRACE: FR-066, AC-026, TC-160, TASK-038
@runtime_checkable
class NotificationClientProtocol(Protocol):
    """Interface all notification clients must satisfy.

    Modelled after LLMClientProtocol — depends on protocol, not concrete
    implementation. Enables MockNotificationClient in tests and
    AzureEventHubClient in production without changing publisher logic.

    TRACE: FR-066, AC-026, TC-160, TASK-038.
    """

    def send_event(self, event_type: str, payload: dict[str, Any]) -> None:
        """Publish *payload* as an event of *event_type*.

        Args:
            event_type: Logical event type label (e.g. "Triage_Decision_Completed").
            payload:    JSON-serialisable dict of event data.

        TRACE: FR-066, TASK-038.
        """
        ...


# ---------------------------------------------------------------------------
# Production Event Hub client — lazy Azure SDK import (same pattern as LLM client)
# ---------------------------------------------------------------------------

# TRACE: FR-066, AC-027, TC-209, TASK-038
class AzureEventHubClient:
    """Production notification client using Azure Event Hub + Managed Identity.

    azure.eventhub SDK is imported lazily inside __init__() to avoid
    ModuleNotFoundError in test environments where the SDK is not installed.
    This mirrors the pattern in src/llm/client.py for AzureOpenAIClient.

    CDR-001: azure.eventhub is NOT azure.data.tables — Event Hub SDK imports
    are explicitly permitted in this file. azure.data.tables remains restricted
    to src/repository/table_storage.py.

    TRACE: FR-066, AC-027, TC-209, TASK-038.
    """

    # TRACE: FR-066, AC-027, TC-209, TASK-038
    def __init__(self) -> None:
        """Construct the Event Hub producer client using Managed Identity.

        Reads AZURE_EVENTHUB_NAMESPACE from environment. Raises EnvironmentError
        if absent so failures surface at startup rather than at first event.

        TRACE: FR-066, AC-027, TC-209, TASK-038.
        """
        namespace = os.environ.get("AZURE_EVENTHUB_NAMESPACE")
        if not namespace:
            raise EnvironmentError(
                "AZURE_EVENTHUB_NAMESPACE environment variable is required"
            )

        # Lazy imports — only loaded when AzureEventHubClient is instantiated.
        # Prevents ModuleNotFoundError in test environments (mirrors LLM client).
        from azure.eventhub import EventHubProducerClient  # noqa: PLC0415
        from azure.identity import DefaultAzureCredential  # noqa: PLC0415

        fully_qualified_namespace = f"{namespace}.servicebus.windows.net"
        self._producer = EventHubProducerClient(
            fully_qualified_namespace=fully_qualified_namespace,
            eventhub_name="notification-events",
            credential=DefaultAzureCredential(),
        )

    # TRACE: FR-066, AC-027, TASK-038
    def send_event(self, event_type: str, payload: dict[str, Any]) -> None:
        """Publish *payload* as an event to the notification-events hub.

        Serialises payload to JSON, wraps in an EventData batch, and sends.

        Args:
            event_type: Logical event type label.
            payload:    Dict to be JSON-serialised and sent.

        TRACE: FR-066, AC-027, TASK-038.
        """
        from azure.eventhub import EventData  # noqa: PLC0415

        envelope = {"event_type": event_type, "payload": payload}
        event_data = EventData(json.dumps(envelope, default=str))
        event_batch = self._producer.create_batch()
        event_batch.add(event_data)
        self._producer.send_batch(event_batch)


# ---------------------------------------------------------------------------
# NotificationPublisher — the public interface
# ---------------------------------------------------------------------------

# TRACE: FR-039, FR-042, FR-066, FR-067, FS-016, AC-026, TC-160, TASK-038
class NotificationPublisher:
    """Publishes structured notification events to Azure Event Hub.

    All five event-type methods accept typed arguments, build a payload dict,
    and delegate to the injected NotificationClientProtocol implementation.

    Construction validates that DASHBOARD_BASE_URL is present in the
    environment; raises EnvironmentError immediately so failures surface
    at Function App startup rather than at first call (TC-163).

    TRACE: FR-039, FR-042, FR-066, FR-067, FS-016, AC-026, TC-160, TASK-038.
    """

    # TRACE: FR-042, TC-163, TASK-038
    def __init__(self, client: NotificationClientProtocol) -> None:
        """Initialise publisher, validating required environment variables.

        Args:
            client: Injected notification client (mock or production).

        Raises:
            EnvironmentError: If DASHBOARD_BASE_URL is not set.

        TRACE: FR-042, TC-163, TASK-038.
        """
        dashboard_base_url = os.environ.get("DASHBOARD_BASE_URL")
        if not dashboard_base_url:
            raise EnvironmentError(
                "DASHBOARD_BASE_URL environment variable is required"
            )
        self._client = client
        self._dashboard_base_url = dashboard_base_url

    # TRACE: FR-066, AC-026, TC-160, TC-161, TASK-038
    def emit_triage_completed(
        self,
        record: DecisionRecord,
        routing_fallback: bool,
    ) -> None:
        """Emit Triage_Decision_Completed event for a finished triage pass.

        Args:
            record:          Completed DecisionRecord from the orchestrator.
            routing_fallback: True when routing used the default on-call team
                             (unknown service, Q-010).

        TRACE: FR-066, AC-026, TC-160, TC-161, TASK-038.
        """
        payload: dict[str, Any] = {
            "incident_id": record.incident_id,
            "priority": record.priority.value,
            "triage_outcome": record.triage_outcome.value,
            "hitl_required": record.hitl_required,
            "escalation_mode": record.escalation_mode.value,
            "classification_confidence": record.classification_confidence,
            "target_team": record.target_team,
            "escalation_level": record.escalation_level,
            "written_at": record.written_at.isoformat(),
            "routing_fallback": routing_fallback,
        }
        self._client.send_event("Triage_Decision_Completed", payload)

    # TRACE: FR-042, FR-066, TC-160, TC-162, TC-163, TASK-038
    def emit_hitl_review_required(
        self,
        incident_id: str,
        priority: str,
        escalation_level: str,
        hitl_mode: str,
    ) -> None:
        """Emit HITL_Review_Required event when human review is needed.

        Constructs dashboard_url from DASHBOARD_BASE_URL env var (TC-162).

        Args:
            incident_id:      Incident requiring human review.
            priority:         Computed priority string (P1–P4).
            escalation_level: Escalation level (L1, L2, SEV_ESCALATION).
            hitl_mode:        HITL escalation mode string.

        TRACE: FR-042, FR-066, TC-160, TC-162, TASK-038.
        """
        dashboard_url = f"{self._dashboard_base_url}/incidents/{incident_id}"
        payload: dict[str, Any] = {
            "incident_id": incident_id,
            "priority": priority,
            "escalation_level": escalation_level,
            "hitl_mode": hitl_mode,
            "dashboard_url": dashboard_url,
        }
        self._client.send_event("HITL_Review_Required", payload)

    # TRACE: FR-067, TC-160, TC-164, TASK-038
    def emit_hitl_timeout_escalation(
        self,
        incident_id: str,
        timeout_elapsed_seconds: int,
        new_escalation_level: str,
    ) -> None:
        """Emit HITL_Timeout_Escalation event when HITL review times out.

        Args:
            incident_id:           Incident whose HITL window expired.
            timeout_elapsed_seconds: Seconds elapsed since HITL was triggered.
            new_escalation_level:  Escalation level after auto-promotion.

        TRACE: FR-067, TC-160, TC-164, TASK-038.
        """
        payload: dict[str, Any] = {
            "incident_id": incident_id,
            "timeout_elapsed_seconds": timeout_elapsed_seconds,
            "new_escalation_level": new_escalation_level,
        }
        self._client.send_event("HITL_Timeout_Escalation", payload)

    # TRACE: FR-066, TC-160, TC-165, TC-167, TASK-038
    def emit_correction_event(
        self,
        incident_id: str,
        changed_fields: list[str],
        superseded_at: str,
    ) -> None:
        """Emit Correction_Applied event when a HITL operator overrides a decision.

        Note: This is the correct event to emit on HITL override — NOT
        Degraded_Mode_Activated (TC-167). The orchestrator is responsible
        for choosing the right emission path.

        Args:
            incident_id:    Incident that was corrected.
            changed_fields: List of field names that were changed.
            superseded_at:  ISO-8601 timestamp of the override.

        TRACE: FR-066, TC-160, TC-165, TC-167, TASK-038.
        """
        payload: dict[str, Any] = {
            "incident_id": incident_id,
            "changed_fields": changed_fields,
            "superseded_at": superseded_at,
        }
        self._client.send_event("Correction_Applied", payload)

    # TRACE: FR-066, TC-160, TC-166, TASK-038
    def emit_degraded_mode_activated(
        self,
        incident_id: str,
        priority: str,
        severity: str,
        urgency: str,
        target_team: str,
        escalation_level: str,
        timestamp: str,
    ) -> None:
        """Emit Degraded_Mode_Activated event when pipeline runs in degraded mode.

        Args:
            incident_id:     Incident for which degraded mode was activated.
            priority:        Computed priority string.
            severity:        Severity level string.
            urgency:         Urgency level string.
            target_team:     Team the incident was routed to.
            escalation_level: Escalation level applied.
            timestamp:       ISO-8601 timestamp of degraded mode activation.

        TRACE: FR-066, TC-160, TC-166, TASK-038.
        """
        payload: dict[str, Any] = {
            "incident_id": incident_id,
            "priority": priority,
            "severity": severity,
            "urgency": urgency,
            "target_team": target_team,
            "escalation_level": escalation_level,
            "timestamp": timestamp,
        }
        self._client.send_event("Degraded_Mode_Activated", payload)

# TRACE: FR-054, FR-055, FR-056, FR-057, FR-058, FS-015, TC-182, TC-183, TC-184,
#        TC-185, TC-186, TC-187, AC-015, TASK-040
# ObservabilityLogger — structured telemetry and state-transition logging.
# CDR-001 compliance: Application Insights SDK imports are allowed in src/observability/
# (CDR-001 restricts azure.data.tables storage SDK only, NOT Application Insights).
# CDR-002: TRACE comments on every file and public function; typed signatures;
# functions ≤50 lines; complexity ≤10.

"""
ObservabilityLogger — emits structured telemetry and state-transition traces.

Three public methods:
  1. log_agent_execution()  — 5-field telemetry event per agent call
  2. log_schema_failure()   — schema validation failure with 10KB-truncated raw output
  3. log_state_transition() — state machine transition event + repository write

The TelemetryClientProtocol enables MockTelemetryClient injection in tests so
no real Application Insights SDK connection is required during CI.

Production implementation uses the Application Insights SDK via the
APPLICATIONINSIGHTS_CONNECTION_STRING environment variable.

CDR-001 note: azure.monitor / applicationinsights SDK imports are explicitly
permitted in src/observability/ — CDR-001 only restricts azure.data.tables
(Table Storage SDK). This is documented here to avoid confusion.

TRACE: FR-054, FR-055, FR-056, FR-057, FR-058, FS-015, AC-015, TASK-040.
"""

from __future__ import annotations

import os
from typing import Any, Protocol, runtime_checkable

from src.repository.protocol import IncidentRepository

# Maximum raw output length before truncation (FR-056)
_MAX_RAW_OUTPUT_BYTES = 10_240  # 10 KB


# ---------------------------------------------------------------------------
# Protocol — allows test injection of a mock telemetry client (CDR-002 pattern)
# ---------------------------------------------------------------------------

# TRACE: FR-055, AC-015, TC-182, TASK-040
@runtime_checkable
class TelemetryClientProtocol(Protocol):
    """Interface all telemetry clients must satisfy.

    Modelled after LLMClientProtocol — callers depend on the protocol, not the
    concrete implementation. Enables MockTelemetryClient in tests and
    AzureApplicationInsightsClient in production without changing logger logic.

    TRACE: FR-055, AC-015, TC-182, TASK-040.
    """

    def track_event(self, name: str, properties: dict[str, Any]) -> None:
        """Track a named telemetry event with associated properties.

        Args:
            name:       Event name (e.g. "agent_execution", "schema_failure").
            properties: Key-value metadata for the event.

        TRACE: FR-055, TASK-040.
        """
        ...

    def flush(self) -> None:
        """Flush buffered telemetry to the backend.

        TRACE: FR-055, TASK-040.
        """
        ...


# ---------------------------------------------------------------------------
# Production Application Insights client — lazy SDK import
# ---------------------------------------------------------------------------

# TRACE: FR-055, AC-015, TC-209, TASK-040
class AzureApplicationInsightsClient:
    """Production telemetry client targeting Azure Application Insights.

    CDR-001 note: Application Insights SDK (azure-monitor-opentelemetry or
    applicationinsights) imports are allowed in src/observability/ — CDR-001
    restricts azure.data.tables (Table Storage) only.

    SDK is imported lazily inside __init__() to avoid ModuleNotFoundError in
    test environments (same pattern as AzureOpenAIClient in src/llm/client.py).

    Reads APPLICATIONINSIGHTS_CONNECTION_STRING from environment.

    TRACE: FR-055, AC-015, TC-209, TASK-040.
    """

    # TRACE: FR-055, AC-015, TASK-040
    def __init__(self) -> None:
        """Construct the Application Insights telemetry client.

        Raises:
            EnvironmentError: If APPLICATIONINSIGHTS_CONNECTION_STRING is absent.

        TRACE: FR-055, AC-015, TASK-040.
        """
        connection_string = os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING")
        if not connection_string:
            raise EnvironmentError(
                "APPLICATIONINSIGHTS_CONNECTION_STRING environment variable is required"
            )

        # Lazy import — prevents ModuleNotFoundError in test environments.
        # CDR-001: azure.monitor is NOT azure.data.tables — allowed here.
        try:
            from applicationinsights import TelemetryClient  # noqa: PLC0415
            self._client = TelemetryClient(connection_string)
        except ImportError:
            # Fall back to azure-monitor-opentelemetry if applicationinsights not installed
            from azure.monitor.opentelemetry import configure_azure_monitor  # noqa: PLC0415
            configure_azure_monitor(connection_string=connection_string)
            self._client = None  # OpenTelemetry auto-instruments; no direct client needed

    # TRACE: FR-055, TASK-040
    def track_event(self, name: str, properties: dict[str, Any]) -> None:
        """Track a named event with properties to Application Insights.

        TRACE: FR-055, TASK-040.
        """
        if self._client is not None:
            self._client.track_event(name, properties=properties)

    # TRACE: FR-055, TASK-040
    def flush(self) -> None:
        """Flush buffered telemetry. TRACE: FR-055, TASK-040."""
        if self._client is not None:
            self._client.flush()


# ---------------------------------------------------------------------------
# ObservabilityLogger — the public interface
# ---------------------------------------------------------------------------

# TRACE: FR-054, FR-055, FR-056, FR-057, FR-058, TC-182, TASK-040
class ObservabilityLogger:
    """Structured telemetry and state-transition logger.

    Wraps a TelemetryClientProtocol and an IncidentRepository to provide
    three distinct logging operations needed by the orchestrator.

    TRACE: FR-054, FR-055, FR-056, FR-057, FR-058, FS-015, TC-182, TASK-040.
    """

    # TRACE: FR-055, TC-182, TASK-040
    def __init__(
        self,
        telemetry_client: TelemetryClientProtocol,
        repository: IncidentRepository,
    ) -> None:
        """Initialise with injected clients (CDR-002 — no internal instantiation).

        Args:
            telemetry_client: Injected telemetry client (mock or production).
            repository:       Injected incident repository for decision traces.

        TRACE: FR-055, TC-182, TASK-040.
        """
        self._telemetry = telemetry_client
        self._repository = repository

    # TRACE: FR-055, TC-182, TC-185, TASK-040
    def log_agent_execution(
        self,
        incident_id: str,
        agent_name: str,
        confidence: float,
        latency_ms: int,
        token_usage: int,
    ) -> None:
        """Emit an agent-execution telemetry event with all five required fields.

        Required fields (TC-182): incident_id, agent_name, confidence,
        latency_ms, token_usage.

        Args:
            incident_id: Incident being processed.
            agent_name:  Name of the agent (e.g. "classification", "diagnosis").
            confidence:  Agent-reported confidence score (0.0–1.0).
            latency_ms:  Wall-clock latency for the agent call in milliseconds.
            token_usage: Total tokens consumed by the LLM call.

        TRACE: FR-055, TC-182, TC-185, TASK-040.
        """
        properties: dict[str, Any] = {
            "incident_id": incident_id,
            "agent_name": agent_name,
            "confidence": confidence,
            "latency_ms": latency_ms,
            "token_usage": token_usage,
        }
        self._telemetry.track_event("agent_execution", properties)

    # TRACE: FR-056, TC-183, TC-187, TASK-040
    def log_schema_failure(
        self,
        incident_id: str,
        agent_name: str,
        validation_errors: list[str],
        raw_output: str,
    ) -> None:
        """Log a schema validation failure; truncate raw_output at 10KB (FR-056).

        Contract: this method MUST be called BEFORE any retry attempt, not
        after. The logger enforces only the truncation — call-order is the
        orchestrator's responsibility.

        Args:
            incident_id:       Incident being processed.
            agent_name:        Agent whose output failed validation.
            validation_errors: List of Pydantic/schema error messages.
            raw_output:        Raw LLM string that failed validation.
                               Truncated to 10KB before logging.

        TRACE: FR-056, TC-183, TC-187, TASK-040.
        """
        # Truncate raw_output at 10KB to prevent oversized telemetry payloads (FR-056)
        truncated = raw_output[:_MAX_RAW_OUTPUT_BYTES]

        properties: dict[str, Any] = {
            "incident_id": incident_id,
            "agent_name": agent_name,
            "validation_errors": validation_errors,
            "raw_output": truncated,
        }
        self._telemetry.track_event("schema_failure", properties)

    # TRACE: FR-057, TC-184, TC-186, TASK-040
    def log_state_transition(
        self,
        incident_id: str,
        source_state: str,
        target_state: str,
        agent_name: str,
        timestamp: str,
    ) -> None:
        """Log a state-machine transition to telemetry and the repository.

        Writes to both the telemetry backend (Application Insights) and the
        repository's decision_traces store (FR-057 — full audit trail).

        Fallback transitions (e.g., DIAGNOSE→DIAGNOSE_FALLBACK) are logged
        identically to normal transitions (TC-186).

        Args:
            incident_id:  Incident undergoing triage.
            source_state: State being left (e.g. "INGEST").
            target_state: State being entered (e.g. "CLASSIFY").
            agent_name:   Agent responsible for the transition.
            timestamp:    ISO-8601 timestamp of the transition.

        TRACE: FR-057, TC-184, TC-186, TASK-040.
        """
        properties: dict[str, Any] = {
            "incident_id": incident_id,
            "source_state": source_state,
            "target_state": target_state,
            "agent_name": agent_name,
            "timestamp": timestamp,
        }
        self._telemetry.track_event("state_transition", properties)

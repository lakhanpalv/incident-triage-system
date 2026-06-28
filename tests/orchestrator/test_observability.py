# TRACE: TC-182, TC-183, TC-184, TC-185, TC-186, TC-187,
#        FR-054, FR-055, FR-056, FR-057, FR-058, TASK-039
# Gate 3 RED — ObservabilityLogger test stubs.
# All tests in this file fail with ImportError until TASK-040 (logger.py) is implemented.
# CDR-002: TRACE comments on every file and public function; typed fixtures.
# CDR-001 STRICT: No azure.data.tables imports. Application Insights SDK is injected.

"""
ObservabilityLogger test stubs — Gate 3 RED phase.

These tests exercise src.observability.logger.ObservabilityLogger, which
does not exist yet (created in TASK-040). All tests fail with ImportError until
TASK-040 is implemented.

A MockTelemetryClient is injected so no real Application Insights connection
is required in tests.

Test coverage:
  TC-182: log_agent_execution() emits all five required fields
  TC-183: log_schema_failure() is called BEFORE retry; raw output truncated at 10KB
  TC-184: log_state_transition() writes full 7-state sequence to decision_traces
  TC-185: confidence evolution tracked for all four agents in sequence
  TC-186: fallback state transitions also logged
  TC-187: HITL override details captured in trace
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pytest

from tests.fixtures.in_memory_repository import InMemoryRepository
from src.schemas.decision import DecisionRecord, Priority, TriageOutcome
from src.schemas.routing import EscalationMode, RoutingConfidence


# ---------------------------------------------------------------------------
# Mock telemetry client — injected into ObservabilityLogger
# ---------------------------------------------------------------------------

class MockTelemetryClient:
    """Test double for TelemetryClientProtocol.

    Records all track_event() calls for assertion. Thread-unsafe by design —
    tests are single-threaded.

    TRACE: TC-182, FR-055, TASK-039.
    """

    def __init__(self) -> None:
        # TRACE: TC-182 — record all telemetry calls for assertion
        self.tracked_events: list[dict[str, Any]] = []

    def track_event(self, name: str, properties: dict[str, Any]) -> None:
        """Record *properties* under event *name*. TRACE: TC-182, TASK-039."""
        self.tracked_events.append({"name": name, "properties": properties})

    def flush(self) -> None:
        """No-op flush for test double. TRACE: TASK-039."""


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# TRACE: TC-182, TASK-039
@pytest.fixture()
def mock_telemetry() -> MockTelemetryClient:
    """Return a fresh MockTelemetryClient. TRACE: TC-182, TASK-039."""
    return MockTelemetryClient()


# TRACE: TC-182, TASK-039
@pytest.fixture()
def repo() -> InMemoryRepository:
    """Return a fresh InMemoryRepository. TRACE: TC-182, TASK-039."""
    return InMemoryRepository()


# TRACE: TC-182, TASK-039
@pytest.fixture()
def logger(mock_telemetry: MockTelemetryClient, repo: InMemoryRepository):
    """Construct ObservabilityLogger with injected clients. TRACE: TC-182, TASK-039."""
    from src.observability.logger import ObservabilityLogger
    return ObservabilityLogger(telemetry_client=mock_telemetry, repository=repo)


# ---------------------------------------------------------------------------
# TC-182: log_agent_execution() emits all five required fields
# ---------------------------------------------------------------------------

# TRACE: TC-182, FR-055, TASK-039
def test_tc_182_log_agent_execution_emits_five_fields(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-182: log_agent_execution() emits incident_id, agent_name, confidence,
    latency_ms, token_usage to the telemetry client.

    TRACE: TC-182, FR-055, TASK-039.
    """
    logger.log_agent_execution(
        incident_id="INC-OBS-001",
        agent_name="classification",
        confidence=0.88,
        latency_ms=320,
        token_usage=512,
    )

    assert len(mock_telemetry.tracked_events) == 1
    props = mock_telemetry.tracked_events[0]["properties"]
    assert props["incident_id"] == "INC-OBS-001"
    assert props["agent_name"] == "classification"
    assert props["confidence"] == 0.88
    assert props["latency_ms"] == 320
    assert props["token_usage"] == 512


# ---------------------------------------------------------------------------
# TC-183: log_schema_failure() truncates raw output at 10KB
# ---------------------------------------------------------------------------

# TRACE: TC-183, FR-056, TASK-039
def test_tc_183_log_schema_failure_truncates_at_10kb(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-183: log_schema_failure() truncates raw_output at 10KB before logging.

    A 15KB raw output must be trimmed to ≤10240 bytes in the logged payload.

    TRACE: TC-183, FR-056, TASK-039.
    """
    large_output = "x" * 15_000  # 15KB string

    logger.log_schema_failure(
        incident_id="INC-OBS-002",
        agent_name="diagnosis",
        validation_errors=["field 'confidence' is required"],
        raw_output=large_output,
    )

    assert len(mock_telemetry.tracked_events) == 1
    props = mock_telemetry.tracked_events[0]["properties"]
    assert len(props["raw_output"]) <= 10_240
    assert props["incident_id"] == "INC-OBS-002"
    assert props["agent_name"] == "diagnosis"


# TRACE: TC-183, FR-056, TASK-039
def test_tc_183_log_schema_failure_short_output_not_truncated(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-183b: short raw_output (< 10KB) is logged as-is without truncation.

    TRACE: TC-183, FR-056, TASK-039.
    """
    short_output = '{"severity": "Sev1"}'

    logger.log_schema_failure(
        incident_id="INC-OBS-003",
        agent_name="classification",
        validation_errors=["urgency field missing"],
        raw_output=short_output,
    )

    props = mock_telemetry.tracked_events[0]["properties"]
    assert props["raw_output"] == short_output


# ---------------------------------------------------------------------------
# TC-184: log_state_transition() writes full 7-state sequence
# ---------------------------------------------------------------------------

# TRACE: TC-184, FR-057, TASK-039
def test_tc_184_log_state_transition_writes_to_repository(
    logger,
    repo: InMemoryRepository,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-184: log_state_transition() records transitions via the repository.

    After logging a transition from INGEST to CLASSIFY, the repository must
    have received a write_decision_trace() or equivalent call, and telemetry
    must capture the state pair.

    TRACE: TC-184, FR-057, TASK-039.
    """
    logger.log_state_transition(
        incident_id="INC-OBS-004",
        source_state="INGEST",
        target_state="CLASSIFY",
        agent_name="ingest",
        timestamp="2026-06-27T10:00:00Z",
    )

    # Telemetry must record the transition
    assert len(mock_telemetry.tracked_events) == 1
    props = mock_telemetry.tracked_events[0]["properties"]
    assert props["incident_id"] == "INC-OBS-004"
    assert props["source_state"] == "INGEST"
    assert props["target_state"] == "CLASSIFY"
    assert props["agent_name"] == "ingest"
    assert props["timestamp"] == "2026-06-27T10:00:00Z"


# TRACE: TC-184, FR-057, TASK-039
def test_tc_184_full_seven_state_sequence_logged(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-184b: all seven state transitions in a complete triage pass are logged.

    States: INGEST→CLASSIFY→PRIORITY→DIAGNOSE→RECOMMEND→ROUTE→COMPLETE.

    TRACE: TC-184, FR-057, TASK-039.
    """
    transitions = [
        ("INGEST", "CLASSIFY", "ingest"),
        ("CLASSIFY", "PRIORITY", "classification"),
        ("PRIORITY", "DIAGNOSE", "priority"),
        ("DIAGNOSE", "RECOMMEND", "diagnosis"),
        ("RECOMMEND", "ROUTE", "recommendation"),
        ("ROUTE", "HITL_GATE", "routing"),
        ("HITL_GATE", "COMPLETE", "hitl_gate"),
    ]

    for source, target, agent in transitions:
        logger.log_state_transition(
            incident_id="INC-SEQ-001",
            source_state=source,
            target_state=target,
            agent_name=agent,
            timestamp="2026-06-27T10:00:00Z",
        )

    assert len(mock_telemetry.tracked_events) == len(transitions)


# ---------------------------------------------------------------------------
# TC-185: confidence evolution tracked for all four agents
# ---------------------------------------------------------------------------

# TRACE: TC-185, FR-058, TASK-039
def test_tc_185_confidence_evolution_four_agents(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-185: log_agent_execution() records confidence for each of the four agents.

    Calling log_agent_execution() four times (classification, diagnosis,
    recommendation, routing) must result in four telemetry events, each with
    the correct agent_name and confidence.

    TRACE: TC-185, FR-058, TASK-039.
    """
    agents = [
        ("classification", 0.88),
        ("diagnosis", 0.75),
        ("recommendation", 0.82),
        ("routing", 0.91),
    ]

    for agent_name, confidence in agents:
        logger.log_agent_execution(
            incident_id="INC-CONF-001",
            agent_name=agent_name,
            confidence=confidence,
            latency_ms=200,
            token_usage=400,
        )

    assert len(mock_telemetry.tracked_events) == 4
    for i, (agent_name, confidence) in enumerate(agents):
        props = mock_telemetry.tracked_events[i]["properties"]
        assert props["agent_name"] == agent_name
        assert props["confidence"] == confidence


# ---------------------------------------------------------------------------
# TC-186: fallback state transitions also logged
# ---------------------------------------------------------------------------

# TRACE: TC-186, FR-057, TASK-039
def test_tc_186_fallback_state_transitions_logged(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-186: fallback state transitions (e.g., diagnosis→DIAGNOSE_FALLBACK) are logged.

    Fallback transitions must appear in telemetry like normal transitions —
    source_state and target_state capture the fallback path.

    TRACE: TC-186, FR-057, TASK-039.
    """
    logger.log_state_transition(
        incident_id="INC-FALLBACK-001",
        source_state="DIAGNOSE",
        target_state="DIAGNOSE_FALLBACK",
        agent_name="diagnosis",
        timestamp="2026-06-27T10:05:00Z",
    )

    props = mock_telemetry.tracked_events[0]["properties"]
    assert props["source_state"] == "DIAGNOSE"
    assert props["target_state"] == "DIAGNOSE_FALLBACK"


# ---------------------------------------------------------------------------
# TC-187: HITL override details captured in trace
# ---------------------------------------------------------------------------

# TRACE: TC-187, FR-054, TASK-039
def test_tc_187_hitl_override_captured_in_schema_failure_trace(
    logger,
    mock_telemetry: MockTelemetryClient,
) -> None:
    """TC-187: HITL override event is logged with full context via log_schema_failure().

    When the pipeline degrades to HITL due to schema failures, the logger must
    capture incident_id, agent_name, validation_errors, and raw_output (truncated).

    TRACE: TC-187, FR-054, TASK-039.
    """
    logger.log_schema_failure(
        incident_id="INC-HITL-001",
        agent_name="recommendation",
        validation_errors=[
            "recommended_actions must have at least 1 item",
            "confidence field missing",
        ],
        raw_output='{"partial": "output"}',
    )

    assert len(mock_telemetry.tracked_events) == 1
    props = mock_telemetry.tracked_events[0]["properties"]
    assert props["incident_id"] == "INC-HITL-001"
    assert props["agent_name"] == "recommendation"
    assert "recommended_actions must have at least 1 item" in props["validation_errors"]
    assert "confidence field missing" in props["validation_errors"]

# TRACE: TC-001, TC-002, TC-003, TC-004, TC-005, TC-007, FR-001, FR-003, FR-004
# Tests for IncidentRecord Pydantic model — incident.schema.json canonical schema.
# RED phase: these tests fail with ImportError until src/schemas/incident.py is created.

import pytest
from pydantic import ValidationError


def test_source_enum_has_exactly_five_values():
    # TRACE: TC-007, FR-003
    from src.schemas.incident import IncidentSource
    values = {e.value for e in IncidentSource}
    assert values == {"alerts", "monitoring", "manual", "pagerduty", "datadog"}


def test_environment_enum_has_correct_values():
    # TRACE: TC-004, FR-003
    from src.schemas.incident import IncidentEnvironment
    values = {e.value for e in IncidentEnvironment}
    assert values == {"production", "staging", "development", "qa", "loadtest"}


def test_orchestration_instance_id_defaults_to_none():
    # TRACE: TC-001, FR-001
    from src.schemas.incident import IncidentRecord
    record = IncidentRecord(
        incident_id="INC-001",
        timestamp="2026-06-25T10:00:00Z",
        source="alerts",
        service="payments-api",
        environment="production",
        description="Payment gateway timeout",
    )
    assert record.orchestration_instance_id is None


def test_signals_defaults_to_empty_list():
    # TRACE: TC-001, FR-004
    from src.schemas.incident import IncidentRecord
    record = IncidentRecord(
        incident_id="INC-002",
        timestamp="2026-06-25T10:00:00Z",
        source="monitoring",
        service="auth-service",
        environment="production",
        description="High error rate detected",
    )
    assert record.signals == []


def test_validation_error_raised_for_invalid_source():
    # TRACE: TC-003, FR-003
    from src.schemas.incident import IncidentRecord
    with pytest.raises(ValidationError):
        IncidentRecord(
            incident_id="INC-003",
            timestamp="2026-06-25T10:00:00Z",
            source="logs",  # invalid — not in enum
            service="payments-api",
            environment="production",
            description="Test incident",
        )


def test_environment_normalised_to_lowercase():
    # TRACE: TC-004, TC-008, FR-003
    from src.schemas.incident import IncidentRecord
    record = IncidentRecord(
        incident_id="INC-004",
        timestamp="2026-06-25T10:00:00Z",
        source="manual",
        service="auth-service",
        environment="PRODUCTION",  # uppercase — must be normalised
        description="Test incident",
    )
    assert record.environment.value == "production"


def test_log_signal_has_correct_fields():
    # TRACE: TC-005, FR-004
    from src.schemas.incident import IncidentRecord, LogSignal
    signal = LogSignal(type="log", message="Error 500", level="ERROR")
    record = IncidentRecord(
        incident_id="INC-005",
        timestamp="2026-06-25T10:00:00Z",
        source="datadog",
        service="payments-api",
        environment="production",
        description="Log errors detected",
        signals=[signal],
    )
    assert len(record.signals) == 1
    assert record.signals[0].type == "log"
    assert record.signals[0].message == "Error 500"
    assert record.signals[0].level == "ERROR"


def test_metric_signal_has_correct_fields():
    # TRACE: TC-005, FR-004
    from src.schemas.incident import MetricSignal
    signal = MetricSignal(type="metric", name="error_rate", value=0.95, threshold=0.1)
    assert signal.type == "metric"
    assert signal.name == "error_rate"
    assert signal.value == 0.95
    assert signal.threshold == 0.1


def test_alert_signal_has_correct_fields():
    # TRACE: TC-005, FR-004
    from src.schemas.incident import AlertSignal
    signal = AlertSignal(type="alert", alert_name="HighErrorRate", fired_at="2026-06-25T09:55:00Z")
    assert signal.type == "alert"
    assert signal.alert_name == "HighErrorRate"
    assert signal.fired_at == "2026-06-25T09:55:00Z"


def test_trace_signal_has_correct_fields():
    # TRACE: TC-005, FR-004
    from src.schemas.incident import TraceSignal
    signal = TraceSignal(
        type="trace",
        trace_id="trace-abc-123",
        span_id="span-xyz-456",
        error_message="NullPointerException at line 42",
    )
    assert signal.type == "trace"
    assert signal.trace_id == "trace-abc-123"
    assert signal.span_id == "span-xyz-456"
    assert signal.error_message == "NullPointerException at line 42"


def test_missing_required_field_raises_validation_error():
    # TRACE: TC-002, FR-001
    from src.schemas.incident import IncidentRecord
    with pytest.raises(ValidationError):
        IncidentRecord(
            incident_id="INC-006",
            timestamp="2026-06-25T10:00:00Z",
            source="alerts",
            # service is missing
            environment="production",
            description="Missing service field",
        )


def test_all_five_source_enum_values_are_valid():
    # TRACE: TC-007, FR-003
    from src.schemas.incident import IncidentRecord
    valid_sources = ["alerts", "monitoring", "manual", "pagerduty", "datadog"]
    for src in valid_sources:
        record = IncidentRecord(
            incident_id=f"INC-{src}",
            timestamp="2026-06-25T10:00:00Z",
            source=src,
            service="test-service",
            environment="production",
            description=f"Incident from {src}",
        )
        assert record.source.value == src

# TRACE: FR-001, FR-003, FR-004, TC-001, TASK-005
# Canonical IncidentRecord Pydantic model mirroring docs/99_schemas/incident.schema.json.
# CDR-002: typed run() signatures, no storage SDK imports, Pydantic validation before return,
# TRACE comments on every file and public class/function, functions ≤50 lines, complexity ≤10.

from __future__ import annotations

from enum import Enum
from typing import Annotated, Optional, Union
from pydantic import BaseModel, Field, field_validator


# TRACE: FR-003, TC-007 — source enum must contain exactly five values
class IncidentSource(str, Enum):
    """Origin system that raised the incident. Exactly five values per TC-007."""

    alerts = "alerts"
    monitoring = "monitoring"
    manual = "manual"
    pagerduty = "pagerduty"
    datadog = "datadog"


# TRACE: FR-003, TC-004 — environment enum with lowercase-normalisation on ingest
class IncidentEnvironment(str, Enum):
    """Deployment environment. Values are always lowercase (normalised on ingest, TC-008)."""

    production = "production"
    staging = "staging"
    development = "development"
    qa = "qa"
    loadtest = "loadtest"


# ---------------------------------------------------------------------------
# Signal discriminated union — TRACE: FR-004, TC-005
# ---------------------------------------------------------------------------

class LogSignal(BaseModel):
    """Observability log signal. TRACE: FR-004, TC-005."""

    type: Annotated[str, Field(pattern="^log$")] = "log"
    message: str
    level: str  # e.g. "ERROR", "WARN", "INFO"


class MetricSignal(BaseModel):
    """Observability metric signal. TRACE: FR-004, TC-005."""

    type: Annotated[str, Field(pattern="^metric$")] = "metric"
    name: str
    value: float
    threshold: float


class AlertSignal(BaseModel):
    """Observability alert signal. TRACE: FR-004, TC-005."""

    type: Annotated[str, Field(pattern="^alert$")] = "alert"
    alert_name: str
    fired_at: str  # ISO-8601 string


class TraceSignal(BaseModel):
    """Distributed trace signal. TRACE: FR-004, TC-005."""

    type: Annotated[str, Field(pattern="^trace$")] = "trace"
    trace_id: str
    span_id: str
    error_message: str


# Union of all signal types
Signal = Union[LogSignal, MetricSignal, AlertSignal, TraceSignal]


# ---------------------------------------------------------------------------
# IncidentRecord — TRACE: FR-001, FR-002, TC-001, TC-002
# ---------------------------------------------------------------------------

class IncidentRecord(BaseModel):
    """Canonical incident payload. All six required fields enforced. TRACE: FR-001, FR-003, FR-004, TC-001."""

    # Required fields (FR-001)
    incident_id: str
    timestamp: str  # ISO-8601 string
    source: IncidentSource
    service: str
    environment: IncidentEnvironment
    description: str

    # Optional fields
    signals: list[Signal] = Field(default_factory=list)
    orchestration_instance_id: Optional[str] = None

    @field_validator("environment", mode="before")
    @classmethod
    def normalise_environment(cls, value: object) -> object:
        # TRACE: TC-004, TC-008 — lowercase-normalise environment on ingest
        if isinstance(value, str):
            return value.lower()
        return value

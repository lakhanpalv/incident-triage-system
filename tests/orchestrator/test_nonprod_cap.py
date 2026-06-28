# TRACE: FR-006, FR-007, TASK-020, TC-040, TC-041, TC-042

"""
Non-production severity cap orchestrator test stubs — Gate 3 RED phase.

These tests exercise runtime.py logic (non-production cap applied AFTER
classification, inside the orchestrator).  runtime.py does not exist yet
(created in Wave 3 / TASK-030+), so all tests here fail with ImportError.

Test coverage:
  TC-040: non-production incident capped to Sev3 maximum
  TC-041: production incident — severity NOT capped
  TC-042: non-production security incident — cap applied, HITL still fires
"""

from __future__ import annotations

import pytest

from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.incident import (
    IncidentEnvironment,
    IncidentRecord,
    IncidentSource,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_incident(
    incident_id: str,
    environment: str,
    service: str = "payments-api",
) -> IncidentRecord:
    """Build a minimal IncidentRecord. TRACE: TASK-020."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service=service,
        environment=IncidentEnvironment(environment),
        description="Test incident for non-prod cap",
    )


def _make_classification(
    incident_id: str,
    severity: SeverityLevel,
    category: IncidentCategory = IncidentCategory.infrastructure,
) -> ClassificationResult:
    """Build a ClassificationResult. TRACE: TASK-020."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=UrgencyLevel.High,
        category=category,
        confidence=0.88,
        reasoning=["Test classification"],
        low_confidence=False,
    )


# ---------------------------------------------------------------------------
# TC-040: Non-production incident capped to Sev3
# ---------------------------------------------------------------------------

# TRACE: TC-040, FR-007, TASK-020
def test_tc_040_nonprod_incident_capped_to_sev3():
    """Runtime caps non-production incident severity to Sev3 maximum."""
    from src.orchestrator.runtime import apply_nonprod_severity_cap  # noqa: F401 — RED

    incident = _make_incident("INC-TEST-040", environment="staging")
    classification = _make_classification("INC-TEST-040", severity=SeverityLevel.Sev1)

    result = apply_nonprod_severity_cap(incident, classification)

    assert result.severity == SeverityLevel.Sev3


# ---------------------------------------------------------------------------
# TC-041: Production incident — severity NOT capped
# ---------------------------------------------------------------------------

# TRACE: TC-041, FR-007, TASK-020
def test_tc_041_production_incident_not_capped():
    """Runtime does NOT cap production incidents — Sev1 stays Sev1."""
    from src.orchestrator.runtime import apply_nonprod_severity_cap  # noqa: F401 — RED

    incident = _make_incident("INC-TEST-041", environment="production")
    classification = _make_classification("INC-TEST-041", severity=SeverityLevel.Sev1)

    result = apply_nonprod_severity_cap(incident, classification)

    assert result.severity == SeverityLevel.Sev1


# ---------------------------------------------------------------------------
# TC-042: Non-production security — cap applied but HITL still fires
# ---------------------------------------------------------------------------

# TRACE: TC-042, FR-007, FR-030, TASK-020
def test_tc_042_nonprod_security_cap_with_hitl():
    """Non-production security incident: Sev is capped AND HITL flag is set."""
    from src.orchestrator.runtime import apply_nonprod_severity_cap  # noqa: F401 — RED
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # noqa: F401 — RED

    incident = _make_incident("INC-TEST-042", environment="staging")
    classification = _make_classification(
        "INC-TEST-042",
        severity=SeverityLevel.Sev1,
        category=IncidentCategory.security,
    )

    capped = apply_nonprod_severity_cap(incident, classification)
    hitl = evaluate_hitl_requirement(capped, priority="P3")

    # Severity capped to Sev3
    assert capped.severity == SeverityLevel.Sev3
    # Security category still requires HITL regardless of severity
    assert hitl.hitl_required is True

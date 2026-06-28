# TRACE: FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, TASK-026,
# TC-120, TC-121, TC-122, TC-123, TC-124, TC-125,
# TC-145, TC-146, TC-147, TC-148,
# TC-190, TC-191, TC-192

"""
Routing Agent test stubs — Gate 3 RED phase.

All tests import from src.agents.routing, which does not exist yet
(created in TASK-027). Tests fail with ImportError until TASK-027 is done.

Test coverage:
  TC-120: security category → target_team = security-ops unconditionally
  TC-121: security category with P4 → still routes to security-ops
  TC-122: security_override_team recorded in routing_reasoning
  TC-123: non-security category → normal routing applies
  TC-124: security override fires even if service has a specific mapping
  TC-125: routing_fallback=False for known service
  TC-145: Sev0+Critical → escalation_mode=blocking
  TC-146: Sev1+High → escalation_mode=non_blocking
  TC-147: Sev1+Medium → escalation_mode=degraded
  TC-148: Sev2+Low → escalation_mode=degraded
  TC-190: P1→SEV_ESCALATION, P2→L2, P3→L1, P4→L1
  TC-191: unknown service → default-oncall, routing_fallback=True
  TC-192: routing_fallback=True → routing_confidence=low
"""

from __future__ import annotations

import pytest

from src.llm.client import MockLLMClient
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.diagnosis import AffectedLayer, DiagnosisResult, Hypothesis
from src.schemas.incident import (
    IncidentEnvironment,
    IncidentRecord,
    IncidentSource,
)
from src.schemas.routing import (
    EscalationLevel,
    EscalationMode,
    RoutingConfidence,
    RoutingResult,
)
from tests.fixtures.mock_responses import MOCK_RESPONSES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_incident(
    incident_id: str = "INC-TEST-120",
    service: str = "payments-api",
    environment: str = "production",
) -> IncidentRecord:
    """Build minimal IncidentRecord. TRACE: TASK-026."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service=service,
        environment=IncidentEnvironment(environment),
        description="Service incident requiring routing",
    )


def _make_classification(
    incident_id: str = "INC-TEST-120",
    severity: SeverityLevel = SeverityLevel.Sev1,
    urgency: UrgencyLevel = UrgencyLevel.High,
    category: IncidentCategory = IncidentCategory.infrastructure,
) -> ClassificationResult:
    """Build a ClassificationResult. TRACE: TASK-026."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=urgency,
        category=category,
        confidence=0.88,
        reasoning=["Test classification"],
        low_confidence=False,
    )


def _make_diagnosis(
    incident_id: str = "INC-TEST-120",
    affected_layer: AffectedLayer = AffectedLayer.application,
) -> DiagnosisResult:
    """Build a DiagnosisResult. TRACE: TASK-026."""
    return DiagnosisResult(
        incident_id=incident_id,
        hypotheses=[
            Hypothesis(
                cause="Test root cause",
                confidence=0.85,
                evidence=["Test evidence"],
            )
        ],
        most_likely_cause="Test root cause",
        affected_layer=affected_layer,
        unknowns=[],
        confidence=0.85,
        low_confidence=False,
    )


def _load_routing_config() -> dict:
    """Load routing config from YAML. TRACE: TASK-026."""
    import yaml
    from pathlib import Path
    config_path = Path("src/config/routing-config.yaml")
    with config_path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _make_routing_response(
    incident_id: str,
    target_team: str,
    escalation_level: str,
    escalation_mode: str,
    routing_confidence: str = "high",
    routing_fallback: bool = False,
    routing_reasoning: list[str] | None = None,
) -> str:
    """Build a JSON routing response string for MockLLMClient. TRACE: TASK-026."""
    import json
    if routing_reasoning is None:
        routing_reasoning = ["Routing determined by service mapping"]
    return json.dumps({
        "incident_id": incident_id,
        "target_team": target_team,
        "escalation_level": escalation_level,
        "escalation_mode": escalation_mode,
        "routing_confidence": routing_confidence,
        "routing_fallback": routing_fallback,
        "routing_reasoning": routing_reasoning,
    })


# ---------------------------------------------------------------------------
# TC-120: Security category → security-ops unconditionally
# ---------------------------------------------------------------------------

# TRACE: TC-120, FR-028, TASK-026
def test_tc_120_security_category_routes_to_security_ops():
    """Security category always routes to security-ops regardless of service."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-120", service="payments-api")
    classification = _make_classification(
        "INC-TEST-120",
        category=IncidentCategory.security,
    )
    diagnosis = _make_diagnosis("INC-TEST-120")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-120",
            target_team="security-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="blocking",
            routing_reasoning=["security_override_team applied: category=security"],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert result.target_team == "security-ops"


# ---------------------------------------------------------------------------
# TC-121: Security with P4 still routes to security-ops
# ---------------------------------------------------------------------------

# TRACE: TC-121, FR-028, TASK-026
def test_tc_121_security_p4_still_routes_to_security_ops():
    """Security override applies even when priority is P4 (low severity)."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-121", service="payments-api")
    classification = _make_classification(
        "INC-TEST-121",
        severity=SeverityLevel.Sev3,
        urgency=UrgencyLevel.Low,
        category=IncidentCategory.security,
    )
    diagnosis = _make_diagnosis("INC-TEST-121")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-121",
            target_team="security-ops",
            escalation_level="L1",
            escalation_mode="autonomous",
            routing_reasoning=["security_override_team applied: category=security, priority=P4"],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P4", routing_config, mock_client
    )

    assert result.target_team == "security-ops"


# ---------------------------------------------------------------------------
# TC-122: Security override recorded in routing_reasoning
# ---------------------------------------------------------------------------

# TRACE: TC-122, FR-028, TASK-026
def test_tc_122_security_override_in_routing_reasoning():
    """Security override is documented in routing_reasoning."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-122", service="checkout-service")
    classification = _make_classification(
        "INC-TEST-122",
        category=IncidentCategory.security,
    )
    diagnosis = _make_diagnosis("INC-TEST-122")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-122",
            target_team="security-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="blocking",
            routing_reasoning=["security_override_team applied"],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert any("security" in r.lower() for r in result.routing_reasoning)


# ---------------------------------------------------------------------------
# TC-123: Non-security category — normal routing applies
# ---------------------------------------------------------------------------

# TRACE: TC-123, FR-024, TASK-026
def test_tc_123_nonsecurity_category_normal_routing():
    """Non-security incidents use service mapping, not security override."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-123", service="payments-api")
    classification = _make_classification(
        "INC-TEST-123",
        category=IncidentCategory.application,
    )
    diagnosis = _make_diagnosis("INC-TEST-123")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-123",
            target_team="app-ops",
            escalation_level="L2",
            escalation_mode="non_blocking",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P2", routing_config, mock_client
    )

    assert result.target_team != "security-ops"


# ---------------------------------------------------------------------------
# TC-124: Security override fires even if service has a specific mapping
# ---------------------------------------------------------------------------

# TRACE: TC-124, FR-028, TASK-026
def test_tc_124_security_override_beats_service_mapping():
    """Security override overrules a service-specific mapping (e.g., app-ops for payments-api)."""
    from src.agents.routing import RoutingAgent

    # payments-api normally maps to app-ops, but security should still win
    incident = _make_incident("INC-TEST-124", service="payments-api")
    classification = _make_classification(
        "INC-TEST-124",
        category=IncidentCategory.security,
    )
    diagnosis = _make_diagnosis("INC-TEST-124")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-124",
            target_team="security-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="blocking",
            routing_reasoning=["security_override_team applied: category=security"],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert result.target_team == "security-ops"
    assert result.routing_fallback is False


# ---------------------------------------------------------------------------
# TC-125: Known service → routing_fallback=False
# ---------------------------------------------------------------------------

# TRACE: TC-125, FR-027, TASK-026
def test_tc_125_known_service_no_fallback():
    """Known service in routing_config produces routing_fallback=False."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-125", service="database-service")
    classification = _make_classification(
        "INC-TEST-125",
        category=IncidentCategory.infrastructure,
    )
    diagnosis = _make_diagnosis("INC-TEST-125")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-125",
            target_team="database-ops",
            escalation_level="L1",
            escalation_mode="degraded",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P3", routing_config, mock_client
    )

    assert result.routing_fallback is False


# ---------------------------------------------------------------------------
# TC-145/TC-146/TC-147/TC-148: Escalation mode table
# ---------------------------------------------------------------------------

# TRACE: TC-145, FR-025, TASK-026
def test_tc_145_sev0_critical_blocking():
    """Sev0+Critical → escalation_mode=blocking."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-145")
    classification = _make_classification(
        "INC-TEST-145",
        severity=SeverityLevel.Sev0,
        urgency=UrgencyLevel.Critical,
        category=IncidentCategory.infrastructure,
    )
    diagnosis = _make_diagnosis("INC-TEST-145")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-145",
            target_team="platform-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="blocking",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert result.escalation_mode == EscalationMode.blocking


# TRACE: TC-146, FR-025, TASK-026
def test_tc_146_sev1_high_nonblocking():
    """Sev1+High → escalation_mode=non_blocking."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-146")
    classification = _make_classification(
        "INC-TEST-146",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.application,
    )
    diagnosis = _make_diagnosis("INC-TEST-146")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-146",
            target_team="app-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="non_blocking",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert result.escalation_mode == EscalationMode.non_blocking


# TRACE: TC-147, FR-025, TASK-026
def test_tc_147_sev1_medium_degraded():
    """Sev1+Medium → escalation_mode=degraded."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-147")
    classification = _make_classification(
        "INC-TEST-147",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.application,
    )
    diagnosis = _make_diagnosis("INC-TEST-147")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-147",
            target_team="app-ops",
            escalation_level="SEV_ESCALATION",
            escalation_mode="degraded",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P1", routing_config, mock_client
    )

    assert result.escalation_mode == EscalationMode.degraded


# TRACE: TC-148, FR-025, TASK-026
def test_tc_148_sev2_low_degraded():
    """Sev2+Low → escalation_mode=degraded."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-148")
    classification = _make_classification(
        "INC-TEST-148",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Low,
        category=IncidentCategory.application,
    )
    diagnosis = _make_diagnosis("INC-TEST-148")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-148",
            target_team="app-ops",
            escalation_level="L2",
            escalation_mode="degraded",
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P2", routing_config, mock_client
    )

    assert result.escalation_mode == EscalationMode.degraded


# ---------------------------------------------------------------------------
# TC-190: Priority → escalation_level mapping
# ---------------------------------------------------------------------------

# TRACE: TC-190, FR-029, TASK-026
@pytest.mark.parametrize("priority,expected_level", [
    ("P1", EscalationLevel.SEV_ESCALATION),
    ("P2", EscalationLevel.L2),
    ("P3", EscalationLevel.L1),
    ("P4", EscalationLevel.L1),
])
def test_tc_190_priority_escalation_level_mapping(
    priority: str,
    expected_level: EscalationLevel,
):
    """Priority maps deterministically to escalation_level."""
    from src.agents.routing import RoutingAgent

    level_map = {
        "P1": "SEV_ESCALATION",
        "P2": "L2",
        "P3": "L1",
        "P4": "L1",
    }
    mode_map = {
        "P1": "blocking",
        "P2": "non_blocking",
        "P3": "degraded",
        "P4": "autonomous",
    }

    incident = _make_incident(f"INC-TEST-190-{priority}")
    classification = _make_classification(
        f"INC-TEST-190-{priority}",
        severity=SeverityLevel.Sev1 if priority in ("P1", "P2") else SeverityLevel.Sev2,
        urgency=UrgencyLevel.High if priority == "P1" else UrgencyLevel.Medium,
        category=IncidentCategory.infrastructure,
    )
    diagnosis = _make_diagnosis(f"INC-TEST-190-{priority}")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            f"INC-TEST-190-{priority}",
            target_team="platform-ops",
            escalation_level=level_map[priority],
            escalation_mode=mode_map[priority],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, priority, routing_config, mock_client
    )

    assert result.escalation_level == expected_level


# ---------------------------------------------------------------------------
# TC-191: Unknown service → default-oncall, routing_fallback=True
# ---------------------------------------------------------------------------

# TRACE: TC-191, FR-027, TASK-026
def test_tc_191_unknown_service_fallback():
    """Service not in routing config → default-oncall + routing_fallback=True."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-191", service="unknown-svc-xyz")
    classification = _make_classification(
        "INC-TEST-191",
        category=IncidentCategory.application,
    )
    diagnosis = _make_diagnosis("INC-TEST-191")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-191",
            target_team="default-oncall",
            escalation_level="L1",
            escalation_mode="degraded",
            routing_confidence="low",
            routing_fallback=True,
            routing_reasoning=["Service unknown-svc-xyz not in routing config; fallback to default-oncall"],
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P3", routing_config, mock_client
    )

    assert result.routing_fallback is True
    assert result.target_team == "default-oncall"


# ---------------------------------------------------------------------------
# TC-192: routing_fallback=True → routing_confidence=low
# ---------------------------------------------------------------------------

# TRACE: TC-192, FR-027, TASK-026
def test_tc_192_routing_fallback_implies_low_confidence():
    """When routing_fallback=True, routing_confidence must be 'low'."""
    from src.agents.routing import RoutingAgent

    incident = _make_incident("INC-TEST-192", service="another-unknown-svc")
    classification = _make_classification(
        "INC-TEST-192",
        category=IncidentCategory.infrastructure,
    )
    diagnosis = _make_diagnosis("INC-TEST-192")
    routing_config = _load_routing_config()
    mock_client = MockLLMClient()
    mock_client.set_default_response(
        _make_routing_response(
            "INC-TEST-192",
            target_team="default-oncall",
            escalation_level="L1",
            escalation_mode="degraded",
            routing_confidence="low",
            routing_fallback=True,
        )
    )

    result = RoutingAgent.run(
        incident, classification, diagnosis, "P3", routing_config, mock_client
    )

    assert result.routing_fallback is True
    assert result.routing_confidence == RoutingConfidence.low

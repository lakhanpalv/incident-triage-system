# TRACE: FR-030, FR-031, FR-032, FR-033, TASK-026, TC-110, TC-111, TC-112,
# TC-113, TC-114, TC-115, TC-116, TC-117, TC-118, TC-119,
# TC-140, TC-141, TC-145, TC-146, TC-147, TC-148

"""
HITL Gate orchestrator test stubs — Gate 3 RED phase.

These tests exercise src.orchestrator.hitl_gate, which does not exist yet
(created in Wave 3 / TASK-030+). All tests fail with ImportError.

HITL gate logic:
  - P1 → hitl_required=True, blocking mode
  - P2 (Sev1) → non_blocking mode
  - P3/P4 → hitl_required=False (unless overrides fire)
  - confidence < 0.5 → hitl_required=True (any priority)
  - security category (any priority) → hitl_required=True
  - TC-117: confidence == 0.50 boundary — rule is strict < 0.5, so 0.50 does NOT trigger

Escalation mode table (covered also in TC-145–TC-148 routing tests above):
  - TC-140: degraded mode, no override → hitl_required=False

Test coverage:
  TC-110: P1 → hitl_required=True
  TC-111: P1 → blocking mode
  TC-112: P2 (Sev1) → non_blocking mode
  TC-113: P3 → hitl_required=False (no override rules fire)
  TC-114: P4 → hitl_required=False
  TC-115: confidence < 0.5 → hitl_required=True for any priority
  TC-116: confidence = 0.49 → hitl_required=True
  TC-117: confidence = 0.50 → hitl_required=False (boundary: strict < 0.5)
  TC-118: Sev0 HITL → blocking mode
  TC-119: security category (any priority) → hitl_required=True
  TC-140: degraded mode, no override → hitl_required=False, escalation_mode=degraded
"""

from __future__ import annotations

import pytest

from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.routing import EscalationMode


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_classification(
    incident_id: str,
    severity: SeverityLevel = SeverityLevel.Sev1,
    urgency: UrgencyLevel = UrgencyLevel.High,
    category: IncidentCategory = IncidentCategory.infrastructure,
    confidence: float = 0.88,
) -> ClassificationResult:
    """Build a ClassificationResult. TRACE: TASK-026."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=urgency,
        category=category,
        confidence=confidence,
        reasoning=["Test classification"],
        low_confidence=confidence < 0.7,
    )


# ---------------------------------------------------------------------------
# TC-110: P1 → hitl_required=True
# ---------------------------------------------------------------------------

# TRACE: TC-110, FR-030, TASK-026
def test_tc_110_p1_hitl_required():
    """P1 incident always requires HITL review."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED — ImportError

    classification = _make_classification("INC-TEST-110")
    result = evaluate_hitl_requirement(classification, priority="P1")

    assert result.hitl_required is True


# ---------------------------------------------------------------------------
# TC-111: P1 → blocking mode
# ---------------------------------------------------------------------------

# TRACE: TC-111, FR-030, FR-031, TASK-026
def test_tc_111_p1_blocking_mode():
    """P1 HITL escalation is blocking."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification("INC-TEST-111")
    result = evaluate_hitl_requirement(classification, priority="P1")

    assert result.escalation_mode == EscalationMode.blocking


# ---------------------------------------------------------------------------
# TC-112: P2 (Sev1) → non_blocking mode
# ---------------------------------------------------------------------------

# TRACE: TC-112, FR-031, TASK-026
def test_tc_112_p2_non_blocking_mode():
    """P2 incident escalation mode is non_blocking."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-112",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
    )
    result = evaluate_hitl_requirement(classification, priority="P2")

    assert result.escalation_mode == EscalationMode.non_blocking


# ---------------------------------------------------------------------------
# TC-113: P3 → hitl_required=False (no override rules fire)
# ---------------------------------------------------------------------------

# TRACE: TC-113, FR-030, TASK-026
def test_tc_113_p3_hitl_not_required():
    """P3 incident without overrides does not require HITL."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-113",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        confidence=0.85,
    )
    result = evaluate_hitl_requirement(classification, priority="P3")

    assert result.hitl_required is False


# ---------------------------------------------------------------------------
# TC-114: P4 → hitl_required=False
# ---------------------------------------------------------------------------

# TRACE: TC-114, FR-030, TASK-026
def test_tc_114_p4_hitl_not_required():
    """P4 incident without overrides does not require HITL."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-114",
        severity=SeverityLevel.Sev3,
        urgency=UrgencyLevel.Low,
        confidence=0.80,
    )
    result = evaluate_hitl_requirement(classification, priority="P4")

    assert result.hitl_required is False


# ---------------------------------------------------------------------------
# TC-115: confidence < 0.5 → hitl_required=True (any priority)
# ---------------------------------------------------------------------------

# TRACE: TC-115, FR-032, TASK-026
@pytest.mark.parametrize("priority", ["P1", "P2", "P3", "P4"])
def test_tc_115_low_confidence_triggers_hitl(priority: str):
    """Any incident with classification confidence < 0.5 requires HITL."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        f"INC-TEST-115-{priority}",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        confidence=0.40,
    )
    result = evaluate_hitl_requirement(classification, priority=priority)

    assert result.hitl_required is True


# ---------------------------------------------------------------------------
# TC-116: confidence = 0.49 → hitl_required=True
# ---------------------------------------------------------------------------

# TRACE: TC-116, FR-032, TASK-026
def test_tc_116_confidence_049_triggers_hitl():
    """Confidence of 0.49 is strictly below 0.5 — must trigger HITL."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-116",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        confidence=0.49,
    )
    result = evaluate_hitl_requirement(classification, priority="P3")

    assert result.hitl_required is True


# ---------------------------------------------------------------------------
# TC-117: confidence = 0.50 → hitl_required=False (boundary: strict < 0.5)
# ---------------------------------------------------------------------------

# TRACE: TC-117, FR-032, TASK-026
def test_tc_117_confidence_050_does_not_trigger_hitl():
    """Confidence of exactly 0.50 is NOT strictly below 0.5 — HITL not required."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-117",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        confidence=0.50,
    )
    result = evaluate_hitl_requirement(classification, priority="P3")

    # 0.50 is not < 0.5, so confidence rule alone does not trigger HITL
    # P3 also does not trigger HITL, so result should be False
    assert result.hitl_required is False


# ---------------------------------------------------------------------------
# TC-118: Sev0 HITL → blocking mode
# ---------------------------------------------------------------------------

# TRACE: TC-118, FR-031, TASK-026
def test_tc_118_sev0_hitl_blocking_mode():
    """Sev0 incident escalation is always blocking."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-118",
        severity=SeverityLevel.Sev0,
        urgency=UrgencyLevel.Critical,
    )
    result = evaluate_hitl_requirement(classification, priority="P1")

    assert result.hitl_required is True
    assert result.escalation_mode == EscalationMode.blocking


# ---------------------------------------------------------------------------
# TC-119: Security category (any priority) → hitl_required=True
# ---------------------------------------------------------------------------

# TRACE: TC-119, FR-033, TASK-026
@pytest.mark.parametrize("priority", ["P1", "P2", "P3", "P4"])
def test_tc_119_security_category_triggers_hitl(priority: str):
    """Security category always requires HITL regardless of priority."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        f"INC-TEST-119-{priority}",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.security,
        confidence=0.88,
    )
    result = evaluate_hitl_requirement(classification, priority=priority)

    assert result.hitl_required is True


# ---------------------------------------------------------------------------
# TC-140: Degraded mode, no override → hitl_required=False, escalation_mode=degraded
# ---------------------------------------------------------------------------

# TRACE: TC-140, FR-031, TASK-026
def test_tc_140_degraded_mode_no_hitl():
    """Degraded escalation mode without HITL overrides results in hitl_required=False."""
    from src.orchestrator.hitl_gate import evaluate_hitl_requirement  # RED

    classification = _make_classification(
        "INC-TEST-140",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.application,
        confidence=0.80,
    )
    result = evaluate_hitl_requirement(classification, priority="P3")

    assert result.hitl_required is False
    assert result.escalation_mode == EscalationMode.degraded

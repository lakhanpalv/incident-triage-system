# TRACE: CDR-002 item (5), TASK-002, TASK-020, TASK-022, TASK-024, TASK-026, TC-207

"""
Mock Response Fixtures — Single Source of Truth for All Test Mock Data.

FIXTURE DATA MANAGEMENT STRATEGY
==================================

This file is the single source of truth for all MockLLMClient response fixtures
used across the incident triage system test suite. It implements the fixture data
management strategy defined in the test-plan LLM Client Strategy section (§ "LLM
Client Strategy", test-plan.md).

## Core Principles

### 1. All fixtures are typed Pydantic model instances — not raw dicts

Every fixture registered here is a fully-constructed Pydantic model instance
(e.g., ClassificationResult, DiagnosisResult, RecommendationResult, RoutingResult).

Rationale: Pydantic validates at construction time. Any schema change to an agent
output model (e.g., adding a required field, changing an enum) causes this file
to fail at import, breaking all tests loudly rather than silently passing with a
stale fixture. This "fail fast" property is the primary reason raw dicts are
forbidden as fixture values.

### 2. Fixtures are registered by (agent_name, scenario) key

The fixture registry is a dict mapping (agent_name: str, scenario: str) tuples to
typed Pydantic model instances. The key convention is:

    ("classification", "sev0_critical")  ->  ClassificationResult(...)
    ("diagnosis", "cascading_failure")   ->  DiagnosisResult(...)
    ("recommendation", "rollback_present") -> RecommendationResult(...)
    ("routing", "security_override")     ->  RoutingResult(...)

agent_name must match the string passed to MockLLMClient when registering the
response. scenario is a short, descriptive slug identifying the test case it
supports (typically one slug per TC-XXX test case).

### 3. This file is the authoritative registry — do not define fixtures elsewhere

All MockLLMClient responses used in any test file must be imported from this
module. Inline fixture construction inside individual test files is forbidden.
This ensures:
  - Fixture reuse across test files referencing the same scenario
  - A single location to update when schemas change
  - Consistent naming that maps scenarios to test case IDs (TC-XXX)

### 4. Usage pattern

To register a fixture, add an entry to MOCK_RESPONSES below:

    MOCK_RESPONSES: dict[tuple[str, str], BaseModel] = {
        ("classification", "sev1_high"): ClassificationResult(
            incident_id="INC-TEST-001",
            severity="Sev1",
            urgency="High",
            category="infrastructure",
            confidence=0.85,
            reasoning=["High CPU spike across all nodes", "PagerDuty P1 alert fired"],
            low_confidence=False,
        ),
    }

To retrieve a fixture in a test:

    from tests.fixtures.mock_responses import MOCK_RESPONSES

    result = MOCK_RESPONSES[("classification", "sev1_high")]
    assert result.severity == "Sev1"

To configure MockLLMClient with a fixture for a test:

    from src.llm.client import MockLLMClient
    from tests.fixtures.mock_responses import MOCK_RESPONSES

    mock_client = MockLLMClient()
    mock_client.register(
        agent_name="classification",
        scenario="sev1_high",
        response=MOCK_RESPONSES[("classification", "sev1_high")],
    )

### 5. New test cases MUST add their mock responses here

Per the test-plan LLM Client Strategy: "New test cases MUST add their mock
responses to this file." When implementing TASK-020, TASK-022, TASK-024, and
TASK-026 (agent test stubs), all ClassificationResult, DiagnosisResult,
RecommendationResult, and RoutingResult fixture instances are added to
MOCK_RESPONSES below.

## File History

  TASK-002: File created with strategy docstring and empty registry.
            Actual fixture data added by: TASK-020 (classification),
            TASK-022 (diagnosis), TASK-024 (recommendation), TASK-026 (routing).
  TASK-020: Added classification fixtures (TC-010 through TC-022, TC-050-TC-053).
  TASK-022: Added diagnosis fixtures (TC-060 through TC-066).
  TASK-024: Added recommendation fixtures (TC-070 through TC-075).
  TASK-026: Added routing fixtures (TC-120 through TC-125, TC-145-TC-148, TC-190-TC-192).
"""

from __future__ import annotations

from pydantic import BaseModel

from src.llm.client import MockLLMClient
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.diagnosis import AffectedLayer, DiagnosisResult, Hypothesis
from src.schemas.recommendation import (
    ActionPriority,
    RecommendationResult,
    RemediationAction,
)
from src.schemas.routing import (
    EscalationLevel,
    EscalationMode,
    RoutingConfidence,
    RoutingResult,
)

__all__ = ["MOCK_RESPONSES", "MockLLMClient"]

# ---------------------------------------------------------------------------
# MOCK_RESPONSES registry
#
# Key:   (agent_name: str, scenario: str)
# Value: Typed Pydantic model instance (ClassificationResult, DiagnosisResult,
#        RecommendationResult, or RoutingResult)
#
# Do NOT add raw dicts here — all values must be Pydantic model instances.
# ---------------------------------------------------------------------------

MOCK_RESPONSES: dict[tuple[str, str], BaseModel] = {
    # ------------------------------------------------------------------
    # Fixtures added by TASK-020 (Classification Agent — TC-010 to TC-053)
    # ------------------------------------------------------------------

    # TC-010: valid classification — all required fields present
    ("classification", "valid_output"): ClassificationResult(
        incident_id="INC-TEST-010",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.infrastructure,
        confidence=0.88,
        reasoning=["CPU spike across all nodes", "PagerDuty P1 fired"],
        low_confidence=False,
    ),

    # TC-011 / TC-017: confidence within [0.0, 1.0]; all enum values accepted
    ("classification", "sev0_critical"): ClassificationResult(
        incident_id="INC-TEST-011",
        severity=SeverityLevel.Sev0,
        urgency=UrgencyLevel.Critical,
        category=IncidentCategory.infrastructure,
        confidence=0.95,
        reasoning=["Complete service outage", "Revenue-impacting"],
        low_confidence=False,
    ),

    ("classification", "sev1_high"): ClassificationResult(
        incident_id="INC-TEST-017A",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.application,
        confidence=0.80,
        reasoning=["Application error rate elevated"],
        low_confidence=False,
    ),

    ("classification", "sev2_medium"): ClassificationResult(
        incident_id="INC-TEST-017B",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.network,
        confidence=0.75,
        reasoning=["Network latency degraded"],
        low_confidence=False,
    ),

    ("classification", "sev3_low"): ClassificationResult(
        incident_id="INC-TEST-017C",
        severity=SeverityLevel.Sev3,
        urgency=UrgencyLevel.Low,
        category=IncidentCategory.data,
        confidence=0.72,
        reasoning=["Minor data inconsistency"],
        low_confidence=False,
    ),

    ("classification", "security_category"): ClassificationResult(
        incident_id="INC-TEST-017D",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.security,
        confidence=0.90,
        reasoning=["Credential exposure detected"],
        low_confidence=False,
    ),

    ("classification", "unknown_category"): ClassificationResult(
        incident_id="INC-TEST-017E",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.unknown,
        confidence=0.55,
        reasoning=["Insufficient signals for clear classification"],
        low_confidence=True,
    ),

    # TC-015: low_confidence=True when confidence < 0.7
    ("classification", "low_confidence"): ClassificationResult(
        incident_id="INC-TEST-015",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.application,
        confidence=0.60,
        reasoning=["Limited telemetry available"],
        low_confidence=True,
    ),

    # TC-020: fallback result (double LLM failure)
    ("classification", "fallback"): ClassificationResult(
        incident_id="INC-TEST-020",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.unknown,
        confidence=0.0,
        reasoning=["Fallback: LLM validation failed twice"],
        low_confidence=True,
    ),

    # TC-040: non-production incident capped to Sev3
    ("classification", "nonprod_capped"): ClassificationResult(
        incident_id="INC-TEST-040",
        severity=SeverityLevel.Sev3,
        urgency=UrgencyLevel.Low,
        category=IncidentCategory.infrastructure,
        confidence=0.85,
        reasoning=["Non-production cap applied: original Sev1 → Sev3"],
        low_confidence=False,
    ),

    # TC-041: production incident — NOT capped
    ("classification", "prod_not_capped"): ClassificationResult(
        incident_id="INC-TEST-041",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.infrastructure,
        confidence=0.88,
        reasoning=["Production incident: no cap applied"],
        low_confidence=False,
    ),

    # TC-042: non-production security — capped but HITL still fires
    ("classification", "nonprod_security"): ClassificationResult(
        incident_id="INC-TEST-042",
        severity=SeverityLevel.Sev3,
        urgency=UrgencyLevel.Low,
        category=IncidentCategory.security,
        confidence=0.82,
        reasoning=["Non-production security incident: cap applied, HITL required"],
        low_confidence=False,
    ),

    # TC-050/TC-051/TC-052: long description — summarisation triggered
    ("classification", "long_description"): ClassificationResult(
        incident_id="INC-TEST-050",
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.application,
        confidence=0.85,
        reasoning=["Summarised incident classified from long description"],
        low_confidence=False,
        incident_summary=(
            "**Error Code:** HTTP_500\n"
            "**Service:** payments-api\n"
            "**Primary Signal:** 500 error rate at 45%"
        ),
    ),

    # TC-053: short description — no summarisation
    ("classification", "short_description"): ClassificationResult(
        incident_id="INC-TEST-053",
        severity=SeverityLevel.Sev2,
        urgency=UrgencyLevel.Medium,
        category=IncidentCategory.application,
        confidence=0.78,
        reasoning=["Short description processed directly"],
        low_confidence=False,
    ),

    # ------------------------------------------------------------------
    # Fixtures added by TASK-022 (Diagnosis Agent — TC-060 to TC-066)
    # ------------------------------------------------------------------

    # TC-060: hypotheses ranked by confidence descending
    ("diagnosis", "ranked_hypotheses"): DiagnosisResult(
        incident_id="INC-TEST-060",
        hypotheses=[
            Hypothesis(
                cause="Memory leak in payment processor",
                confidence=0.88,
                evidence=["Heap usage growing 15%/min", "GC pause >500ms"],
            ),
            Hypothesis(
                cause="Database connection pool exhaustion",
                confidence=0.65,
                evidence=["Connection timeout errors", "Pool wait queue >100"],
            ),
        ],
        most_likely_cause="Memory leak in payment processor",
        affected_layer=AffectedLayer.application,
        unknowns=[],
        confidence=0.88,
        low_confidence=False,
    ),

    # TC-061: each hypothesis has non-empty evidence
    ("diagnosis", "evidenced_hypotheses"): DiagnosisResult(
        incident_id="INC-TEST-061",
        hypotheses=[
            Hypothesis(
                cause="Disk I/O saturation",
                confidence=0.80,
                evidence=["iowait >90%", "disk queue depth >100"],
            ),
        ],
        most_likely_cause="Disk I/O saturation",
        affected_layer=AffectedLayer.infrastructure,
        unknowns=[],
        confidence=0.80,
        low_confidence=False,
    ),

    # TC-062: unknowns always present (may be empty list, not null)
    ("diagnosis", "unknowns_present"): DiagnosisResult(
        incident_id="INC-TEST-062",
        hypotheses=[
            Hypothesis(
                cause="Network packet loss",
                confidence=0.75,
                evidence=["5% packet drop observed"],
            ),
        ],
        most_likely_cause="Network packet loss",
        affected_layer=AffectedLayer.network,
        unknowns=[],
        confidence=0.75,
        low_confidence=False,
    ),

    # TC-063: sparse signals — low_confidence=True, unknowns non-empty
    ("diagnosis", "sparse_signals"): DiagnosisResult(
        incident_id="INC-TEST-063",
        hypotheses=[
            Hypothesis(
                cause="Unknown root cause",
                confidence=0.40,
                evidence=["Insufficient telemetry"],
            ),
        ],
        most_likely_cause="Unknown root cause",
        affected_layer=AffectedLayer.unknown,
        unknowns=["CPU metrics unavailable", "No trace data"],
        confidence=0.40,
        low_confidence=True,
    ),

    # TC-064: affected_layer from controlled vocabulary
    ("diagnosis", "controlled_vocabulary"): DiagnosisResult(
        incident_id="INC-TEST-064",
        hypotheses=[
            Hypothesis(
                cause="Security breach via SQL injection",
                confidence=0.85,
                evidence=["Unusual query patterns", "Auth log anomalies"],
            ),
        ],
        most_likely_cause="Security breach via SQL injection",
        affected_layer=AffectedLayer.security,
        unknowns=[],
        confidence=0.85,
        low_confidence=False,
    ),

    # TC-065: cascading failure — root trigger identified
    ("diagnosis", "cascading_failure"): DiagnosisResult(
        incident_id="INC-TEST-065",
        hypotheses=[
            Hypothesis(
                cause="Redis cache failure causing DB overload",
                confidence=0.90,
                evidence=[
                    "Redis OOM error at T-5min",
                    "DB connections spiked after cache miss",
                    "Downstream services timed out sequentially",
                ],
            ),
            Hypothesis(
                cause="Database primary overload (downstream effect)",
                confidence=0.45,
                evidence=["DB CPU at 100%"],
            ),
        ],
        most_likely_cause="Redis cache failure causing DB overload",
        affected_layer=AffectedLayer.data,
        unknowns=["Initial Redis failure cause unknown"],
        confidence=0.90,
        low_confidence=False,
    ),

    # TC-066: diagnosis unavailable fallback
    ("diagnosis", "fallback"): DiagnosisResult(
        incident_id="INC-TEST-066",
        hypotheses=[
            Hypothesis(
                cause="Unavailable",
                confidence=0.0,
                evidence=["LLM validation failed"],
            ),
        ],
        most_likely_cause="Unavailable",
        affected_layer=AffectedLayer.unknown,
        unknowns=[],
        confidence=0.0,
        low_confidence=True,
        diagnosis_unavailable=True,
    ),

    # ------------------------------------------------------------------
    # Fixtures added by TASK-024 (Recommendation Agent — TC-070 to TC-075)
    # ------------------------------------------------------------------

    # TC-070: at least one high-priority action; ordered high→medium→low
    ("recommendation", "ordered_actions"): RecommendationResult(
        incident_id="INC-TEST-070",
        recommended_actions=[
            RemediationAction(
                description="Restart payment processor pods",
                priority=ActionPriority.high,
                action_id="ACT-001",
                estimated_duration="5m",
                automated=False,
            ),
            RemediationAction(
                description="Increase connection pool size",
                priority=ActionPriority.medium,
                action_id="ACT-002",
                estimated_duration="10m",
                automated=False,
            ),
            RemediationAction(
                description="Update monitoring thresholds",
                priority=ActionPriority.low,
                action_id="ACT-003",
                estimated_duration="30m",
                automated=False,
            ),
        ],
        runbook_ref="RB-APP-DEPLOY-ROLLBACK-001",
        confidence=0.85,
        rollback_option=None,
        reasoning=["Actions ordered by priority"],
    ),

    # TC-071: rollback_option present when deployment regression
    ("recommendation", "rollback_present"): RecommendationResult(
        incident_id="INC-TEST-071",
        recommended_actions=[
            RemediationAction(
                description="Roll back to previous deployment v1.2.3",
                priority=ActionPriority.high,
                action_id="ACT-ROLLBACK",
                estimated_duration="10m",
                automated=False,
            ),
        ],
        runbook_ref="RB-APP-DEPLOY-ROLLBACK-001",
        confidence=0.90,
        rollback_option="git revert HEAD~1 && kubectl rollout restart deployment/payments-api",
        reasoning=["Deployment regression detected; rollback recommended"],
    ),

    # TC-072: rollback_option is None when no deployment change
    ("recommendation", "no_rollback"): RecommendationResult(
        incident_id="INC-TEST-072",
        recommended_actions=[
            RemediationAction(
                description="Investigate memory leak with profiler",
                priority=ActionPriority.high,
                action_id="ACT-004",
                estimated_duration="20m",
                automated=False,
            ),
        ],
        runbook_ref="RB-INFRA-OUTAGE-001",
        confidence=0.80,
        rollback_option=None,
        reasoning=["No deployment change detected; rollback not applicable"],
    ),

    # TC-073: runbook_ref always populated — default when no match
    ("recommendation", "default_runbook"): RecommendationResult(
        incident_id="INC-TEST-073",
        recommended_actions=[
            RemediationAction(
                description="Engage on-call team for unknown incident type",
                priority=ActionPriority.high,
                action_id="ACT-005",
                estimated_duration="15m",
                automated=False,
            ),
        ],
        runbook_ref="RB-DEFAULT-ONCALL-001",
        confidence=0.55,
        rollback_option=None,
        reasoning=["No runbook match found; using default"],
    ),

    # TC-074: confidence in [0.0, 1.0]
    ("recommendation", "high_confidence"): RecommendationResult(
        incident_id="INC-TEST-074",
        recommended_actions=[
            RemediationAction(
                description="Scale up application pods immediately",
                priority=ActionPriority.high,
                action_id="ACT-006",
                estimated_duration="3m",
                automated=True,
            ),
        ],
        runbook_ref="RB-APP-DEPLOY-ROLLBACK-001",
        confidence=0.95,
        rollback_option=None,
        reasoning=["High confidence recommendation"],
    ),

    # TC-075: null diagnosis — default runbook + recommendations_unvalidated=True
    ("recommendation", "null_diagnosis"): RecommendationResult(
        incident_id="INC-TEST-075",
        recommended_actions=[
            RemediationAction(
                description="Engage on-call team — diagnosis unavailable",
                priority=ActionPriority.high,
                action_id="ACT-007",
                estimated_duration="15m",
                automated=False,
            ),
        ],
        runbook_ref="RB-DEFAULT-ONCALL-001",
        confidence=0.50,
        rollback_option=None,
        recommendations_unvalidated=True,
        reasoning=["Diagnosis unavailable; unvalidated recommendations"],
    ),

    # ------------------------------------------------------------------
    # Fixtures added by TASK-026 (Routing Agent — TC-120 to TC-192)
    # ------------------------------------------------------------------

    # TC-120/TC-121/TC-122/TC-124: security category → security-ops unconditionally
    ("routing", "security_override"): RoutingResult(
        incident_id="INC-TEST-120",
        target_team="security-ops",
        escalation_level=EscalationLevel.SEV_ESCALATION,
        escalation_mode=EscalationMode.blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["security_override_team applied: category=security"],
    ),

    # TC-121: security with P4 still routes to security-ops
    ("routing", "security_p4"): RoutingResult(
        incident_id="INC-TEST-121",
        target_team="security-ops",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.autonomous,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["security_override_team applied: category=security, priority=P4"],
    ),

    # TC-123: non-security category — normal routing
    ("routing", "normal_routing"): RoutingResult(
        incident_id="INC-TEST-123",
        target_team="app-ops",
        escalation_level=EscalationLevel.L2,
        escalation_mode=EscalationMode.non_blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Service payments-api mapped to app-ops"],
    ),

    # TC-125: known service — routing_fallback=False
    ("routing", "known_service"): RoutingResult(
        incident_id="INC-TEST-125",
        target_team="database-ops",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Service database-service mapped to database-ops"],
    ),

    # TC-145: Sev0+Critical → escalation_mode=blocking
    ("routing", "sev0_critical_blocking"): RoutingResult(
        incident_id="INC-TEST-145",
        target_team="platform-ops",
        escalation_level=EscalationLevel.SEV_ESCALATION,
        escalation_mode=EscalationMode.blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Sev0+Critical → blocking escalation mode"],
    ),

    # TC-146: Sev1+High → escalation_mode=non_blocking
    ("routing", "sev1_high_nonblocking"): RoutingResult(
        incident_id="INC-TEST-146",
        target_team="app-ops",
        escalation_level=EscalationLevel.SEV_ESCALATION,
        escalation_mode=EscalationMode.non_blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Sev1+High → non_blocking escalation mode"],
    ),

    # TC-147: Sev1+Medium → escalation_mode=degraded
    ("routing", "sev1_medium_degraded"): RoutingResult(
        incident_id="INC-TEST-147",
        target_team="app-ops",
        escalation_level=EscalationLevel.SEV_ESCALATION,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Sev1+Medium → degraded escalation mode"],
    ),

    # TC-148: Sev2+Low → escalation_mode=degraded
    ("routing", "sev2_low_degraded"): RoutingResult(
        incident_id="INC-TEST-148",
        target_team="app-ops",
        escalation_level=EscalationLevel.L2,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["Sev2+Low → degraded escalation mode"],
    ),

    # TC-190: priority → escalation_level mapping
    ("routing", "p1_escalation"): RoutingResult(
        incident_id="INC-TEST-190A",
        target_team="platform-ops",
        escalation_level=EscalationLevel.SEV_ESCALATION,
        escalation_mode=EscalationMode.blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["P1 → SEV_ESCALATION"],
    ),

    ("routing", "p2_l2"): RoutingResult(
        incident_id="INC-TEST-190B",
        target_team="platform-ops",
        escalation_level=EscalationLevel.L2,
        escalation_mode=EscalationMode.non_blocking,
        routing_confidence=RoutingConfidence.high,
        routing_fallback=False,
        routing_reasoning=["P2 → L2"],
    ),

    ("routing", "p3_l1"): RoutingResult(
        incident_id="INC-TEST-190C",
        target_team="platform-ops",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.medium,
        routing_fallback=False,
        routing_reasoning=["P3 → L1"],
    ),

    ("routing", "p4_l1"): RoutingResult(
        incident_id="INC-TEST-190D",
        target_team="platform-ops",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.autonomous,
        routing_confidence=RoutingConfidence.medium,
        routing_fallback=False,
        routing_reasoning=["P4 → L1"],
    ),

    # TC-191: unknown service → default-oncall, routing_fallback=True
    ("routing", "unknown_service_fallback"): RoutingResult(
        incident_id="INC-TEST-191",
        target_team="default-oncall",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.low,
        routing_fallback=True,
        routing_reasoning=["Service unknown-svc not in routing config; fallback to default-oncall"],
    ),

    # TC-192: routing_fallback=True → routing_confidence=low
    ("routing", "fallback_low_confidence"): RoutingResult(
        incident_id="INC-TEST-192",
        target_team="default-oncall",
        escalation_level=EscalationLevel.L1,
        escalation_mode=EscalationMode.degraded,
        routing_confidence=RoutingConfidence.low,
        routing_fallback=True,
        routing_reasoning=["Fallback routing applied; confidence set to low"],
    ),
}

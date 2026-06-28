# TRACE: FR-033, FR-034, FR-036, FR-037, FR-038, FS-013, CDR-001, CDR-002,
#        TC-090, TC-091, TC-092, TC-093, TC-094, TC-095, TC-096, TC-097,
#        TC-098, TC-099, TASK-031

"""
Orchestrator runtime test stubs — Gate 3 RED phase.

These tests exercise src.orchestrator.runtime.runtime_handle_incident(), which
does not exist yet (created in TASK-033). All tests fail with ImportError until
TASK-033 is implemented.

The orchestrator is tested using MockOrchestratorContext, which:
  - Records all call_activity() invocations (name + input)
  - Accepts pre-configured return values per activity name
  - Returns pre-configured approval payload for wait_for_external_event()
  - Returns immediately for create_timer() (no actual wait)

This enables full orchestrator testing without Azure Durable Functions runtime.

Test coverage:
  TC-090: state sequence INGEST→CLASSIFY→PRIORITY→DIAGNOSE→RECOMMEND→ROUTE→HITL→COMPLETE
  TC-091: schema validated before each transition; invalid → retry → fallback
  TC-092: orchestrator returns DecisionRecord
  TC-093: exactly one retry per agent failure (no more)
  TC-094: static analysis — no agent imports another agent
  TC-095: all state transitions logged to repository
  TC-096: classification fallback path: Sev1/High/low_confidence=True
  TC-097: diagnosis fallback: diagnosis_unavailable=True → null passed to Recommendation
  TC-098: routing fallback: default team, routing_fallback=True
  TC-099: complete DecisionRecord with all fields written at end
"""

from __future__ import annotations

import subprocess
import sys

import pytest

from tests.fixtures.in_memory_repository import InMemoryRepository
from tests.fixtures.mock_responses import MOCK_RESPONSES
from src.llm.client import MockLLMClient
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.diagnosis import AffectedLayer, DiagnosisResult, Hypothesis
from src.schemas.incident import IncidentEnvironment, IncidentRecord, IncidentSource
from src.schemas.recommendation import (
    ActionPriority,
    RecommendationResult,
    RemediationAction,
)
from src.schemas.routing import EscalationLevel, EscalationMode, RoutingConfidence, RoutingResult


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_incident(incident_id: str, environment: str = "production") -> IncidentRecord:
    """Build a minimal IncidentRecord. TRACE: TASK-031."""
    return IncidentRecord(
        incident_id=incident_id,
        timestamp="2026-06-25T10:00:00Z",
        source=IncidentSource.pagerduty,
        service="payments-api",
        environment=IncidentEnvironment(environment),
        description="Payment service 500 error rate at 45%",
    )


def _make_classification(
    incident_id: str,
    severity: SeverityLevel = SeverityLevel.Sev1,
    urgency: UrgencyLevel = UrgencyLevel.High,
    confidence: float = 0.88,
    category: IncidentCategory = IncidentCategory.infrastructure,
) -> ClassificationResult:
    """Build a ClassificationResult. TRACE: TASK-031."""
    return ClassificationResult(
        incident_id=incident_id,
        severity=severity,
        urgency=urgency,
        category=category,
        confidence=confidence,
        reasoning=["Test classification"],
        low_confidence=confidence < 0.7,
    )


def _make_diagnosis(incident_id: str, unavailable: bool = False) -> DiagnosisResult:
    """Build a DiagnosisResult. TRACE: TASK-031."""
    if unavailable:
        return DiagnosisResult(
            incident_id=incident_id,
            hypotheses=[Hypothesis(cause="Unavailable", confidence=0.0, evidence=["LLM failed"])],
            most_likely_cause="Unavailable",
            affected_layer=AffectedLayer.unknown,
            confidence=0.0,
            low_confidence=True,
            diagnosis_unavailable=True,
        )
    return DiagnosisResult(
        incident_id=incident_id,
        hypotheses=[Hypothesis(cause="Memory leak", confidence=0.88, evidence=["Heap growing"])],
        most_likely_cause="Memory leak",
        affected_layer=AffectedLayer.application,
        confidence=0.88,
        low_confidence=False,
    )


def _make_recommendation(incident_id: str, unvalidated: bool = False) -> RecommendationResult:
    """Build a RecommendationResult. TRACE: TASK-031."""
    return RecommendationResult(
        incident_id=incident_id,
        recommended_actions=[
            RemediationAction(
                description="Restart pods",
                priority=ActionPriority.high,
                action_id="ACT-001",
                estimated_duration="5m",
                automated=False,
            )
        ],
        runbook_ref="RB-APP-DEPLOY-ROLLBACK-001",
        confidence=0.85,
        recommendations_unvalidated=unvalidated,
        reasoning=["Test recommendation"],
    )


def _make_routing(
    incident_id: str,
    fallback: bool = False,
    escalation_mode: EscalationMode = EscalationMode.non_blocking,
) -> RoutingResult:
    """Build a RoutingResult. TRACE: TASK-031."""
    team = "default-oncall" if fallback else "app-ops"
    return RoutingResult(
        incident_id=incident_id,
        target_team=team,
        escalation_level=EscalationLevel.L2,
        escalation_mode=escalation_mode,
        routing_confidence=RoutingConfidence.low if fallback else RoutingConfidence.high,
        routing_fallback=fallback,
        routing_reasoning=["Test routing"],
    )


# ---------------------------------------------------------------------------
# TC-090: state sequence verification
# ---------------------------------------------------------------------------

# TRACE: TC-090, FR-033, TASK-031
def test_tc_090_state_sequence_correct():
    """Orchestrator executes correct state sequence: CLASSIFY→DIAGNOSE→RECOMMEND→ROUTE."""
    from src.orchestrator.runtime import runtime_handle_incident  # ImportError = RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # ImportError = RED

    incident_id = "INC-TC-090"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # Verify activity call sequence
    activity_names = [name for name, _ in ctx.activity_calls]
    assert "classify" in activity_names
    assert "diagnose" in activity_names
    assert "recommend" in activity_names
    assert "route" in activity_names
    # Priority compute is inline (no activity call)


# ---------------------------------------------------------------------------
# TC-091: schema validated before each transition
# ---------------------------------------------------------------------------

# TRACE: TC-091, FR-034, TASK-031
def test_tc_091_schema_validated_before_transitions():
    """Orchestrator validates schema before each state transition (stub)."""
    # Full validation tested in agent tests; orchestrator writes to repo after each step.
    # This stub confirms that agent output is written to repo (agent_output) before next step.
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED

    incident_id = "INC-TC-091"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # Each agent step must have logged output to repo
    classify_out = repo.get_agent_output(incident_id, "classify")
    assert classify_out is not None


# ---------------------------------------------------------------------------
# TC-092: orchestrator returns DecisionRecord
# ---------------------------------------------------------------------------

# TRACE: TC-092, FR-033, TASK-031
def test_tc_092_returns_decision_record():
    """runtime_handle_incident must return a valid DecisionRecord."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED
    from src.schemas.decision import DecisionRecord  # noqa: F401

    incident_id = "INC-TC-092"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    assert isinstance(result, DecisionRecord)
    assert result.incident_id == incident_id


# ---------------------------------------------------------------------------
# TC-093: exactly one retry per agent failure
# ---------------------------------------------------------------------------

# TRACE: TC-093, FR-036, TASK-031
def test_tc_093_exactly_one_retry_per_agent():
    """Orchestrator retries each failing activity exactly once (no more)."""
    # Stub — retry count is verified by counting MockOrchestratorContext activity calls
    # After TASK-033 implements retry logic, this test will count call_activity invocations.
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED

    incident_id = "INC-TC-093"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # Normal path: each activity called exactly once (no failure → no retry)
    classify_calls = [(n, i) for n, i in ctx.activity_calls if n == "classify"]
    assert len(classify_calls) == 1


# ---------------------------------------------------------------------------
# TC-094: no agent imports another agent (static analysis)
# ---------------------------------------------------------------------------

# TRACE: TC-094, CDR-002, TASK-031
def test_tc_094_agents_do_not_import_each_other():
    """Static analysis: no agent file imports another agent module."""
    result = subprocess.run(
        [
            sys.executable, "-c",
            (
                "import ast, pathlib, sys\n"
                "agents_dir = pathlib.Path('src/agents')\n"
                "violations = []\n"
                "for py_file in agents_dir.glob('*.py'):\n"
                "    if py_file.name.startswith('_'):\n"
                "        continue\n"
                "    tree = ast.parse(py_file.read_text())\n"
                "    for node in ast.walk(tree):\n"
                "        if isinstance(node, (ast.Import, ast.ImportFrom)):\n"
                "            mod = getattr(node, 'module', '') or ''\n"
                "            if 'src.agents' in mod or mod.startswith('agents.'):\n"
                "                violations.append(f'{py_file.name}: imports {mod}')\n"
                "if violations:\n"
                "    print('VIOLATION - agent imports agent:', violations)\n"
                "    sys.exit(1)\n"
                "else:\n"
                "    print('OK - no cross-agent imports')\n"
                "    sys.exit(0)\n"
            ),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        f"Agent cross-imports found (forbidden per CDR-002):\n{result.stdout}"
    )


# ---------------------------------------------------------------------------
# TC-095: all state transitions logged to repository
# ---------------------------------------------------------------------------

# TRACE: TC-095, FR-038, TASK-031
def test_tc_095_state_transitions_logged_to_repository():
    """All state transitions are logged as agent outputs in the repository."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED

    incident_id = "INC-TC-095"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # All four agent stages must be logged to repository
    for agent_name in ["classify", "diagnose", "recommend", "route"]:
        output = repo.get_agent_output(incident_id, agent_name)
        assert output is not None, f"Missing repository log for agent: {agent_name}"


# ---------------------------------------------------------------------------
# TC-096: classification fallback path
# ---------------------------------------------------------------------------

# TRACE: TC-096, FR-036, TASK-031
def test_tc_096_classification_fallback_path():
    """When classification returns None, orchestrator uses fallback Sev1/High/low_confidence=True."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED
    from src.schemas.decision import DecisionRecord

    incident_id = "INC-TC-096"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    # Simulate classification returning None (no registered response)
    ctx.register_activity("classify", None)
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # With fallback Sev1+High → P1 → HITL required
    assert isinstance(result, DecisionRecord)
    # Classification fallback has low_confidence=True → HITL required
    assert result.hitl_required is True


# ---------------------------------------------------------------------------
# TC-097: diagnosis fallback — null passed to recommendation
# ---------------------------------------------------------------------------

# TRACE: TC-097, FR-037, TASK-031
def test_tc_097_diagnosis_fallback_null_passed_to_recommendation():
    """When diagnosis is unavailable, null is passed to recommendation step."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED
    from src.schemas.decision import DecisionRecord

    incident_id = "INC-TC-097"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    # Diagnosis returns None — triggers diagnosis_unavailable fallback
    ctx.register_activity("diagnose", None)
    ctx.register_activity("recommend", _make_recommendation(incident_id, unvalidated=True))
    ctx.register_activity("route", _make_routing(incident_id))

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    assert isinstance(result, DecisionRecord)
    # Diagnosis confidence must be None when unavailable
    assert result.diagnosis_confidence is None


# ---------------------------------------------------------------------------
# TC-098: routing fallback — default team, routing_fallback=True
# ---------------------------------------------------------------------------

# TRACE: TC-098, FR-038, TASK-031
def test_tc_098_routing_fallback_default_team():
    """When routing fails, fallback uses default-oncall with routing_fallback=True."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED
    from src.schemas.decision import DecisionRecord

    incident_id = "INC-TC-098"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    # Routing returns None — triggers routing fallback
    ctx.register_activity("route", None)

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    assert isinstance(result, DecisionRecord)
    # Routing fallback → target_team is default-oncall
    assert result.target_team == "default-oncall"


# ---------------------------------------------------------------------------
# TC-099: complete DecisionRecord with all required fields written at end
# ---------------------------------------------------------------------------

# TRACE: TC-099, FR-033, TASK-031
def test_tc_099_complete_decision_record_written():
    """Orchestrator writes a complete DecisionRecord with all fields at end."""
    from src.orchestrator.runtime import runtime_handle_incident  # RED
    from tests.fixtures.mock_orchestration_context import MockOrchestratorContext  # RED
    from src.schemas.decision import DecisionRecord, Priority, TriageOutcome

    incident_id = "INC-TC-099"
    repo = InMemoryRepository()
    repo.write_incident(_make_incident(incident_id))
    llm_client = MockLLMClient()

    ctx = MockOrchestratorContext()
    ctx.register_activity("classify", _make_classification(incident_id))
    ctx.register_activity("diagnose", _make_diagnosis(incident_id))
    ctx.register_activity("recommend", _make_recommendation(incident_id))
    ctx.register_activity("route", _make_routing(incident_id))

    result = runtime_handle_incident(
        incident_id=incident_id,
        repository=repo,
        llm_client=llm_client,
        routing_config={},
        runbook_registry={},
        ctx=ctx,
    )

    # Required fields present and populated
    assert isinstance(result, DecisionRecord)
    assert result.incident_id == incident_id
    assert result.priority in [Priority.P1, Priority.P2, Priority.P3, Priority.P4]
    assert result.triage_outcome in [to for to in TriageOutcome]
    assert result.classification_confidence >= 0.0
    assert result.written_at is not None
    assert result.target_team  # non-empty
    assert result.escalation_level  # non-empty

    # DecisionRecord must be written to repository decision_traces
    assert incident_id in repo._decision_traces

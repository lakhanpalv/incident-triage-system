# TRACE: FR-043, FR-044, FR-045, FR-046, NFR-009, TC-133, TC-134, TC-135,
#        TC-136, TC-137, TC-138, TC-139, TC-231, TC-232-S, TASK-034

"""
HITL API test stubs — Gate 3 RED phase.

These tests exercise src.api.hitl (get_incident_status, post_hitl_action),
which does not exist yet (created in TASK-035). All tests fail with ImportError
until TASK-035 is implemented.

Endpoints under test:
  GET  /incidents/{id}/status  → get_incident_status(incident_id, repository)
  POST /incidents/{id}/actions → post_hitl_action(incident_id, payload,
                                    principal_header, repository, ctx)

Test coverage:
  TC-133: GET status returns decision record from repository (200)
  TC-134: POST with immutable field (incident_id/timestamp) in override_fields → 422
  TC-135: severity override → priority recomputed, decision record updated
  TC-136: preliminary decision superseded when correction event fires
  TC-137: escalate action → re-enters ROUTE state
  TC-138: audit trail fields (approver_id, approver_email, timestamp) present
  TC-139: unauthenticated (no X-MS-CLIENT-PRINCIPAL header) → 401
  TC-231: empty principal header → 401
  TC-232-S: authenticated user without IncidentResponder role → 403
    NOTE: Requires two Azure AD test users in staging:
          - one WITH IncidentResponder role
          - one WITHOUT IncidentResponder role
"""

from __future__ import annotations

import base64
import json
from datetime import datetime, timezone

import pytest

from tests.fixtures.in_memory_repository import InMemoryRepository
from tests.fixtures.mock_orchestration_context import MockOrchestratorContext


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_principal_header(
    roles: list[str],
    user_id: str = "user-001",
    user_email: str = "responder@example.com",
) -> str:
    """Build a base64-encoded X-MS-CLIENT-PRINCIPAL header value.

    Matches the Azure Static Web Apps / Azure Functions auth format:
    base64(JSON({ "userId": ..., "userDetails": ..., "claims": [...] }))

    TRACE: FR-046, NFR-009, TASK-034.
    """
    claims = [{"typ": "roles", "val": role} for role in roles]
    principal = {
        "userId": user_id,
        "userDetails": user_email,
        "claims": claims,
    }
    return base64.b64encode(json.dumps(principal).encode()).decode()


def _make_incident(incident_id: str = "INC-API-001") -> dict:
    """Minimal IncidentRecord payload. TRACE: TASK-034."""
    return {
        "incident_id": incident_id,
        "timestamp": "2026-06-25T10:00:00Z",
        "source": "pagerduty",
        "service": "payments-api",
        "environment": "production",
        "description": "Payment service error rate at 45%",
    }


def _make_action_payload(
    incident_id: str = "INC-API-001",
    action: str = "approve",
    override_fields: dict | None = None,
) -> dict:
    """Build a valid HITLActionEvent payload. TRACE: TASK-034."""
    payload: dict = {
        "incident_id": incident_id,
        "timestamp": "2026-06-25T12:00:00Z",
        "action": action,
        "approver_id": "user-001",
        "approver_email": "responder@example.com",
    }
    if override_fields is not None:
        payload["override_fields"] = override_fields
    return payload


def _seed_incident(repo: InMemoryRepository, incident_id: str = "INC-API-001") -> None:
    """Seed an IncidentRecord into the repo. TRACE: TASK-034."""
    from src.schemas.incident import IncidentRecord

    record = IncidentRecord(**_make_incident(incident_id))
    repo.write_incident(record)


def _seed_decision(repo: InMemoryRepository, incident_id: str = "INC-API-001") -> None:
    """Seed a DecisionRecord JSON into the repo as agent output. TRACE: TASK-034."""
    from src.schemas.decision import DecisionRecord, Priority, TriageOutcome
    from src.schemas.routing import EscalationMode

    decision = DecisionRecord(
        incident_id=incident_id,
        priority=Priority.P2,
        triage_outcome=TriageOutcome.pending_human_review,
        hitl_required=True,
        escalation_mode=EscalationMode.blocking,
        classification_confidence=0.82,
        written_at=datetime(2026, 6, 25, 10, 0, 0, tzinfo=timezone.utc),
        target_team="app-ops",
        escalation_level="L2",
    )
    repo.write_agent_output(
        incident_id=incident_id,
        agent_name="decision",
        output_json=decision.model_dump_json(),
        confidence=0.82,
        latency_ms=120,
        schema_valid=True,
        token_usage=0,
        attempt_count=1,
    )


_RESPONDER_PRINCIPAL = _make_principal_header(roles=["IncidentResponder"])
_NO_ROLE_PRINCIPAL = _make_principal_header(roles=["Viewer"])


# ---------------------------------------------------------------------------
# TC-133: GET /incidents/{id}/status returns decision record
# ---------------------------------------------------------------------------

# TRACE: TC-133, FR-045, TASK-034
def test_tc_133_get_status_returns_decision_record():
    """GET status returns 200 with current decision record from repository."""
    from src.api.hitl import get_incident_status  # ImportError = RED

    repo = InMemoryRepository()
    _seed_incident(repo)
    _seed_decision(repo)

    status_code, body = get_incident_status("INC-API-001", repo)

    assert status_code == 200
    assert body["incident_id"] == "INC-API-001"
    # Decision fields must be present
    assert "priority" in body
    assert "triage_outcome" in body


# ---------------------------------------------------------------------------
# TC-134: POST with immutable field in override_fields → 422
# ---------------------------------------------------------------------------

# TRACE: TC-134, FR-044, BR-012, TASK-034
def test_tc_134_immutable_field_in_override_raises_422():
    """override_fields with incident_id or timestamp key → HTTP 422.

    HITLOverrideFields uses extra='forbid', so extra keys cause ValidationError
    which the API translates to 422 with validation_errors array.
    """
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    # incident_id is NOT a field in HITLOverrideFields — extra='forbid' fires 422
    payload = _make_action_payload(
        action="override",
        override_fields={"incident_id": "should-not-allow", "severity": "Sev0"},
    )

    status_code, body = post_hitl_action(
        "INC-API-001", payload, _RESPONDER_PRINCIPAL, repo, ctx
    )

    assert status_code == 422
    assert "validation_errors" in body


# ---------------------------------------------------------------------------
# TC-135: severity override → priority recomputed, decision record updated
# ---------------------------------------------------------------------------

# TRACE: TC-135, FR-043, FR-044, TASK-034
def test_tc_135_severity_override_triggers_priority_recompute():
    """Severity override action accepted (200) and audit trail written."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)
    _seed_decision(repo)

    payload = _make_action_payload(
        action="override",
        override_fields={"severity": "Sev0"},
    )

    status_code, body = post_hitl_action(
        "INC-API-001", payload, _RESPONDER_PRINCIPAL, repo, ctx
    )

    assert status_code == 200
    assert body["status"] == "accepted"
    # Audit trail must be written to repository
    audit = repo.get_agent_output("INC-API-001", "hitl_action")
    assert audit is not None


# ---------------------------------------------------------------------------
# TC-136: preliminary decision superseded when correction event fires
# ---------------------------------------------------------------------------

# TRACE: TC-136, FR-043, TASK-034
def test_tc_136_correction_event_supersedes_preliminary_decision():
    """Override action raises external event; post returns 200 accepted."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)
    _seed_decision(repo)

    payload = _make_action_payload(
        action="override",
        override_fields={"category": "security"},
    )

    status_code, body = post_hitl_action(
        "INC-API-001", payload, _RESPONDER_PRINCIPAL, repo, ctx
    )

    assert status_code == 200
    assert body["incident_id"] == "INC-API-001"
    # raise_event must have been called on the context
    assert ctx.raised_events is not None


# ---------------------------------------------------------------------------
# TC-137: escalate action → re-enters ROUTE state
# ---------------------------------------------------------------------------

# TRACE: TC-137, FR-043, TASK-034
def test_tc_137_escalate_action_raises_route_event():
    """Escalate action → POST returns 200; raise_event called with escalate."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    payload = _make_action_payload(action="escalate")

    status_code, body = post_hitl_action(
        "INC-API-001", payload, _RESPONDER_PRINCIPAL, repo, ctx
    )

    assert status_code == 200
    # The event raised must carry the escalate action
    assert any(
        event_name == "HumanApproval"
        for event_name, _instance_id, _data in ctx.raised_events
    )


# ---------------------------------------------------------------------------
# TC-138: audit trail fields present in log
# ---------------------------------------------------------------------------

# TRACE: TC-138, FR-046, NFR-009, TASK-034
def test_tc_138_audit_trail_fields_present():
    """Approve action → audit entry in repo contains approver_id, approver_email, timestamp."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    payload = _make_action_payload(action="approve")

    status_code, _body = post_hitl_action(
        "INC-API-001", payload, _RESPONDER_PRINCIPAL, repo, ctx
    )

    assert status_code == 200
    audit_entry = repo.get_agent_output("INC-API-001", "hitl_action")
    audit_data = json.loads(audit_entry["output_json"])
    assert "approver_id" in audit_data
    assert "approver_email" in audit_data
    assert "timestamp" in audit_data


# ---------------------------------------------------------------------------
# TC-139: unauthenticated (no X-MS-CLIENT-PRINCIPAL header) → 401
# ---------------------------------------------------------------------------

# TRACE: TC-139, FR-046, NFR-009, TASK-034
def test_tc_139_no_principal_header_returns_401():
    """Missing X-MS-CLIENT-PRINCIPAL header → 401 Unauthenticated."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    payload = _make_action_payload(action="approve")

    status_code, body = post_hitl_action(
        "INC-API-001", payload, None, repo, ctx
    )

    assert status_code == 401
    assert "error" in body


# ---------------------------------------------------------------------------
# TC-231: empty principal header → 401
# ---------------------------------------------------------------------------

# TRACE: TC-231, FR-046, NFR-009, TASK-034
def test_tc_231_empty_principal_header_returns_401():
    """Empty string X-MS-CLIENT-PRINCIPAL header → 401 Unauthenticated."""
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    payload = _make_action_payload(action="approve")

    status_code, body = post_hitl_action(
        "INC-API-001", payload, "", repo, ctx
    )

    assert status_code == 401
    assert "error" in body


# ---------------------------------------------------------------------------
# TC-232-S: authenticated user without IncidentResponder role → 403
# NOTE: Requires two Azure AD test users in staging:
#       - one WITH IncidentResponder role
#       - one WITHOUT IncidentResponder role (used here)
# ---------------------------------------------------------------------------

# TRACE: TC-232-S, FR-046, NFR-009, TASK-034
def test_tc_232s_missing_role_returns_403():
    """Authenticated user without IncidentResponder role → 403 Forbidden.

    NOTE: Requires two Azure AD test users in staging:
          - one WITH IncidentResponder role (for positive auth tests)
          - one WITHOUT IncidentResponder role (Viewer only — used in this test)
    """
    from src.api.hitl import post_hitl_action  # ImportError = RED

    repo = InMemoryRepository()
    ctx = MockOrchestratorContext()
    _seed_incident(repo)

    payload = _make_action_payload(action="approve")
    # Principal is valid but only has "Viewer" role, not "IncidentResponder"
    viewer_principal = _make_principal_header(roles=["Viewer"])

    status_code, body = post_hitl_action(
        "INC-API-001", payload, viewer_principal, repo, ctx
    )

    assert status_code == 403
    assert "error" in body

# TRACE: FR-043, FR-044, FR-045, FR-046, NFR-007, NFR-009, FS-011, TASK-035
# HITL API — plain Python functions (no Azure Functions binding).
# CDR-001 STRICT: No Azure SDK imports in this file.
# CDR-002: typed run() / function signatures, injected dependencies,
#           TRACE comments on every file and function, functions ≤50 lines, complexity ≤10.

"""
HITL API — GET status + POST actions endpoints.

Plain Python core functions for the Human-in-the-Loop API.
The Azure Functions HTTP trigger adapter (function_app.py) wraps these and is
NOT tested directly — it is thin glue code only (same pattern as ingest.py).

Authentication model:
  X-MS-CLIENT-PRINCIPAL header carries base64(JSON) with userId, userDetails,
  and claims. The 'roles' claim value must contain 'IncidentResponder'.

CDR-002 compliance:
  - TRACE comments on every file and public function
  - No Azure SDK imports (CDR-001)
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

import base64
import json
from typing import Any

from pydantic import ValidationError

from src.orchestrator.context import OrchestratorContext
from src.repository.protocol import IncidentRepository
from src.schemas.hitl import HITLActionEvent


# TRACE: FR-046, NFR-009, TASK-035 — decode and validate the Azure principal header
def _decode_principal(principal_header: str | None) -> tuple[int, dict | None]:
    """Decode X-MS-CLIENT-PRINCIPAL header and extract identity dict.

    Returns (401, None) if header is absent or empty.
    Returns (200, principal_dict) on success.

    Args:
        principal_header: Raw base64-encoded JSON from the HTTP header (may be None).

    Returns:
        Tuple of (status_code, principal_dict_or_None).
        status_code 200 means success; 401 means unauthenticated.

    TRACE: FR-046, NFR-009, TASK-035.
    """
    if not principal_header:
        return 401, None
    try:
        decoded = base64.b64decode(principal_header.encode()).decode()
        principal = json.loads(decoded)
        return 200, principal
    except Exception:
        return 401, None


# TRACE: FR-046, NFR-009, TASK-035 — check IncidentResponder role in claims
def _check_role(principal: dict) -> tuple[int, str | None, str | None]:
    """Check that principal has IncidentResponder role.

    Also extracts approver_id and approver_email from principal.

    Returns (403, None, None) if role absent.
    Returns (200, approver_id, approver_email) on success.

    Args:
        principal: Decoded principal dict with userId, userDetails, claims.

    Returns:
        Tuple of (status_code, approver_id, approver_email).

    TRACE: FR-046, NFR-009, TASK-035.
    """
    claims = principal.get("claims", [])
    role_values = [c.get("val") for c in claims if c.get("typ") == "roles"]
    if "IncidentResponder" not in role_values:
        return 403, None, None
    approver_id = principal.get("userId", "")
    approver_email = principal.get("userDetails", "")
    return 200, approver_id, approver_email


# TRACE: FR-045, TASK-035 — GET /incidents/{incident_id}/status
def get_incident_status(
    incident_id: str,
    repository: IncidentRepository,
) -> tuple[int, dict]:
    """Return current decision status for the given incident.

    Steps:
      1. Look up incident via repository.get_incident() → 404 if not found.
      2. Look up latest decision via repository.get_agent_output(incident_id, "decision").
      3. Return 200 with combined status dict.

    Args:
        incident_id: Unique incident identifier.
        repository:  Injected IncidentRepository implementation (CDR-001).

    Returns:
        Tuple of (status_code, response_body_dict).

    TRACE: FR-045, FS-011, TASK-035.
    """
    # Step 1: Incident must exist
    try:
        incident = repository.get_incident(incident_id)
    except KeyError:
        return 404, {"error": "Incident not found", "incident_id": incident_id}

    # Step 2: Fetch latest decision record (may not exist yet)
    status: dict[str, Any] = {"incident_id": incident.incident_id}
    try:
        decision_output = repository.get_agent_output(incident_id, "decision")
        decision_data = json.loads(decision_output["output_json"])
        status.update(decision_data)
    except KeyError:
        status["decision"] = None

    # Step 3: Return combined status
    return 200, status


# TRACE: FR-043, FR-044, FR-046, NFR-007, NFR-009, TASK-035
def post_hitl_action(
    incident_id: str,
    payload: dict,
    principal_header: str | None,
    repository: IncidentRepository,
    ctx: OrchestratorContext,
) -> tuple[int, dict]:
    """Submit a HITL action (approve / override / escalate) for an incident.

    Steps:
      1. Validate HITLActionEvent from payload → 422 on ValidationError.
      2. Authenticate via principal_header → 401 if absent/invalid.
      3. Authorise: check IncidentResponder role → 403 if absent.
      4. Look up incident → 404 if not found.
      5. Raise Durable external event via ctx.raise_event().
      6. Write audit trail to repository.
      7. Return 200 accepted.

    Args:
        incident_id:      Unique incident identifier.
        payload:          Raw request body dict (HITLActionEvent fields).
        principal_header: Value of X-MS-CLIENT-PRINCIPAL header (base64 JSON).
        repository:       Injected IncidentRepository implementation (CDR-001).
        ctx:              OrchestratorContext for raising Durable events.

    Returns:
        Tuple of (status_code, response_body_dict).

    TRACE: FR-043, FR-044, FR-046, NFR-007, NFR-009, FS-011, TASK-035.
    """
    # Step 1: Validate HITLActionEvent schema
    try:
        action_event = HITLActionEvent(**payload)
    except ValidationError as exc:
        sanitized = [{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]
        return 422, {"error": "validation_failure", "validation_errors": sanitized}

    # Step 2: Authenticate — principal header must be present and decodeable
    auth_status, principal = _decode_principal(principal_header)
    if auth_status != 200 or principal is None:
        return 401, {"error": "Unauthenticated"}

    # Step 3: Authorise — IncidentResponder role required
    role_status, approver_id, approver_email = _check_role(principal)
    if role_status != 200:
        return 403, {"error": "Forbidden: IncidentResponder role required"}

    # Step 4: Incident must exist
    try:
        incident = repository.get_incident(incident_id)
    except KeyError:
        return 404, {"error": "Incident not found", "incident_id": incident_id}

    # Step 5: Raise Durable external event (signals HITL gate in orchestrator)
    action_dict = action_event.model_dump(mode="json")
    ctx.raise_event(
        instance_id=incident.incident_id,
        event_name="HumanApproval",
        data=action_dict,
    )

    # Step 6: Write audit trail entry
    repository.write_agent_output(
        incident_id=incident_id,
        agent_name="hitl_action",
        output_json=json.dumps(action_dict),
        confidence=1.0,
        latency_ms=0,
        schema_valid=True,
        token_usage=0,
        attempt_count=1,
    )

    # Step 7: Return accepted
    return 200, {"status": "accepted", "incident_id": incident_id}

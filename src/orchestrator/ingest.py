# TRACE: FR-001, FR-002, FR-003, FR-004, FR-005, FS-001, TC-001, TC-002,
#        TC-003, TC-007, TC-008, TC-009, TASK-032

"""
Ingestion — plain-Python core logic (testable without Azure Functions runtime).

handle_ingest() is the authoritative entry point for incident ingestion.
It validates the payload, assigns an incident_id if absent, and writes the
IncidentRecord to the repository.

The Azure Functions HTTP trigger adapter (function_app.py) wraps this function
and is NOT tested directly — it is thin glue code only.

CDR-002 compliance:
  - TRACE comments on every file and public function
  - No Azure SDK imports (TC-200 / CDR-001)
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations

import uuid

from pydantic import ValidationError

from src.repository.protocol import IncidentRepository
from src.schemas.incident import IncidentRecord


# TRACE: FR-001, FR-003, TC-001, TC-002, TC-003, TC-007, TC-008, TC-009, TASK-032
def handle_ingest(
    payload: dict,
    repository: IncidentRepository,
) -> tuple[int, dict]:
    """Validate and persist an incident payload.

    Core ingest logic — testable without Azure Functions runtime.
    The Azure Functions HTTP trigger wrapper calls this; tests call it directly.

    Steps:
      1. Validate payload using Pydantic IncidentRecord model.
         - IncidentRecord.normalise_environment lowercases environment (TC-008).
         - ValidationError → 400 response; nothing written to repo (TC-002).
         - Invalid IncidentSource → 400 response (TC-003).
      2. Assign incident_id if not provided.
      3. Write validated IncidentRecord to repository.
      4. Return 200 with incident_id.

    Args:
        payload:    Raw request payload dict (from HTTP body or direct call).
        repository: Injected IncidentRepository implementation (CDR-001).

    Returns:
        Tuple of (status_code: int, response_body: dict).
        - 200: {"incident_id": str, "status": "accepted"}
        - 400: {"error": "validation_failure", "validation_errors": [...]}

    TRACE: FR-001, FR-003, TC-001, TC-002, TC-003, TC-007, TC-008, TC-009, TASK-032.
    """
    # Step 1: Validate payload via Pydantic
    try:
        record = IncidentRecord(**payload)
    except ValidationError as exc:
        # Strip the 'input' key from each Pydantic error dict to avoid leaking
        # raw caller-supplied field values in the 400 response (security boundary).
        sanitized = [{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]
        return 400, {"error": "validation_failure", "validation_errors": sanitized}

    # Step 2: Assign incident_id if absent (TC-006)
    if not record.incident_id:
        record = record.model_copy(update={"incident_id": str(uuid.uuid4())})

    # Step 3: Persist validated record (TC-009)
    # Note: orchestration_instance_id is written back after orchestrator starts.
    # For Phase 1 (local/test mode), only incident_id is returned.
    repository.write_incident(record)

    # Step 4: Return success response with incident_id (TC-001, TC-006)
    return 200, {"incident_id": record.incident_id, "status": "accepted"}

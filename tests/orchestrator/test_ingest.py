# TRACE: FR-001, FR-002, FR-003, FR-004, FR-005, FS-001, TC-001, TC-002, TC-003,
#        TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TASK-031

"""
Ingestion function test stubs — Gate 3 RED phase.

These tests exercise src.orchestrator.ingest.handle_ingest(), which does not
exist yet (created in TASK-032). All tests fail with ImportError until TASK-032
is implemented.

handle_ingest() is the plain-Python core function (testable without Azure
Functions runtime). The Azure Functions HTTP trigger wrapper calls it; tests
call it directly.

Signature:
    def handle_ingest(payload: dict, repository: IncidentRepository) -> tuple[int, dict]:

Test coverage:
  TC-001: valid payload → 200 response, incident written to repo
  TC-002: missing required field → 400, incident NOT written to repo
  TC-003: unsupported source → 400 response
  TC-004: source field preserved as-is (enum validated)
  TC-005: signals array optional (defaults to empty list)
  TC-006: incident_id returned in response body
  TC-007: all five source enum values accepted
  TC-008: environment normalised to lowercase on ingest
  TC-009: successful ingest writes incident to repository
"""

from __future__ import annotations

import pytest

from tests.fixtures.in_memory_repository import InMemoryRepository


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _valid_payload(incident_id: str = "INC-TEST-001") -> dict:
    """Build a minimal valid ingest payload. TRACE: TC-001, TASK-031."""
    return {
        "incident_id": incident_id,
        "timestamp": "2026-06-25T10:00:00Z",
        "source": "pagerduty",
        "service": "payments-api",
        "environment": "production",
        "description": "Payment service 500 error rate at 45%",
    }


# ---------------------------------------------------------------------------
# TC-001: valid payload → 200, incident written to repo
# ---------------------------------------------------------------------------

# TRACE: TC-001, FR-001, TASK-031
def test_tc_001_valid_payload_returns_200():
    """Valid payload → 200 status code and incident written to repo."""
    from src.orchestrator.ingest import handle_ingest  # ImportError = RED

    repo = InMemoryRepository()
    status_code, body = handle_ingest(_valid_payload("INC-TC-001"), repo)

    assert status_code == 200
    assert "incident_id" in body


# ---------------------------------------------------------------------------
# TC-002: missing required field → 400, NOT written to repo
# ---------------------------------------------------------------------------

# TRACE: TC-002, FR-001, TASK-031
def test_tc_002_missing_required_field_returns_400():
    """Missing required field → 400 response; incident NOT written to repo."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-002")
    del payload["description"]  # Remove required field

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 400
    # Repo must be empty — incident must NOT be written on validation failure
    assert len(repo._incidents) == 0


# ---------------------------------------------------------------------------
# TC-003: unsupported source → 400 response
# ---------------------------------------------------------------------------

# TRACE: TC-003, FR-003, TASK-031
def test_tc_003_unsupported_source_returns_400():
    """Unsupported source value → 400 response."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-003")
    payload["source"] = "slack"  # Not in IncidentSource enum

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 400


# ---------------------------------------------------------------------------
# TC-004: source field accepted as enum value
# ---------------------------------------------------------------------------

# TRACE: TC-004, FR-003, TASK-031
def test_tc_004_source_field_enum_validated():
    """Source field is validated against IncidentSource enum on ingest."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-004")
    payload["source"] = "monitoring"

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 200
    written = repo.get_incident(body["incident_id"])
    assert written.source.value == "monitoring"


# ---------------------------------------------------------------------------
# TC-005: signals optional (defaults to empty list)
# ---------------------------------------------------------------------------

# TRACE: TC-005, FR-004, TASK-031
def test_tc_005_signals_optional_defaults_to_empty_list():
    """signals field is optional; omitting it defaults to empty list."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-005")
    # signals NOT in payload (optional)

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 200
    written = repo.get_incident(body["incident_id"])
    assert written.signals == []


# ---------------------------------------------------------------------------
# TC-006: incident_id assigned and returned in response
# ---------------------------------------------------------------------------

# TRACE: TC-006, FR-001, TASK-031
def test_tc_006_incident_id_returned_in_response():
    """handle_ingest returns the incident_id in the response body."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    status_code, body = handle_ingest(_valid_payload("INC-TC-006"), repo)

    assert status_code == 200
    assert "incident_id" in body
    assert body["incident_id"] == "INC-TC-006"


# ---------------------------------------------------------------------------
# TC-007: all five source enum values accepted
# ---------------------------------------------------------------------------

# TRACE: TC-007, FR-003, TASK-031
@pytest.mark.parametrize("source", ["alerts", "monitoring", "manual", "pagerduty", "datadog"])
def test_tc_007_all_source_enum_values_accepted(source: str):
    """All five IncidentSource enum values are accepted without error."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload(f"INC-TC-007-{source}")
    payload["source"] = source

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 200


# ---------------------------------------------------------------------------
# TC-008: environment normalised to lowercase on ingest
# ---------------------------------------------------------------------------

# TRACE: TC-008, TC-004, FR-003, TASK-031
# NOTE: IncidentRecord.normalise_environment validator lowercases the environment
# field before Pydantic stores it. This test verifies the normalisation fires.
def test_tc_008_environment_normalised_to_lowercase():
    """Environment field is normalised to lowercase on ingest (TC-004)."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-008")
    payload["environment"] = "PRODUCTION"  # Mixed case — must be normalised

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 200
    written = repo.get_incident(body["incident_id"])
    # environment must be the lowercase enum value
    assert written.environment.value == "production"


# ---------------------------------------------------------------------------
# TC-009: successful ingest writes incident to repository
# ---------------------------------------------------------------------------

# TRACE: TC-009, FR-001, TASK-031
def test_tc_009_successful_ingest_writes_to_repository():
    """Successful ingest call writes the IncidentRecord to the repository."""
    from src.orchestrator.ingest import handle_ingest  # RED

    repo = InMemoryRepository()
    payload = _valid_payload("INC-TC-009")

    status_code, body = handle_ingest(payload, repo)

    assert status_code == 200
    # Incident must be retrievable from repo
    written = repo.get_incident("INC-TC-009")
    assert written.incident_id == "INC-TC-009"
    assert written.service == "payments-api"

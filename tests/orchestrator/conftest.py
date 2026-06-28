# TRACE: FR-067, TC-110, TASK-030, TASK-031
# conftest.py for orchestrator tests.
# Sets the HITL timeout environment variables required by validate_hitl_env_vars()
# so all tests in this directory can call runtime_handle_incident() without
# EnvironmentError. Values are test-only sentinel strings — not real timeouts.

import os
import pytest


@pytest.fixture(autouse=True)
def hitl_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Auto-set HITL timeout env vars for all orchestrator tests.

    validate_hitl_env_vars() is called inside runtime_handle_incident().
    Tests that do not exercise HITL timeout logic still need these present.
    TRACE: FR-067, TC-110, TASK-030.
    """
    monkeypatch.setenv("HITL_TIMEOUT_SEV0_MINUTES", "15")
    monkeypatch.setenv("HITL_TIMEOUT_SEV1_MINUTES", "30")
    monkeypatch.setenv("HITL_TIMEOUT_SECURITY_MINUTES", "60")

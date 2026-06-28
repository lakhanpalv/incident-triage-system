# TRACE: TC-204, CDR-002, TASK-015
# Test stubs for LLM client — MockLLMClient call count, response registry,
# AzureOpenAIClient stub behaviour, and static analysis (no direct instantiation in agents).
# CDR-002 item (2): LLM client is always injected; never instantiated inside agent functions.

from __future__ import annotations

import pathlib
import subprocess

import pytest

from src.llm.client import AzureOpenAIClient, MockLLMClient


# TRACE: TC-204, CDR-002 item (2)
def test_mock_llm_client_call_count_zero_at_construction() -> None:
    """Verify MockLLMClient.call_count is 0 immediately after construction.

    CDR-002 item (2): client is a test double injected by the caller — no side
    effects should occur at construction time.
    """
    client = MockLLMClient()
    assert client.call_count == 0


# TRACE: TC-204, CDR-002 item (2)
def test_mock_llm_client_returns_registered_response() -> None:
    """Verify MockLLMClient.complete() returns the response registered for an
    (agent_name, scenario) pair and increments call_count by 1.

    The colon-delimited ``user_prompt`` format ``"agent_name:scenario"`` is the
    canonical lookup key (see src/llm/client.py MockLLMClient.complete() docstring).
    """
    client = MockLLMClient()
    client.register("classification", "sev0", '{"severity": "Sev0"}')

    result = client.complete(system_prompt="sys", user_prompt="classification:sev0")

    assert result == '{"severity": "Sev0"}'
    assert client.call_count == 1


# TRACE: TC-204, CDR-002 item (2)
def test_mock_llm_client_last_prompt_recorded() -> None:
    """Verify MockLLMClient.last_prompt is set to the user_prompt of the most
    recent complete() call.

    This allows tests to assert which prompt string was dispatched without
    inspecting internal state beyond the public API.
    """
    client = MockLLMClient()
    client.set_default_response("ok")

    client.complete(system_prompt="sys", user_prompt="some_prompt")

    assert client.last_prompt == "some_prompt"


# TRACE: TC-204, CDR-002 item (2)
def test_no_azure_openai_client_instantiation_in_agents() -> None:
    """Static analysis: assert that no file under src/agents/ instantiates
    AzureOpenAIClient directly (CDR-002 item 2).

    Agent modules must receive an LLM client via injection; they must never
    create a concrete client instance themselves.  The grep searches for the
    call-site pattern ``AzureOpenAIClient(`` (open-paren indicates instantiation,
    not just a type reference).

    If src/agents/ contains no .py files yet, grep exits with code 1 (no match),
    which satisfies the assertion.
    """
    agents_dir = pathlib.Path(__file__).parents[2] / "src" / "agents"
    result = subprocess.run(
        ["grep", "-r", "AzureOpenAIClient(", str(agents_dir), "--include=*.py"],
        capture_output=True,
        text=True,
    )
    # grep exits 0 if matches found, 1 if no matches — we want no matches.
    matches = [line for line in result.stdout.splitlines() if line.strip()]
    assert len(matches) == 0, (
        f"AzureOpenAIClient instantiation found in src/agents/: {matches}"
    )


# TRACE: TC-204, CDR-002 item (2), NFR-007, TASK-014
def test_azure_openai_client_raises_environment_error_without_env_vars() -> None:
    """Verify AzureOpenAIClient.__init__() raises EnvironmentError when the
    required environment variables are absent (TASK-014, NFR-007).

    The constructor validates AZURE_OPENAI_ENDPOINT and
    AZURE_OPENAI_DEPLOYMENT_NAME at startup time.  Missing vars must raise
    EnvironmentError immediately so failures surface at Function App startup
    rather than at first call.
    """
    import os  # noqa: PLC0415

    # Ensure both env vars are absent for this test.
    env_backup = {
        k: os.environ.pop(k, None)
        for k in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_DEPLOYMENT_NAME")
    }
    try:
        with pytest.raises(EnvironmentError):
            AzureOpenAIClient()
    finally:
        # Restore any previously set env vars so test isolation is preserved.
        for k, v in env_backup.items():
            if v is not None:
                os.environ[k] = v

# TRACE: CDR-002 item (2), ADR-005, NFR-007, NFR-014, TASK-013, TASK-014, TC-204

"""
LLM Client Protocol and implementations.

Defines the LLMClientProtocol interface that all LLM clients must satisfy,
a MockLLMClient test double for use in tests, and AzureOpenAIClient — the
production singleton that authenticates via Azure Managed Identity.

All agents receive an LLM client via injection — never instantiate a client
inside an agent function (CDR-002 item 2).
"""

from __future__ import annotations

import os
from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMClientProtocol(Protocol):
    """Interface all LLM clients must satisfy.

    Agents depend on this protocol, not on concrete implementations.
    This enables MockLLMClient in tests and AzureOpenAIClient in production
    without changing agent code (ADR-005, CDR-002 item 2).
    """

    # TRACE: TC-204, CDR-002 item (2)
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Send a system + user prompt pair and return the model response.

        Args:
            system_prompt: Role/instruction context for the model.
            user_prompt:   The user-turn content (typically serialised incident data).

        Returns:
            Raw string response from the LLM.
        """
        ...


class MockLLMClient:
    """Test double for LLMClientProtocol.

    Stores canned responses keyed on (agent_name, scenario) tuples.
    Supports call-count tracking and last-prompt inspection so tests can
    make fine-grained assertions without hitting a real LLM.

    Usage::

        client = MockLLMClient()
        client.register("classification", "sev0_critical", '{"severity": "Sev0"}')
        result = client.complete(system_prompt="...", user_prompt="classification:sev0_critical")
    """

    def __init__(self) -> None:
        # Registry: (agent_name, scenario) -> response string
        self._responses: dict[tuple[str, str], str] = {}
        self._default_response: str | None = None
        self.call_count: int = 0
        self.last_prompt: str | None = None

    # TRACE: TC-204, CDR-002 item (2)
    def set_response(self, scenario: str, response: str) -> None:
        """Register a canned response for a plain scenario key.

        Args:
            scenario: Scenario name used as lookup key.
            response: JSON string (or any string) the client will return.
        """
        self._responses[("_default", scenario)] = response

    # TRACE: TC-204, CDR-002 item (2)
    def register(self, agent_name: str, scenario: str, response: object) -> None:
        """Register a canned response for an (agent_name, scenario) pair.

        Args:
            agent_name: Name of the agent this response targets
                        (e.g. "classification", "diagnosis").
            scenario:   Short slug identifying the test scenario
                        (e.g. "sev0_critical", "cascading_failure").
            response:   The value returned by complete() for this key.
                        May be a string or a Pydantic model — stored as-is.
        """
        self._responses[(agent_name, scenario)] = response  # type: ignore[assignment]

    # TRACE: TC-204, CDR-002 item (2)
    def set_default_response(self, response: str) -> None:
        """Set a fallback response returned when no scenario key matches.

        Args:
            response: Default string response.
        """
        self._default_response = response

    # TRACE: TC-204, CDR-002 item (2)
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Return the registered response for the given prompts.

        Lookup order:
        1. Exact (agent_name, scenario) key — caller encodes the key in
           user_prompt as ``"agent_name:scenario"`` (colon-separated).
        2. Plain scenario key stored via set_response().
        3. Default response set via set_default_response().
        4. Raise KeyError with a descriptive message.

        Args:
            system_prompt: Passed through for interface compatibility.
            user_prompt:   Used to resolve the scenario key.

        Returns:
            Registered response string.

        Raises:
            KeyError: If no matching response or default is configured.
        """
        self.call_count += 1
        self.last_prompt = user_prompt

        # Attempt colon-separated "agent_name:scenario" lookup
        if ":" in user_prompt:
            parts = user_prompt.split(":", 1)
            key = (parts[0].strip(), parts[1].strip())
            if key in self._responses:
                return self._responses[key]  # type: ignore[return-value]

        # Attempt plain scenario key (set_response path)
        plain_key = ("_default", user_prompt.strip())
        if plain_key in self._responses:
            return self._responses[plain_key]  # type: ignore[return-value]

        # Fall back to default response
        if self._default_response is not None:
            return self._default_response

        registered = list(self._responses.keys())
        raise KeyError(
            f"MockLLMClient: no response registered for user_prompt={user_prompt!r}. "
            f"Registered keys: {registered}. "
            "Use register(agent_name, scenario, response) or set_default_response()."
        )


class AzureOpenAIClient:
    """Production LLM client targeting Azure OpenAI via Managed Identity.

    Authenticates using DefaultAzureCredential — no hardcoded API keys
    (NFR-007). Configuration is read from environment variables at
    construction time; missing variables raise EnvironmentError immediately
    so failures surface at Function App startup rather than at first call.

    Azure SDK packages (openai, azure-identity) are imported lazily inside
    __init__() rather than at module level. This prevents ModuleNotFoundError
    in test environments where those packages may not be installed, while
    MockLLMClient and LLMClientProtocol remain fully importable without the
    Azure SDK (CDR-002 item 2).

    TRACE: CDR-002 item (2), NFR-007, ADR-005, TASK-014, TC-204.
    """

    # TRACE: TC-204, CDR-002 item (2), NFR-007
    def __init__(self) -> None:
        """Initialise the Azure OpenAI client from environment variables.

        Auth priority:
          1. API key — when AZURE_OPENAI_API_KEY is set (Azure AI Foundry /
             local dev). Supports both traditional and Foundry project endpoints.
          2. Managed Identity — DefaultAzureCredential (production Azure Functions).

        Deployment name resolves from AZURE_OPENAI_DEPLOYMENT_NAME, with fallback
        to AZURE_OPENAI_DEPLOYMENT_4o (Azure AI Foundry .env convention).

        Raises EnvironmentError at construction time so failures surface at
        startup rather than on the first agent call.

        TRACE: TASK-014, NFR-007, TC-204.
        """
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
        api_key = os.environ.get("AZURE_OPENAI_API_KEY")
        # Support both naming conventions: production env var and Foundry .env
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME") or os.environ.get(
            "AZURE_OPENAI_DEPLOYMENT_4o"
        )

        if not endpoint:
            raise EnvironmentError("AZURE_OPENAI_ENDPOINT environment variable is required")
        if not deployment:
            raise EnvironmentError(
                "AZURE_OPENAI_DEPLOYMENT_NAME (or AZURE_OPENAI_DEPLOYMENT_4o) "
                "environment variable is required"
            )

        # Lazy imports — prevents ModuleNotFoundError in test environments.
        from openai import AzureOpenAI  # noqa: PLC0415

        if api_key:
            # API key path — detect endpoint type.
            # Foundry project endpoints contain /v1 and do not accept api-version.
            # Traditional Azure OpenAI endpoints use AzureOpenAI with api-version.
            from openai import OpenAI  # noqa: PLC0415
            if "/v1" in endpoint:
                # Azure AI Foundry project endpoint:
                #   https://<hub>.services.ai.azure.com/api/projects/<project>/openai/v1/
                self._client = OpenAI(api_key=api_key, base_url=endpoint)
            else:
                self._client = AzureOpenAI(
                    api_key=api_key,
                    azure_endpoint=endpoint,
                    api_version="2024-12-01-preview",
                )
        else:
            # Managed Identity path — production Azure Functions deployment.
            from azure.identity import DefaultAzureCredential, get_bearer_token_provider  # noqa: PLC0415

            token_provider = get_bearer_token_provider(
                DefaultAzureCredential(),
                "https://cognitiveservices.azure.com/.default",
            )
            self._client = AzureOpenAI(
                azure_endpoint=endpoint,
                azure_ad_token_provider=token_provider,
                api_version="2024-12-01-preview",
            )

        self._deployment = deployment

    # TRACE: TC-204, CDR-002 item (2), NFR-007
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Call Azure OpenAI GPT-4 with system/user message separation.

        Streaming is disabled (stream=False) so the full response is returned
        in a single call, making retry logic straightforward.

        System/user separation is preserved per STRIDE analysis to defend
        against prompt injection via incident content (ADR-005).

        Args:
            system_prompt: Role/instruction context for the model.
            user_prompt:   The user-turn content (serialised incident data).

        Returns:
            Raw string response from the LLM (never None; empty string on
            empty model content).

        TRACE: TC-204, NFR-007, ADR-005.
        """
        response = self._client.chat.completions.create(
            model=self._deployment,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
            stream=False,
        )
        return response.choices[0].message.content or ""


# ---------------------------------------------------------------------------
# Module-level singleton — lazy construction (created on first call, not at
# import time, so env-var validation does not fire during test collection).
# TRACE: TASK-014, ADR-005.
# ---------------------------------------------------------------------------

_azure_client_instance: AzureOpenAIClient | None = None


# TRACE: TASK-014, ADR-005, NFR-007
def get_azure_client() -> AzureOpenAIClient:
    """Return the module-level AzureOpenAIClient singleton.

    The instance is created on the first call and reused thereafter.
    Call this once at Function App startup so EnvironmentError surfaces
    before any request is processed.

    Returns:
        The shared AzureOpenAIClient instance.

    TRACE: TASK-014, ADR-005.
    """
    global _azure_client_instance
    if _azure_client_instance is None:
        _azure_client_instance = AzureOpenAIClient()
    return _azure_client_instance

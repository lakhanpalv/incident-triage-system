# TRACE: FR-006, FR-009, FR-010, ADR-004, CDR-002, TASK-021, TC-010, TC-011,
# TC-012, TC-015, TC-020, TC-021, TC-022, TC-050, TC-051, TC-052, TC-053

"""
Classification Agent.

Classifies an IncidentRecord by severity, urgency, category, and confidence.
Prompt templates are loaded from classification_prompt.yaml (ADR-004 — prompts
versioned in YAML).  The LLM client is injected (CDR-002 item 2 — never
instantiated inside the agent).

Retry policy (TC-021, TC-022):
  - On first ValidationError, append error details to user_prompt and retry once.
  - On second failure, return safe fallback result (TC-020).

Summarisation (TC-050–TC-053):
  - Descriptions longer than 2000 characters are summarised before the LLM call.
  - The summary includes **Error Code:**, **Service:**, **Primary Signal:** sections.
  - Short descriptions bypass summarisation entirely.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from src.llm.client import LLMClientProtocol
from src.schemas.classification import (
    ClassificationResult,
    IncidentCategory,
    SeverityLevel,
    UrgencyLevel,
)
from src.schemas.incident import IncidentRecord

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PROMPT_PATH = Path(__file__).parent / "prompts" / "classification_prompt.yaml"
_DESCRIPTION_LENGTH_THRESHOLD = 2000


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

# TRACE: TC-050, TC-051, TASK-021
def _load_prompt_templates() -> tuple[str, str]:
    """Load system_prompt and user_prompt_template from YAML. TRACE: ADR-004."""
    with _PROMPT_PATH.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["system_prompt"], data["user_prompt_template"]


# TRACE: TC-050, TC-051, TC-052, TASK-021
def _summarise_description(incident: IncidentRecord) -> str:
    """Return a condensed summary of a long incident description.

    Produces a fixed-structure summary containing **Error Code:**,
    **Service:**, and **Primary Signal:** sections (TC-051).
    The incident_id is embedded so it can be recovered downstream (TC-052).
    TRACE: TC-050, TC-051, TC-052, TASK-021.
    """
    desc = incident.description
    # Extract a plausible error code: first HTTP status, exception name, or ERROR keyword
    error_code_match = re.search(
        r"(HTTP[_\s]?\d{3}|[A-Z][A-Z_]{2,}(?:Error|Exception|FAILURE|TIMEOUT|OUTAGE)|\b\d{3,4}\b)",
        desc,
        re.IGNORECASE,
    )
    error_code = error_code_match.group(0) if error_code_match else "UNKNOWN"

    # Primary signal: first sentence
    first_sentence = desc.split(".")[0].strip()
    primary_signal = first_sentence[:200] if first_sentence else desc[:200]

    summary_lines = [
        f"**Error Code:** {error_code}",
        f"**Service:** {incident.service}",
        f"**Primary Signal:** {primary_signal}",
    ]
    return "\n".join(summary_lines)


# TRACE: TC-050, TC-053, TASK-021
def _build_user_prompt(
    incident: IncidentRecord,
    template: str,
    extra_context: str = "",
) -> tuple[str, str | None]:
    """Render the user prompt from the incident, summarising if description is long.

    Returns (rendered_prompt, incident_summary | None).
    TRACE: TC-050, TC-051, TC-053, TASK-021.
    """
    incident_summary: str | None = None
    description = incident.description

    if len(description) > _DESCRIPTION_LENGTH_THRESHOLD:
        incident_summary = _summarise_description(incident)
        description = incident_summary

    signals_text = json.dumps(
        [s.model_dump() for s in incident.signals], indent=2
    ) if incident.signals else "[]"

    rendered = template.format(
        incident_id=incident.incident_id,
        timestamp=incident.timestamp,
        service=incident.service,
        environment=incident.environment.value,
        source=incident.source.value,
        description=description,
        signals=signals_text,
    )

    if extra_context:
        rendered = f"{rendered}\n\nPrevious attempt failed. Errors:\n{extra_context}"

    return rendered, incident_summary


# TRACE: TC-020, TASK-021
def _fallback_result(incident_id: str) -> ClassificationResult:
    """Return the safe fallback ClassificationResult on double LLM failure.

    TRACE: TC-020, FR-010, TASK-021.
    """
    return ClassificationResult(
        incident_id=incident_id,
        severity=SeverityLevel.Sev1,
        urgency=UrgencyLevel.High,
        category=IncidentCategory.unknown,
        confidence=0.0,
        reasoning=["Fallback: LLM validation failed twice"],
        low_confidence=True,
    )


# TRACE: TC-010, TC-015, TASK-021
def _parse_and_validate(raw: str, incident_id: str) -> ClassificationResult:
    """Strip markdown fences, parse JSON, validate with Pydantic.

    Enforces low_confidence=True when confidence < 0.7.
    TRACE: TC-010, TC-015, TASK-021.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)

    data: dict[str, Any] = json.loads(cleaned)

    # Override incident_id to match the actual incident (defend against LLM hallucination)
    data["incident_id"] = incident_id

    # Enforce low_confidence rule
    confidence = float(data.get("confidence", 0.0))
    if confidence < 0.7:
        data["low_confidence"] = True

    return ClassificationResult(**data)


# ---------------------------------------------------------------------------
# Public agent interface
# ---------------------------------------------------------------------------

class ClassificationAgent:
    """Stateless classification agent.

    All state is passed in; nothing is persisted here.
    CDR-002: LLM client injected, never instantiated inside.
    TRACE: FR-006, FR-009, CDR-002, TASK-021.
    """

    # TRACE: FR-006, FR-009, FR-010, TC-010, TC-020, TC-021, TC-022, TASK-021
    @staticmethod
    def run(
        input: IncidentRecord,
        llm_client: LLMClientProtocol,
    ) -> ClassificationResult:
        """Classify an incident using the injected LLM client.

        Steps:
          1. Load prompt templates from YAML.
          2. Summarise description if >2000 chars (TC-050).
          3. Call LLM; parse and validate response.
          4. On ValidationError: append error, retry once (TC-021, TC-022).
          5. On second failure: return fallback result (TC-020).

        Args:
            input:      The incident to classify.
            llm_client: Injected LLM client (CDR-002 item 2).

        Returns:
            ClassificationResult — validated Pydantic model.

        TRACE: FR-006, FR-009, FR-010, TC-010, TC-020, TC-021, TC-022, TASK-021.
        """
        system_prompt, user_template = _load_prompt_templates()
        incident_id = input.incident_id

        # First attempt
        user_prompt, incident_summary = _build_user_prompt(input, user_template)
        try:
            raw = llm_client.complete(system_prompt, user_prompt)
            result = _parse_and_validate(raw, incident_id)
            if incident_summary is not None:
                result = result.model_copy(update={"incident_summary": incident_summary})
            return result
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError) as first_err:
            error_detail = str(first_err)

        # Second attempt — append first error to prompt (TC-022)
        retry_prompt, _ = _build_user_prompt(
            input, user_template, extra_context=error_detail
        )
        try:
            raw2 = llm_client.complete(system_prompt, retry_prompt)
            result2 = _parse_and_validate(raw2, incident_id)
            if incident_summary is not None:
                result2 = result2.model_copy(update={"incident_summary": incident_summary})
            return result2
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError):
            pass

        # Both attempts failed — return fallback (TC-020)
        return _fallback_result(incident_id)

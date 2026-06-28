# TRACE: FR-013, FR-014, FR-015, ADR-004, CDR-002, TASK-023, TC-060, TC-061,
# TC-062, TC-063, TC-064, TC-065, TC-066

"""
Diagnosis Agent.

Produces ranked hypotheses, a most-likely root cause, and an affected layer
for a classified incident.  Prompts are loaded from diagnosis_prompt.yaml
(ADR-004).  LLM client is injected (CDR-002 item 2).

Retry policy (TC-066):
  - On first ValidationError / JSONDecodeError, retry once with error appended.
  - On second failure, return safe fallback (diagnosis_unavailable=True).

Cascading failures (TC-065):
  - Prompt instructs the LLM to identify the ROOT trigger, not downstream effects.
  - Post-processing sorts hypotheses descending by confidence.

Sparse signals (TC-063):
  - When LLM returns confidence < 0.7, low_confidence is enforced.
  - unknowns list should be non-empty when signals are insufficient.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from src.llm.client import LLMClientProtocol
from src.schemas.classification import ClassificationResult
from src.schemas.diagnosis import AffectedLayer, DiagnosisResult, Hypothesis
from src.schemas.incident import IncidentRecord

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PROMPT_PATH = Path(__file__).parent / "prompts" / "diagnosis_prompt.yaml"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

# TRACE: ADR-004, TASK-023
def _load_prompt_templates() -> tuple[str, str]:
    """Load system_prompt and user_prompt_template from YAML. TRACE: ADR-004."""
    with _PROMPT_PATH.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["system_prompt"], data["user_prompt_template"]


# TRACE: TC-060, TC-065, TASK-023
def _build_user_prompt(
    incident: IncidentRecord,
    classification: ClassificationResult,
    template: str,
    extra_context: str = "",
) -> str:
    """Render the user prompt injecting classification context. TRACE: TASK-023."""
    signals_text = json.dumps(
        [s.model_dump() for s in incident.signals], indent=2
    ) if incident.signals else "[]"

    rendered = template.format(
        incident_id=incident.incident_id,
        timestamp=incident.timestamp,
        service=incident.service,
        environment=incident.environment.value,
        description=incident.description,
        signals=signals_text,
        severity=classification.severity.value,
        urgency=classification.urgency.value,
        category=classification.category.value,
        classification_confidence=classification.confidence,
        classification_reasoning=json.dumps(classification.reasoning),
    )

    if extra_context:
        rendered = f"{rendered}\n\nPrevious attempt failed. Errors:\n{extra_context}"

    return rendered


# TRACE: TC-066, TASK-023
def _fallback_result(incident_id: str) -> DiagnosisResult:
    """Return the safe fallback DiagnosisResult on double LLM failure.

    TRACE: TC-066, FR-014, TASK-023.
    """
    return DiagnosisResult(
        incident_id=incident_id,
        hypotheses=[
            Hypothesis(
                cause="Unavailable",
                confidence=0.0,
                evidence=["LLM validation failed"],
            )
        ],
        most_likely_cause="Unavailable",
        affected_layer=AffectedLayer.unknown,
        unknowns=[],
        confidence=0.0,
        low_confidence=True,
        diagnosis_unavailable=True,
    )


# TRACE: TC-060, TC-063, TASK-023
def _parse_and_validate(raw: str, incident_id: str) -> DiagnosisResult:
    """Strip markdown fences, parse JSON, validate with Pydantic.

    Enforces incident_id consistency and low_confidence when confidence < 0.7.
    Hypothesis sort is handled by DiagnosisResult's model_validator.
    TRACE: TC-060, TC-063, TASK-023.
    """
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)

    data: dict[str, Any] = json.loads(cleaned)
    data["incident_id"] = incident_id

    confidence = float(data.get("confidence", 0.0))
    if confidence < 0.7:
        data["low_confidence"] = True

    return DiagnosisResult(**data)


# ---------------------------------------------------------------------------
# Public agent interface
# ---------------------------------------------------------------------------

class DiagnosisAgent:
    """Stateless diagnosis agent.

    CDR-002: LLM client injected, never instantiated inside.
    TRACE: FR-013, FR-014, FR-015, CDR-002, TASK-023.
    """

    # TRACE: FR-013, FR-014, TC-060, TC-066, TASK-023
    @staticmethod
    def run(
        input: IncidentRecord,
        classification: ClassificationResult,
        llm_client: LLMClientProtocol,
    ) -> DiagnosisResult:
        """Diagnose an incident given its classification.

        Steps:
          1. Load prompt templates from YAML.
          2. Inject classification into user prompt.
          3. Call LLM; parse and validate response.
          4. On ValidationError: append error, retry once.
          5. On second failure: return fallback (diagnosis_unavailable=True).

        Args:
            input:          The incident to diagnose.
            classification: The output of the classification agent.
            llm_client:     Injected LLM client (CDR-002 item 2).

        Returns:
            DiagnosisResult — validated Pydantic model.

        TRACE: FR-013, FR-014, TC-060, TC-066, TASK-023.
        """
        system_prompt, user_template = _load_prompt_templates()
        incident_id = input.incident_id

        # First attempt
        user_prompt = _build_user_prompt(input, classification, user_template)
        try:
            raw = llm_client.complete(system_prompt, user_prompt)
            return _parse_and_validate(raw, incident_id)
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError) as first_err:
            error_detail = str(first_err)

        # Second attempt — append first error to prompt
        retry_prompt = _build_user_prompt(
            input, classification, user_template, extra_context=error_detail
        )
        try:
            raw2 = llm_client.complete(system_prompt, retry_prompt)
            return _parse_and_validate(raw2, incident_id)
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError):
            pass

        return _fallback_result(incident_id)

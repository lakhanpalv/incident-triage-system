# TRACE: FR-019, FR-020, FR-022, ADR-004, CDR-002, TASK-025, TC-070, TC-071,
# TC-072, TC-073, TC-074, TC-075

"""
Recommendation Agent.

Generates prioritised remediation actions, a relevant runbook reference, and
an optional rollback command for a classified+diagnosed incident.
Prompts are loaded from recommendation_prompt.yaml (ADR-004).
LLM client is injected (CDR-002 item 2).

Runbook lookup (TC-073):
  Priority: runbooks[category][affected_layer] → runbooks[category][default]
  → top-level default (RB-DEFAULT-ONCALL-001).

Null diagnosis handling (TC-075):
  When diagnosis=None, set recommendations_unvalidated=True and use the
  default runbook without attempting a category/layer lookup.

Retry policy:
  On first ValidationError / JSONDecodeError, retry once.
  On double failure, return a minimal safe recommendation result.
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
from src.schemas.diagnosis import DiagnosisResult
from src.schemas.incident import IncidentRecord
from src.schemas.recommendation import (
    ActionPriority,
    RecommendationResult,
    RemediationAction,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PROMPT_PATH = Path(__file__).parent / "prompts" / "recommendation_prompt.yaml"
_DEFAULT_RUNBOOK = "RB-DEFAULT-ONCALL-001"

# Map IncidentCategory values to runbook registry category keys
_CATEGORY_TO_REGISTRY_KEY = {
    "infrastructure": "infra",
    "application": "app",
    "network": "network",
    "security": "security",
    "data": "data",
    "unknown": "unknown",
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

# TRACE: ADR-004, TASK-025
def _load_prompt_templates() -> tuple[str, str]:
    """Load system_prompt and user_prompt_template from YAML. TRACE: ADR-004."""
    with _PROMPT_PATH.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["system_prompt"], data["user_prompt_template"]


# TRACE: TC-073, FR-022, TASK-025
def _lookup_runbook(
    category: str,
    affected_layer: str,
    runbook_registry: dict,
) -> str:
    """Look up the most specific runbook for category + affected_layer.

    Lookup order:
      1. runbooks[category_key][affected_layer]
      2. runbooks[category_key][default]
      3. Top-level default (RB-DEFAULT-ONCALL-001).

    TRACE: TC-073, FR-022, TASK-025.
    """
    registry_key = _CATEGORY_TO_REGISTRY_KEY.get(category, "unknown")
    runbooks = runbook_registry.get("runbooks", {})
    category_runbooks = runbooks.get(registry_key, {})

    if affected_layer in category_runbooks:
        return category_runbooks[affected_layer]
    if "default" in category_runbooks:
        return category_runbooks["default"]
    return runbook_registry.get("default", _DEFAULT_RUNBOOK)


# TRACE: TC-075, TASK-025
def _fallback_result_null_diagnosis(
    incident_id: str,
    runbook_ref: str,
) -> RecommendationResult:
    """Return an unvalidated recommendation when diagnosis is None.

    TRACE: TC-075, FR-019, TASK-025.
    """
    return RecommendationResult(
        incident_id=incident_id,
        recommended_actions=[
            RemediationAction(
                description="Engage on-call team — diagnosis unavailable",
                priority=ActionPriority.high,
                action_id="ACT-FALLBACK",
                estimated_duration="15m",
                automated=False,
            )
        ],
        runbook_ref=runbook_ref,
        confidence=0.50,
        rollback_option=None,
        recommendations_unvalidated=True,
        reasoning=["Diagnosis unavailable; unvalidated recommendations"],
    )


# TRACE: TASK-025
def _build_user_prompt(
    incident: IncidentRecord,
    classification: ClassificationResult,
    diagnosis: DiagnosisResult | None,
    runbook_ref_hint: str,
    template: str,
    extra_context: str = "",
) -> str:
    """Render the user prompt. TRACE: TASK-025."""
    if diagnosis is not None:
        most_likely_cause = diagnosis.most_likely_cause
        affected_layer = diagnosis.affected_layer.value
        unknowns = json.dumps(diagnosis.unknowns)
        diagnosis_confidence = diagnosis.confidence
    else:
        most_likely_cause = "Unknown (diagnosis unavailable)"
        affected_layer = "unknown"
        unknowns = "[]"
        diagnosis_confidence = 0.0

    rendered = template.format(
        incident_id=incident.incident_id,
        service=incident.service,
        environment=incident.environment.value,
        description=incident.description,
        severity=classification.severity.value,
        urgency=classification.urgency.value,
        category=classification.category.value,
        most_likely_cause=most_likely_cause,
        affected_layer=affected_layer,
        unknowns=unknowns,
        diagnosis_confidence=diagnosis_confidence,
        runbook_ref_hint=runbook_ref_hint,
    )

    if extra_context:
        rendered = f"{rendered}\n\nPrevious attempt failed. Errors:\n{extra_context}"

    return rendered


# TRACE: TC-070, TC-074, TASK-025
def _parse_and_validate(raw: str, incident_id: str) -> RecommendationResult:
    """Strip fences, parse JSON, validate Pydantic, sort actions by priority.

    TRACE: TC-070, TC-074, TASK-025.
    """
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)

    data: dict[str, Any] = json.loads(cleaned)
    data["incident_id"] = incident_id

    result = RecommendationResult(**data)

    # Sort actions: high → medium → low
    priority_order = {
        ActionPriority.high: 0,
        ActionPriority.medium: 1,
        ActionPriority.low: 2,
    }
    sorted_actions = sorted(
        result.recommended_actions,
        key=lambda a: priority_order[a.priority],
    )
    return result.model_copy(update={"recommended_actions": sorted_actions})


# ---------------------------------------------------------------------------
# Public agent interface
# ---------------------------------------------------------------------------

class RecommendationAgent:
    """Stateless recommendation agent.

    CDR-002: LLM client injected, never instantiated inside.
    TRACE: FR-019, FR-020, FR-022, CDR-002, TASK-025.
    """

    # TRACE: FR-019, FR-020, FR-022, TC-070, TC-073, TC-075, TASK-025
    @staticmethod
    def run(
        input: IncidentRecord,
        classification: ClassificationResult,
        diagnosis: DiagnosisResult | None,
        runbook_registry: dict,
        llm_client: LLMClientProtocol,
    ) -> RecommendationResult:
        """Generate remediation recommendations for the incident.

        Handles null diagnosis gracefully (TC-075).  Looks up the most
        specific runbook (TC-073).  Sorts actions by priority (TC-070).

        Args:
            input:             The incident.
            classification:    Classification agent output.
            diagnosis:         Diagnosis agent output, or None.
            runbook_registry:  Loaded runbook registry dict.
            llm_client:        Injected LLM client (CDR-002 item 2).

        Returns:
            RecommendationResult — validated Pydantic model.

        TRACE: FR-019, FR-020, FR-022, TC-070, TC-073, TC-075, TASK-025.
        """
        incident_id = input.incident_id

        # Determine runbook hint from category + affected_layer
        category = classification.category.value
        affected_layer = diagnosis.affected_layer.value if diagnosis else "unknown"
        runbook_ref_hint = _lookup_runbook(category, affected_layer, runbook_registry)

        # When diagnosis is None, return unvalidated result immediately (TC-075)
        if diagnosis is None:
            return _fallback_result_null_diagnosis(incident_id, runbook_ref_hint)

        system_prompt, user_template = _load_prompt_templates()

        # First attempt
        user_prompt = _build_user_prompt(
            input, classification, diagnosis, runbook_ref_hint, user_template
        )
        try:
            raw = llm_client.complete(system_prompt, user_prompt)
            return _parse_and_validate(raw, incident_id)
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError) as first_err:
            error_detail = str(first_err)

        # Second attempt
        retry_prompt = _build_user_prompt(
            input, classification, diagnosis, runbook_ref_hint,
            user_template, extra_context=error_detail,
        )
        try:
            raw2 = llm_client.complete(system_prompt, retry_prompt)
            return _parse_and_validate(raw2, incident_id)
        except (ValidationError, json.JSONDecodeError, KeyError, ValueError):
            pass

        # Both attempts failed — return safe fallback
        return _fallback_result_null_diagnosis(incident_id, runbook_ref_hint)

# TRACE: FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, ADR-004, CDR-002,
# TASK-027, TC-120, TC-121, TC-122, TC-123, TC-124, TC-125,
# TC-145, TC-146, TC-147, TC-148, TC-190, TC-191, TC-192

"""
Routing Agent.

Determines the target team, escalation level, and escalation mode for a
classified incident.  All routing DECISIONS are deterministic (no LLM needed);
the LLM is only called to produce the human-readable routing_reasoning text.

Security override (TC-120–TC-124):
  If classification.category == "security", unconditionally set target_team to
  routing_config["security_override_team"] regardless of service mapping.

Escalation level (TC-190):
  P1 → SEV_ESCALATION, P2 → L2, P3 → L1, P4 → L1  (deterministic, no LLM).

Escalation mode table — 16 cells (Sev × Urgency) (TC-145–TC-148):
  Sev0 × any        → blocking
  Sev1 × Crit/High  → non_blocking
  Sev1 × Med/Low    → degraded
  Sev2 × Crit/High  → non_blocking
  Sev2 × Med/Low    → degraded
  Sev3 × any        → autonomous

Service lookup (TC-125, TC-191, TC-192):
  Known service → use service_mappings[service].
  Unknown service → use default_team, set routing_fallback=True, confidence=low.

Prompts loaded from routing_prompt.yaml (ADR-004).
LLM client injected (CDR-002 item 2).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from src.llm.client import LLMClientProtocol
from src.schemas.classification import ClassificationResult, SeverityLevel, UrgencyLevel
from src.schemas.diagnosis import DiagnosisResult
from src.schemas.incident import IncidentRecord
from src.schemas.routing import (
    EscalationLevel,
    EscalationMode,
    RoutingConfidence,
    RoutingResult,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PROMPT_PATH = Path(__file__).parent / "prompts" / "routing_prompt.yaml"

# Escalation level: priority → EscalationLevel (TC-190)
_PRIORITY_TO_ESCALATION_LEVEL: dict[str, EscalationLevel] = {
    "P1": EscalationLevel.SEV_ESCALATION,
    "P2": EscalationLevel.L2,
    "P3": EscalationLevel.L1,
    "P4": EscalationLevel.L1,
}

# Escalation mode table: (severity, urgency) → EscalationMode (TC-145–TC-148)
_ESCALATION_MODE_TABLE: dict[tuple[str, str], EscalationMode] = {
    ("Sev0", "Critical"):  EscalationMode.blocking,
    ("Sev0", "High"):      EscalationMode.blocking,
    ("Sev0", "Medium"):    EscalationMode.blocking,
    ("Sev0", "Low"):       EscalationMode.blocking,
    ("Sev1", "Critical"):  EscalationMode.non_blocking,
    ("Sev1", "High"):      EscalationMode.non_blocking,
    ("Sev1", "Medium"):    EscalationMode.degraded,
    ("Sev1", "Low"):       EscalationMode.degraded,
    ("Sev2", "Critical"):  EscalationMode.non_blocking,
    ("Sev2", "High"):      EscalationMode.non_blocking,
    ("Sev2", "Medium"):    EscalationMode.degraded,
    ("Sev2", "Low"):       EscalationMode.degraded,
    ("Sev3", "Critical"):  EscalationMode.autonomous,
    ("Sev3", "High"):      EscalationMode.autonomous,
    ("Sev3", "Medium"):    EscalationMode.autonomous,
    ("Sev3", "Low"):       EscalationMode.autonomous,
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

# TRACE: ADR-004, TASK-027
def _load_prompt_templates() -> tuple[str, str]:
    """Load system_prompt and user_prompt_template from YAML. TRACE: ADR-004."""
    with _PROMPT_PATH.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data["system_prompt"], data["user_prompt_template"]


# TRACE: TC-190, TASK-027
def _determine_escalation_level(priority: str) -> EscalationLevel:
    """Map priority to escalation level deterministically. TRACE: TC-190."""
    return _PRIORITY_TO_ESCALATION_LEVEL.get(priority, EscalationLevel.L1)


# TRACE: TC-145, TC-146, TC-147, TC-148, TASK-027
def _determine_escalation_mode(
    severity: SeverityLevel,
    urgency: UrgencyLevel,
) -> EscalationMode:
    """Map (severity, urgency) to escalation mode deterministically. TRACE: TC-145-TC-148."""
    key = (severity.value, urgency.value)
    return _ESCALATION_MODE_TABLE.get(key, EscalationMode.autonomous)


# TRACE: TC-120, TC-124, TC-125, TC-191, TC-192, TASK-027
def _determine_target_team(
    service: str,
    category: str,
    routing_config: dict,
) -> tuple[str, bool, bool]:
    """Determine target_team, routing_fallback, and security_override flags.

    Returns: (target_team, routing_fallback, security_override_applied)
    TRACE: TC-120, TC-124, TC-125, TC-191, TC-192, TASK-027.
    """
    # Security override: unconditional (TC-120, TC-124)
    if category == "security":
        security_team = routing_config.get("security_override_team", "security-ops")
        return security_team, False, True

    service_mappings: dict[str, str] = routing_config.get("service_mappings", {})

    # Known service lookup (TC-125)
    if service in service_mappings:
        return service_mappings[service], False, False

    # Unknown service → fallback (TC-191, TC-192)
    default_team = routing_config.get("default_team", "default-oncall")
    return default_team, True, False


# TRACE: TASK-027
def _build_user_prompt(
    incident: IncidentRecord,
    classification: ClassificationResult,
    priority: str,
    target_team: str,
    escalation_level: EscalationLevel,
    escalation_mode: EscalationMode,
    routing_fallback: bool,
    security_override_applied: bool,
    template: str,
) -> str:
    """Render the user prompt for reasoning generation. TRACE: TASK-027."""
    return template.format(
        incident_id=incident.incident_id,
        service=incident.service,
        environment=incident.environment.value,
        category=classification.category.value,
        severity=classification.severity.value,
        urgency=classification.urgency.value,
        priority=priority,
        target_team=target_team,
        escalation_level=escalation_level.value,
        escalation_mode=escalation_mode.value,
        routing_fallback=routing_fallback,
        security_override_applied=security_override_applied,
    )


# TRACE: TC-122, TASK-027
def _extract_reasoning(raw: str) -> list[str]:
    """Parse LLM response for routing_reasoning list. TRACE: TC-122, TASK-027."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.IGNORECASE)
    data: dict[str, Any] = json.loads(cleaned)
    reasoning = data.get("routing_reasoning", [])
    if not isinstance(reasoning, list) or not reasoning:
        raise ValueError("routing_reasoning must be a non-empty list")
    return [str(r) for r in reasoning]


# ---------------------------------------------------------------------------
# Public agent interface
# ---------------------------------------------------------------------------

class RoutingAgent:
    """Stateless routing agent.

    Routing decisions are deterministic. LLM generates reasoning text only.
    CDR-002: LLM client injected, never instantiated inside.
    TRACE: FR-024, FR-025, FR-028, FR-029, CDR-002, TASK-027.
    """

    # TRACE: FR-024, FR-025, FR-027, FR-028, FR-029, TC-120, TC-190, TASK-027
    @staticmethod
    def run(
        input: IncidentRecord,
        classification: ClassificationResult,
        diagnosis: DiagnosisResult | None,
        priority: str,
        routing_config: dict,
        llm_client: LLMClientProtocol,
    ) -> RoutingResult:
        """Route an incident to the appropriate team with escalation context.

        Routing decisions are fully deterministic:
          - target_team: security override or service_mappings lookup or fallback
          - escalation_level: P1→SEV_ESCALATION, P2→L2, P3/P4→L1
          - escalation_mode: Sev × Urgency table lookup
          - routing_fallback/confidence: set when service not found

        LLM is called ONCE to generate routing_reasoning text only.

        Args:
            input:          The incident.
            classification: Classification agent output.
            diagnosis:      Diagnosis agent output (may be None).
            priority:       Computed priority string (P1–P4).
            routing_config: Loaded routing config dict.
            llm_client:     Injected LLM client (CDR-002 item 2).

        Returns:
            RoutingResult — validated Pydantic model.

        TRACE: FR-024, FR-025, FR-027, FR-028, FR-029, TC-120, TC-190, TASK-027.
        """
        incident_id = input.incident_id

        # Deterministic routing decisions
        target_team, routing_fallback, security_override_applied = _determine_target_team(
            service=input.service,
            category=classification.category.value,
            routing_config=routing_config,
        )
        escalation_level = _determine_escalation_level(priority)
        escalation_mode = _determine_escalation_mode(
            classification.severity,
            classification.urgency,
        )
        routing_confidence = (
            RoutingConfidence.low if routing_fallback else RoutingConfidence.high
        )

        # LLM call for routing_reasoning only
        system_prompt, user_template = _load_prompt_templates()
        user_prompt = _build_user_prompt(
            input, classification, priority,
            target_team, escalation_level, escalation_mode,
            routing_fallback, security_override_applied, user_template,
        )

        reasoning: list[str] = []
        try:
            raw = llm_client.complete(system_prompt, user_prompt)
            reasoning = _extract_reasoning(raw)
        except (json.JSONDecodeError, KeyError, ValueError):
            # Retry once
            try:
                raw2 = llm_client.complete(system_prompt, user_prompt)
                reasoning = _extract_reasoning(raw2)
            except (json.JSONDecodeError, KeyError, ValueError):
                # Use deterministic fallback reasoning
                reason = f"Routed to {target_team} (priority={priority})"
                if security_override_applied:
                    reason = f"security_override_team applied: category=security → {target_team}"
                if routing_fallback:
                    reason = f"Service {input.service} not found; fallback to {target_team}"
                reasoning = [reason]

        return RoutingResult(
            incident_id=incident_id,
            target_team=target_team,
            escalation_level=escalation_level,
            escalation_mode=escalation_mode,
            routing_confidence=routing_confidence,
            routing_fallback=routing_fallback,
            routing_reasoning=reasoning,
        )


---

# 📄 `04_agents/routing_agent.md`

```markdown id="route001"
# Routing Agent — Incident Triage System

## Role

Determines:

- Which team should handle the incident
- Escalation level (who gets paged)

The routing agent does NOT decide `escalation_mode` — that is orchestrator-computed from priority and HITL trigger rules (constitution §2 Orchestrator Authority).

---

## Inputs

- Classification output (`classification.schema.json`) — provides severity, category, environment context
- Diagnosis output (`diagnosis.schema.json`) — provides affected layer and root cause area
- Organizational mapping rules (`config/service_to_team_mapping.yaml`)

---

## Output Schema

Conforms to `docs/99_schemas/routing.schema.json`:

```json
{
  "incident_id": "string",
  "target_team": "string",
  "escalation_level": "L1 | L2 | L3 | SEV_ESCALATION",
  "routing_confidence": 0.0,
  "routing_fallback": false,
  "reasoning": ["string"]
}
```

## Field Definitions

| Field | Type | Required | Notes |
|---|---|---|---|
| `target_team` | string | ✅ | Team slug responsible for handling the incident |
| `escalation_level` | enum | ✅ | Who gets paged: P1→SEV_ESCALATION, P2→L3, P3→L2, P4→L1 |
| `routing_confidence` | float [0,1] | ✅ | Certainty in team assignment; set to low when falling back to default on-call |
| `routing_fallback` | boolean | — | True when no specific team matched; default on-call team used |
| `reasoning` | string[] | — | Steps that determined the team assignment |

**Not in this schema:** `escalation_mode` is orchestrator-computed from priority × HITL trigger rules, not a routing agent output.
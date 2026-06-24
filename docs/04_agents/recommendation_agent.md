
---

# 📄 `04_agents/recommendation_agent.md`

```markdown id="rec001"
# Recommendation Agent — Incident Triage System

## Role

Generates actionable remediation steps based on:

- Diagnosis hypotheses
- Known runbooks
- Historical resolutions

---

## Inputs

- Incident record (`incident.schema.json`) — provides service name, environment, and raw signals needed for context-appropriate runbook references and environment-aware recommendations
- Classification output (`classification.schema.json`) — provides category (informs action type), environment cap (non-prod incidents require lower-impact recommendations)
- Diagnosis output (`diagnosis.schema.json`) — provides root cause hypotheses, affected layer, and evidence

Note: runbook memory / semantic retrieval is a Phase 9 capability and is NOT available in Phase 3. Recommendations must be grounded in the diagnosis output and incident context only — no external knowledge retrieval.

---

## Output Schema

Conforms to `docs/99_schemas/recommendation.schema.json`:

```json
{
  "incident_id": "string",
  "recommended_actions": [
    {
      "action": "string",
      "priority": "high | medium | low",
      "expected_impact": "string"
    }
  ],
  "quick_fix": "string | null",
  "rollback_option": "string | null",
  "runbook_ref": "string | null",
  "confidence": 0.0
}
```

## Field Definitions

| Field | Type | Required | Notes |
|---|---|---|---|
| `recommended_actions` | array | ✅ | At least one action; ordered high → low priority |
| `quick_fix` | string\|null | — | Single fastest mitigation; null if no safe quick fix |
| `rollback_option` | string\|null | — | Rollback procedure when deployment regression is implicated; null otherwise |
| `runbook_ref` | string\|null | — | Reference to most relevant runbook for the incident category; use a default ref when no specific match |
| `confidence` | float [0,1] | ✅ | Reflects recommendation relevance given diagnosis quality |
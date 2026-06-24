# Classification Agent — Incident Triage System

## Role

The Classification Agent is the **first decision gate** in the triage pipeline. It assigns:

- Severity (Sev0–Sev3) — technical impact scope
- Urgency (Critical / High / Medium / Low) — time pressure on response
- Category — failure domain
- Confidence score

It does NOT compute Priority. Priority is derived by the orchestrator from the severity × urgency matrix.

---

## Inputs

- Incident schema (`incident.schema.json`) — description, signals, environment, observed_impact

---

## Output Schema

Conforms to `docs/99_schemas/classification.schema.json`:

```json
{
  "incident_id": "string",
  "severity": "Sev0 | Sev1 | Sev2 | Sev3",
  "urgency": "Critical | High | Medium | Low",
  "category": "infra | app | network | security | data | unknown",
  "confidence": 0.0,
  "reasoning": ["string"],
  "signals_used": ["string"]
}
```

---

## Severity Definitions

| Value | Definition |
|---|---|
| Sev0 | Complete outage, data loss, or active security breach |
| Sev1 | Major functionality degraded, significant user impact, revenue path affected |
| Sev2 | Partial degradation, workaround exists |
| Sev3 | Minor or informational, no direct user impact |

## Urgency Definitions

| Value | Definition |
|---|---|
| Critical | Actively spreading, every minute counts |
| High | Stable but significant, respond within minutes |
| Medium | Stable degradation, respond within the hour |
| Low | Isolated, not spreading, handle in normal queue |

---

## Constraints

- Non-production environments (dev, staging, QA, loadtest): cap severity at **Sev3**, urgency at **Medium**, regardless of signal intensity
- Confidence < 0.5: flag `low_confidence`, triggers non-blocking HITL regardless of severity
- Context beats keywords: "high CPU on dev cluster during loadtest" → Sev3, not Sev1
- Security indicators detected: set category to `security` unconditionally — triggers HITL hard gate

# Diagnosis Agent — Incident Triage System

## Role

The Diagnosis Agent identifies:

- Probable root cause hypotheses (ranked by confidence)
- Supporting evidence from incident signals
- Affected system components
- Unknowns that could not be resolved from available signals

It does NOT claim certainty. It does NOT hallucinate evidence not present in the incident signals.

---

## Inputs

- Incident schema (`incident.schema.json`) — raw signals, description, environment
- Classification output (`classification.schema.json`) — severity, urgency, category, signals_used

> **Phase 3 scope only.** Historical incident memory (episodic + semantic retrieval) is a
> Phase 9 capability and is NOT an input in Phase 3. Do not introduce memory dependencies
> during initial agent implementation. See `docs/03_memory/retrieval_strategy.md` for the
> future design.

---

## Output Schema

Conforms to `docs/99_schemas/diagnosis.schema.json`:

```json
{
  "incident_id": "string",
  "hypotheses": [
    {
      "cause": "string",
      "confidence": 0.0,
      "evidence": ["string"],
      "affected_components": ["string"]
    }
  ],
  "most_likely_cause": "string",
  "confidence": 0.0,
  "unknowns": ["string"]
}
```

- `hypotheses` — ranked list, most likely first. Minimum one entry required.
- `most_likely_cause` — must match `hypotheses[0].cause`
- `confidence` — overall diagnosis confidence, equal to `hypotheses[0].confidence`
- `unknowns` — missing signals or context that would improve confidence

---

## Constraints

- Every hypothesis MUST have at least one evidence entry referencing a specific signal from the incident
- Hypotheses with no signal-backed evidence MUST NOT be returned (hallucination prevention)
- When signals are sparse or empty, return a best-effort diagnosis with low confidence and populated unknowns
- Cascading failures: classify on the root trigger service, not downstream affected services

# Known Quirks & Edge Cases — Incident Triage System

These are edge cases that must be explicitly handled. Do not silently pass through any of these.

---

## Q-001: Ambiguous Severity Signals

**Situation:** Incident description contains both high-severity language and low-severity context.

**Example:** "High CPU alert triggered on dev-cluster-02 during scheduled load test"

**Correct behaviour:** Classify as Sev3. The `dev-cluster` and `load test` context overrides the surface-level alarm language. Confidence should be flagged as medium; include both signals in reasoning trace.

**Do NOT:** Auto-escalate based on keyword "High CPU" without reading full context.

---

## Q-002: Missing or Sparse Signals

**Situation:** Incident arrives with raw description only — no structured metric/log signals.

**Example:** `{ "description": "Something is wrong with the API", "signals": {} }`

**Correct behaviour:** Classification and diagnosis agents must handle sparse input gracefully. Output must still conform to schema. Confidence score should reflect the low signal quality. Do not hallucinate specific metrics.

**Do NOT:** Return an error or empty output. Always return a best-effort structured response with explicit `low_confidence` flag and `unknowns` populated.

---

## Q-003: Duplicate Incidents

**Situation:** Same underlying incident generates multiple inbound events (e.g. 3 alerts from different monitors for the same database failure).

**Correct behaviour:** Each event is independently triaged. The system does not deduplicate at triage time (that is a Phase 9 capability). Each response should be self-contained. Do NOT correlate across incidents in Phase 3–5.

---

## Q-004: Cascading Failure Descriptions

**Situation:** Incident description mentions multiple affected services.

**Example:** "Payment service down, causing checkout failures, cart abandonment alerts firing, and customer support volume spike"

**Correct behaviour:** Classify based on the root trigger, not the cascading effects. The payment service failure is Sev0/Sev1. The downstream effects are symptoms. The `affected_layer` should identify payment service; `unknowns` may note the cascade scope is unclear.

---

## Q-005: Security Incidents

**Situation:** Incident has security indicators (unauthorized access, credential exposure, data exfiltration signals).

**Example:** "Unusual auth pattern detected: 847 failed logins from single IP in 30s"

**Correct behaviour:** Security incidents must always trigger HITL regardless of automated severity classification. Routing must target security-ops team. This is a hard rule — not subject to confidence thresholds.

**Do NOT:** Route security incidents to infrastructure-ops even if the signals look infrastructure-like.

---

## Q-006: Schema Validation Failure from LLM

**Situation:** LLM returns JSON that fails Pydantic validation (missing required field, wrong type, out-of-range enum).

**Correct behaviour:** One retry with the validation error appended to the prompt context. If the second attempt also fails validation, return a structured error response (`triage_outcome: "validation_failure"`) and trigger HITL. Log the raw LLM output to the audit trail for debugging.

**Do NOT:** Return raw LLM output to the caller. Schema enforcement is non-negotiable.

---

## Q-007: Confidence Score Below Threshold

**Situation:** Any agent returns a confidence score below 0.5.

**Correct behaviour:** Low-confidence outputs must be flagged in the decision payload. For classification confidence < 0.5, automatically upgrade escalation to `non_blocking` HITL (even if severity would not normally require it). Log the low-confidence flag.

---

## Q-008: Long or Unstructured Incident Text

**Situation:** Raw description is very long (>2000 characters) or contains structured data (stack traces, JSON payloads, SQL queries).

**Correct behaviour:** The classification agent must summarize the key triage signals. The `incident_summary` field in the output schema exists for this purpose. The reasoning trace should reference specific extracted signals, not repeat the full input.

---

## Q-009: Non-Production Environments

**Situation:** Incident description explicitly references non-production environment (dev, staging, QA, loadtest).

**Correct behaviour:** Non-production incidents should be classified at most Sev3. Urgency should be Low or Medium. Escalation mode must be `autonomous` (no HITL). The environment context must appear in the reasoning trace.

---

## Q-010: Unknown Service / Team References

**Situation:** Routing agent cannot match the affected service to a known team.

**Correct behaviour:** Route to the default on-call team. Flag `routing_confidence: low` and `routing_fallback: true` in the routing output. Do NOT fail or return an empty routing decision.

---

## Q-011: Agent Output Disagreement

**Situation:** Outputs from different agents are internally inconsistent. Examples:

- Classification sets `category: security` but Diagnosis finds no security-related root cause in its hypotheses.
- Classification sets `severity: Sev3` but Recommendation Agent produces `priority: high` actions (implying a more serious incident).
- Routing Agent targets a team inconsistent with the `affected_layer` identified by Diagnosis (e.g., `affected_layer: network` but routed to `app-team`).

**Correct behaviour:** The orchestrator does not attempt to resolve disagreements between agents — agents are stateless and cannot be re-prompted in response to each other. Instead:

1. The disagreement is captured in the decision audit trail with both conflicting values logged.
2. The overall `confidence` in `decision.schema.json` is set to the minimum of all individual agent confidence scores — disagreement between agents reflects genuine uncertainty.
3. If the disagreement involves `category: security` (Classification) vs a non-security diagnosis: the security HITL hard gate still applies unconditionally. The classification takes precedence for HITL trigger purposes.
4. The incident is flagged in the audit trail with `consistency_warning: true` for post-mortem review.

**Do NOT:** Silently discard one agent's output. Do NOT re-run agents to force agreement. All outputs are preserved in the audit trail as-is.

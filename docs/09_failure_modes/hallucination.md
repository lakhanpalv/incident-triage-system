# Failure Mode: Hallucination in Incident Triage

## Definition

System produces plausible but incorrect root cause or remediation steps.

---

## Risk

High — can lead to incorrect remediation and downtime extension.

---

## Mitigations

- Evidence requirement for every diagnosis
- Confidence thresholds for escalation
- HITL gating for high-risk actions
- Retrieval grounding from runbooks/logs

---

## Detection Strategy

- Compare predicted vs actual resolution post-incident
- Flag unsupported claims in reasoning trace
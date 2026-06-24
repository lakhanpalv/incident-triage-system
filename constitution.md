# Constitution — Incident Triage Agent System

## Purpose

This document defines the **non-negotiable rules** governing the design, implementation, and evolution of the system.

Any violation must be treated as a system design failure.

---

# 1. Schema Supremacy

* All inputs and outputs MUST conform to defined schemas
* No free-form text outputs are allowed in agent communication
* Schema validation is mandatory at every boundary

---

# 2. Orchestrator Authority

* Only the orchestrator controls state transitions
* Agents are stateless and cannot modify global state
* No agent may call another agent directly

---

# 3. Deterministic Execution

* The system must behave predictably for identical inputs
* randomness must be controlled or logged
* outputs must be reproducible

**Clarification on LLM non-determinism:** LLM calls are inherently stochastic. "Reproducible" in this system means:

1. **Control flow is deterministic** — the same input always traverses the same state machine path (INGEST → CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE → HITL GATE → COMPLETE). State transitions depend on schema-validated fields (severity, priority, confidence), not on LLM output text.
2. **Temperature is set to 0** for all agent calls to minimise output variance. This is the practical implementation of reproducibility at the LLM layer.
3. **Evaluation uses aggregate metrics across the full dataset**, not single-run point comparisons. A ±2% score variance across runs is acceptable; a >5% variance signals prompt instability and must be investigated.
4. **Regression detection compares rolling averages**, not individual outputs. See `docs/08_evaluation/` for CI gate definitions.

---

# 4. Evaluation Before Optimization

* No optimization is allowed without evaluation metrics
* performance must be measured before improvement attempts
* synthetic data must exist before tuning

---

# 5. Explicit Uncertainty Handling

* every decision must include:

  * confidence score
  * reasoning trace
* low confidence must trigger fallback or escalation

---

# 6. Human-in-the-Loop Safety

* high-risk decisions must require human approval
* system must support override and audit
* human feedback must be captured

---

# 7. Observability by Default

* every decision must be logged
* every state transition must be traceable
* failures must be diagnosable

---

# 8. Failure is a First-Class Citizen

* failures must be handled explicitly
* no silent failures allowed
* fallback paths must always exist

---

# 9. No Hidden Logic

* all decision-making logic must be visible
* prompts must be version-controlled
* reasoning must be inspectable

---

# 10. System Over Prompts

* system design > prompt engineering
* architecture decisions take precedence over prompt tweaks

---

# 11. Incremental Complexity

* system must evolve in layers
* no premature optimization
* no over-engineering early phases

---

# Final Principle

> If the system cannot be tested, it does not exist.

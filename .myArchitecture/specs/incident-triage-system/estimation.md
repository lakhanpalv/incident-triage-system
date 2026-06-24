# Estimation: Incident Triage System — AI-Assisted Decision Intelligence Layer

<!--
TRACE: REQ-F-019 (Estimation Template)
CDR: CDR-V2-007 (estimation informational)
-->

**Spec:** incident-triage-system
**Created:** 2026-06-22
**Version:** 1.0
**Estimation Method:** Hybrid (SP + Token Budget + Confidence)

---

## Summary

| Metric | Planned | Actual |
|---|---|---|
| **Total SP** | — | — |
| **Total Tokens** | — | — |
| **Total Sessions** | — | — |
| **Confidence** | — | — |
| **Health Signal** | — | — |

---

## Story Point Reference (Fibonacci Scale)

| SP | Description | Example |
|---|---|---|
| **1** | Trivial, no ambiguity, single file, single agent | Fix a typo, add one test case |
| **2** | Small, well-understood, 1-3 files, single agent | Add a new EARS requirement with AC |
| **3** | Moderate, clear scope, 3-8 files, 1-2 agents | Create a new ADR with design implications |
| **5** | Significant, some complexity, 5-15 files, 2-3 agents | Implement a new skill with SKILL.md + tests |
| **8** | Large, cross-cutting, multiple agents, some uncertainty | Full requirements phase for a medium spec |
| **13** | Very large, high complexity, discovery needed | Full design phase with multiple ADRs |
| **21** | Epic-scale, should be decomposed further | Complete spec lifecycle (requirements through validation) |

---

## Per-Phase Estimation

### Requirements

| Metric | Planned | Actual | Variance |
|---|---|---|---|
| **SP** | — | — | — |
| **Token Budget** | — | — | — |
| **Confidence** | Low / Med / High | — | — |
| **Sessions** | — | — | — |
| **Owner** | Zoya | — | — |

**Notes:** —

---

### Design

| Metric | Planned | Actual | Variance |
|---|---|---|---|
| **SP** | — | — | — |
| **Token Budget** | — | — | — |
| **Confidence** | Low / Med / High | — | — |
| **Sessions** | — | — | — |
| **Owner** | Paulo | — | — |

**Notes:** —

---

### Test Planning

| Metric | Planned | Actual | Variance |
|---|---|---|---|
| **SP** | — | — | — |
| **Token Budget** | — | — | — |
| **Confidence** | Low / Med / High | — | — |
| **Sessions** | — | — | — |
| **Owner** | Maia | — | — |

**Notes:** —

---

### Implementation

| Metric | Planned | Actual | Variance |
|---|---|---|---|
| **SP** | — | — | — |
| **Token Budget** | — | — | — |
| **Confidence** | Low / Med / High | — | — |
| **Sessions** | — | — | — |
| **Owner** | Axel | — | — |

**Notes:** —

---

### Validation

| Metric | Planned | Actual | Variance |
|---|---|---|---|
| **SP** | — | — | — |
| **Token Budget** | — | — | — |
| **Confidence** | Low / Med / High | — | — |
| **Sessions** | — | — | — |
| **Owner** | Maia + Lina | — | — |

**Notes:** —

---

## Actual vs Planned Tracking

| Phase | Planned SP | Actual SP | Planned Tokens | Actual Tokens | Planned Sessions | Actual Sessions | Health Signal |
|---|---|---|---|---|---|---|---|
| Requirements | — | — | — | — | — | — | — |
| Design | — | — | — | — | — | — | — |
| Test Planning | — | — | — | — | — | — | — |
| Implementation | — | — | — | — | — | — | — |
| Validation | — | — | — | — | — | — | — |
| **TOTAL** | **—** | **—** | **—** | **—** | **—** | **—** | **—** |

---

## Health Signal Calculation

| Signal | Condition | Action |
|---|---|---|
| **On Track** | Actual within 25% of planned (tokens or SP) | Continue as planned |
| **At Risk** | 25-50% above planned | Review scope, consider /critique |
| **Off Track** | >50% above planned | Escalate, re-estimate remaining phases |
| **Ahead** | >20% below planned | Opportunity to reallocate or pull forward |

---

## Assumptions

1. Requirements stable after approval (no major scope changes)
2. Azure OpenAI endpoint and credentials available for implementation phases
3. Synthetic data generation (Phase 2) completes before agent evaluation begins
4. HITL dashboard is a lightweight React app, not a full product build

---

## Risks to Estimation

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| LLM output schema compliance lower than expected | +1-2 implementation sessions | Medium | Strict Pydantic validation at every boundary; retry logic in Phase 3 |
| Synthetic data quality insufficient for evaluation | Blocks Phase 5 | Low-Med | Define ground truth labeling criteria before generator is built |
| Azure Durable Functions state machine complexity | +2-3 sessions in Phase 4 | Medium | Prototype state transitions in Phase 3 before full orchestration |
| HITL UI scope creep | +1 session | Low | Scope to approve/override/escalate only — no analytics dashboard in MVP |

---

## Notes

- Estimation reviewed by: —
- Re-estimation triggers: Major scope change, phase gate variance >30%, LLM provider change
- Next review: After requirements phase completion

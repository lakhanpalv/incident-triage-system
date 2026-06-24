# Estimation: {{featureName}}

<!--
TRACE: REQ-F-019 (Estimation Template)
TRACE: TASK-033 (Replace estimation.md template)
TRACE: TC-025, TC-026, TC-030
CDR: CDR-V2-007 (estimation informational)
-->

**Spec:** {{specSlug}}
**Created:** {{currentDate}}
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
| **Owner** | Soren | — | — |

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

**How to calculate:**
```
Variance % = ((Actual - Planned) / Planned) * 100

If Variance <= 25%  → On Track
If 25% < Variance <= 50%  → At Risk
If Variance > 50%  → Off Track
If Variance < -20%  → Ahead
```

---

## Confidence Ratings

| Level | Accuracy Range | When to Use |
|---|---|---|
| **High** | +/- 15% | Well-understood domain, clear requirements, historical data available |
| **Med** | +/- 30% | Some unknowns, moderate familiarity, similar past work |
| **Low** | +/- 50% | Significant unknowns, new domain, exploratory work |

---

## Progressive Refinement

| Level | Accuracy | When | Who |
|---|---|---|---|
| Shaping | +/- 50% | Before specs exist | Zoya + Paulo at epic level |
| Requirements | +/- 30% | After EARS requirements | Soren refines per-story |
| Tasks | +/- 15% | After task breakdown | Soren with historical data |
| Actuals | Exact | After completion | /learning-loop captures measured values |

**Important:** First estimation is NOT final. Estimates are forecasts, not commitments. Refine at each phase gate.

---

## Session Count Estimate

| Phase | Estimated Sessions | Actual Sessions | Notes |
|---|---|---|---|
| Requirements | — | — | — |
| Design | — | — | — |
| Test Planning | — | — | — |
| Implementation | — | — | — |
| Validation | — | — | — |
| **TOTAL** | **—** | **—** | — |

**Session definition:** One continuous operator + agent working period (typically 30-90 minutes).

---

## Scenario-Based Estimation

| Scenario | SP Multiplier | Token Multiplier | When to Use |
|---|---|---|---|
| **Optimistic** | 0.7x | 0.6x | Well-understood domain, experienced operator |
| **Likely** | 1.0x | 1.0x | Normal conditions, moderate familiarity |
| **Conservative** | 1.5x | 2.0x | New domain, uncertain requirements |

---

## Assumptions

1. Team members available as per allocation
2. Requirements stable after approval (no major scope changes)
3. Development environment ready
4. External dependencies available on time

---

## Risks to Estimation

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| Requirements change after approval | +30-50% tokens | Low | Strict approval gates, change control |
| Technical complexity underestimated | +1-2 sessions | Medium | Spike/discovery story for uncertain areas |
| Agent rework rate above 30% | +40% tokens | Medium | Run /critique before /approve |
| New technology learning curve | 2x human time in weeks 1-4 | Low-Med | Use maturity multiplier |

---

## Notes

- Estimation reviewed by: —
- Estimation method: Relative to reference stories (see `.myArchitecture/metrics/baselines/reference-stories.json`)
- Re-estimation triggers: Major scope change, resource change, blocker identified, phase gate variance >30%
- Next review: After design phase completion

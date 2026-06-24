---
template: hypothesis-definition
version: 1.0
owner: Soren (Delivery Owner)
phase: shaping
trace: REQ-F-013, REQ-F-011, TASK-016
description: >
  Hypothesis definition template for Path 5 (Proof of Concept) shaping. Captures
  the hypothesis, success criteria, time-box budget, and decision framework for a
  POC. This is the first document in Path 5 — it must be completed before any
  product or functional work begins. Soren leads this document with no co-agents.
  References .claude/docs/HOW-TO-POC.md for detailed POC workflow guidance.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{poc_start_date}}"
  - "{{poc_end_date}}"
  - "{{poc_context}}"
  - "{{decision_description}}"
  - "{{hypothesis_solution}}"
  - "{{hypothesis_audience}}"
  - "{{hypothesis_outcome}}"
  - "{{hypothesis_signal}}"
  - "{{criterion_id}}"
  - "{{criterion_description}}"
  - "{{measurement_method}}"
  - "{{pass_threshold}}"
  - "{{fail_threshold}}"
  - "{{data_source}}"
  - "{{in_scope_item}}"
  - "{{out_of_scope_item}}"
  - "{{acceptable_shortcut}}"
  - "{{duration_weeks}}"
  - "{{sp_budget}}"
  - "{{token_budget}}"
  - "{{risk_description}}"
  - "{{risk_mitigation}}"
  - "{{technology}}"
  - "{{integration_point}}"
---

<!-- TRACE: REQ-F-013, REQ-F-011, TASK-016, TC-017 -->

# Hypothesis Definition: {{initiative_name}}

**Date:** {{date}}
**Author:** Soren (Delivery Owner)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}
**POC Time-Box:** {{poc_start_date}} to {{poc_end_date}}

---

## POC Context

<!--
  Why are we running a POC instead of committing directly to a full initiative?
  A POC is appropriate when there is genuine uncertainty that cannot be resolved
  through analysis alone — it requires building something to learn.

  Key questions to answer:
  - What specific uncertainty are we trying to resolve?
  - What decision does this POC inform? (Build / Buy / Partner / Don't)
  - What is the cost of being wrong without a POC?
  - Why can't this question be answered through research, spikes, or vendor demos?

  Reference: .claude/docs/HOW-TO-POC.md for full POC workflow guidance.
-->

### Why a POC?

{{poc_context}}

### Decision This POC Informs

<!--
  Be explicit about the decision gate. The POC exists to generate evidence
  for a specific decision — not to explore open-ended possibilities.
-->

**Decision:** {{decision_description}}

**Options under consideration:**

| Option | Description | POC Required? |
|---|---|---|
| Build | {{build_description}} | Yes — this POC tests feasibility |
| Buy | {{buy_description}} | No / Separate evaluation |
| Partner | {{partner_description}} | No / Separate evaluation |
| Don't | Accept current state | Default if POC fails |

---

## Hypothesis Statement

<!--
  The core hypothesis using a structured, falsifiable format.
  A good hypothesis is:
  - Falsifiable: It is possible to prove it wrong
  - Specific: It names the solution, audience, and outcome concretely
  - Time-bound: The POC has a fixed duration to validate or invalidate it
  - Measurable: The "we will know this is true when" clause uses quantitative signals

  Anti-patterns to avoid:
  - "We believe this technology is good" — not falsifiable
  - "We believe users will like it" — not measurable
  - "We believe it will improve things" — not specific
-->

> **We believe that** [{{hypothesis_solution}}]
> **for** [{{hypothesis_audience}}]
> **will result in** [{{hypothesis_outcome}}].
> **We will know this is true when** [{{hypothesis_signal}}].

### Hypothesis Decomposition

<!--
  Break the hypothesis into testable sub-hypotheses if it is compound.
  Each sub-hypothesis should be independently validatable within the time-box.
  If the main hypothesis cannot be decomposed, state "Single hypothesis — no decomposition needed."
-->

| Sub-Hypothesis | Tests | Dependency |
|---|---|---|
| {{sub_hypothesis}} | {{what_it_tests}} | Independent / Requires SH-1 |
| {{sub_hypothesis}} | {{what_it_tests}} | Independent / Requires SH-1 |

---

## Success Criteria

<!--
  Each criterion must be binary: pass or fail. No partial credit.
  Subjective criteria ("feels fast", "users are happy") are not acceptable.
  Every criterion needs a concrete measurement method and data source.

  Good criterion: "API response time < 200ms at p95 under 100 concurrent requests"
  Bad criterion:  "API performs well under load"

  Good criterion: "3 of 5 test users complete the workflow without assistance"
  Bad criterion:  "Users find the workflow intuitive"
-->

| ID | Criterion | Measurement Method | Pass Threshold | Fail Threshold | Data Source |
|---|---|---|---|---|---|
| SC-01 | {{criterion_description}} | {{measurement_method}} | {{pass_threshold}} | {{fail_threshold}} | {{data_source}} |
| SC-02 | {{criterion_description}} | {{measurement_method}} | {{pass_threshold}} | {{fail_threshold}} | {{data_source}} |
| SC-03 | {{criterion_description}} | {{measurement_method}} | {{pass_threshold}} | {{fail_threshold}} | {{data_source}} |

### Minimum Viable Evidence

<!--
  What is the minimum number of success criteria that must pass for the
  hypothesis to be considered validated?
  Options: All must pass / Majority must pass / Specific combination required
-->

**Rule:** {{minimum_viable_evidence_rule}}

---

## Scope Boundaries

<!--
  POC scope must be the MINIMUM needed to validate or invalidate the hypothesis.
  Every in-scope item should directly contribute to measuring a success criterion.
  If an item doesn't connect to a success criterion, it is out of scope.
-->

### In Scope

<!--
  List only what is necessary to test the hypothesis.
  Each item should reference the success criterion it supports.
-->

| Item | Supports Criterion | Rationale |
|---|---|---|
| {{in_scope_item}} | SC-01 | {{rationale}} |
| {{in_scope_item}} | SC-02 | {{rationale}} |
| {{in_scope_item}} | SC-01, SC-03 | {{rationale}} |

### Out of Scope

<!--
  Explicitly exclude everything that is not needed for hypothesis validation.
  Being explicit about exclusions prevents scope creep during implementation.
-->

- {{out_of_scope_item}} — {{reason_excluded}}
- {{out_of_scope_item}} — {{reason_excluded}}
- {{out_of_scope_item}} — {{reason_excluded}}

### Acceptable Shortcuts

<!--
  Simplifications that are acceptable in the POC but would NOT be acceptable
  in a production implementation. Document these so reviewers understand
  the delta between POC quality and production quality.
-->

| Shortcut | POC Approach | Production Approach | Risk |
|---|---|---|---|
| {{acceptable_shortcut}} | {{poc_approach}} | {{production_approach}} | {{risk_if_carried_to_production}} |
| {{acceptable_shortcut}} | {{poc_approach}} | {{production_approach}} | {{risk_if_carried_to_production}} |
| {{acceptable_shortcut}} | {{poc_approach}} | {{production_approach}} | {{risk_if_carried_to_production}} |

---

## Time-Box Budget

<!--
  POC duration: 1-4 weeks. SP budget: 5-13 SP.
  These are hard constraints — exceeding them requires explicit approval.
  If the POC cannot be completed within budget, the scope must be reduced
  or the hypothesis must be simplified.
-->

| Dimension | Budget | Notes |
|---|---|---|
| **Duration** | {{duration_weeks}} weeks | Hard cap — no extensions without approval |
| **Story Points** | {{sp_budget}} SP | Fibonacci scale (5, 8, or 13) |
| **Token Budget** | {{token_budget}} tokens | Agent consumption forecast |
| **Team** | {{team_allocation}} | Names/roles assigned to POC |

### Weekly Milestone Breakdown

<!--
  Define what should be accomplished each week.
  Front-load setup and core implementation. Back-load validation and measurement.
  The final week must include time for documentation and decision-making.
-->

| Week | Focus | Deliverables | SP Allocation |
|---|---|---|---|
| Week 1 | Setup + core implementation | Environment ready, core mechanism built | {{sp}} SP |
| Week 2 | Validation + measurement | All success criteria measured, data collected | {{sp}} SP |
| Week 3 | Documentation + decision | Results documented, recommendation prepared | {{sp}} SP |
| Week 4 | Buffer (if 4-week POC) | Address gaps, extend measurements if needed | {{sp}} SP |

<!--
  Adjust the number of rows to match {{duration_weeks}}.
  For 1-week POCs, compress into daily milestones instead.
-->

---

## Risk Register

<!--
  POC-specific risks. These are different from project-level risks because
  they focus on threats to the POC's ability to produce a valid conclusion.
  The worst POC outcome is "inconclusive" — these risks target that failure mode.
-->

| ID | Risk | Probability | Impact | Mitigation |
|---|---|---|---|---|
| PR-001 | POC proves hypothesis but production constraints make it infeasible | Medium | High | Document all shortcuts in Acceptable Shortcuts section; include production feasibility as a success criterion |
| PR-002 | Insufficient time to reach conclusive results | Medium | Critical | Define minimum viable evidence upfront; reduce scope rather than extend time-box |
| PR-003 | Success criteria too loose to be meaningful | Low | High | Peer review criteria before POC starts; require quantitative thresholds for every criterion |
| PR-004 | {{risk_description}} | High / Medium / Low | Critical / High / Medium / Low | {{risk_mitigation}} |
| PR-005 | {{risk_description}} | High / Medium / Low | Critical / High / Medium / Low | {{risk_mitigation}} |

---

## Decision Framework

<!--
  Define what happens after the POC concludes.
  The decision tree must be agreed upon BEFORE the POC starts — not after.
  This prevents post-hoc rationalization of ambiguous results.
-->

### Decision Tree

```
POC Complete
├── Hypothesis VALIDATED (all/majority criteria pass)
│   ├── Proceed to full shaping: /shaping new <name>
│   ├── POC artifacts inform product-brief.md and design-spec.md
│   └── Success criteria become baseline NFRs for the full spec
│
├── Hypothesis INVALIDATED (majority criteria fail)
│   ├── Document learnings in learning.md (/learning-loop)
│   ├── Archive POC artifacts
│   └── Evaluate alternative approaches or accept current state
│
└── INCONCLUSIVE (mixed results, insufficient data)
    ├── Option A: Extend POC by 1 week (requires approval)
    ├── Option B: Narrow hypothesis and re-run with reduced scope
    └── Option C: Escalate to stakeholders for direction
```

### Decision Authority

| Decision | Authority | Escalation Path |
|---|---|---|
| Hypothesis validated — proceed to shaping | {{authority}} | N/A |
| Hypothesis invalidated — archive | {{authority}} | N/A |
| Inconclusive — extend POC | {{authority}} | {{escalation}} |
| Inconclusive — pivot hypothesis | {{authority}} | {{escalation}} |

---

## Technical Approach Sketch

<!--
  High-level technical approach for the POC. This is NOT a full design —
  just enough to estimate effort and identify blockers.
  The design-spec.md (if the POC succeeds) will contain the real architecture.

  Keep this section brief. If it exceeds one page, the POC scope is too large.
-->

### Key Technologies

| Technology | Purpose in POC | Existing / New | Notes |
|---|---|---|---|
| {{technology}} | {{purpose}} | Existing / New | {{notes}} |
| {{technology}} | {{purpose}} | Existing / New | {{notes}} |

### Integration Points

<!--
  Systems the POC must integrate with to test the hypothesis.
  Prefer mocks/stubs over real integrations where possible to reduce risk.
-->

| System | Integration Type | Real / Mocked | Rationale |
|---|---|---|---|
| {{integration_point}} | {{type}} | Real / Mocked | {{rationale}} |
| {{integration_point}} | {{type}} | Real / Mocked | {{rationale}} |

### Data Strategy

<!--
  How will the POC handle data?
  Options: synthetic data, anonymized production data, live data (with safeguards).
  POCs should NOT use production data unless the hypothesis specifically requires it.
-->

**Approach:** {{data_strategy}}
**Volume:** {{data_volume}}
**Sensitivity:** {{data_sensitivity}}

### Architecture Sketch

<!--
  Minimal text-based diagram showing the POC's components and data flow.
-->

```
{{actor}} ──→ [POC Component] ──→ {{integration_point}}
                    │
                    └──→ [Measurement / Logging]
```

---

## Exit Criteria

<!--
  When is the POC "done"? These criteria are externally defined (per REQ-F-013)
  and must be met regardless of whether the hypothesis is validated or invalidated.

  A completed POC always produces:
  1. Measured results for all success criteria
  2. A documented recommendation (proceed / don't proceed / inconclusive)
  3. Learnings that inform future work
-->

- [ ] All success criteria have been measured and results recorded
- [ ] Each criterion has a clear pass/fail determination
- [ ] Results are documented with supporting evidence (logs, metrics, screenshots)
- [ ] Decision recommendation is written with rationale
- [ ] Acceptable shortcuts are documented with production gap assessment
- [ ] Learnings are captured (feed into `/learning-loop` if POC succeeds)
- [ ] POC code/artifacts are tagged and archived (not merged to main)

---

## Next Steps

After hypothesis-definition.md is approved:
1. Proceed to `product-brief.md` (minimal — focused on POC context, not full product vision)
2. Proceed to `functional-spec.md` (focused — only features needed to test hypothesis)
3. If hypothesis validated after POC execution: `/shaping new <name>` for full initiative
4. Update `status.yaml` — `hypothesis-definition.status: "completed"`

---

## Self-Evaluation

<!--
  To be completed by the author (Soren) before requesting review.
  Score each dimension: Strong / Adequate / Weak / Not Addressed.
-->

| Dimension | Score | Notes |
|---|---|---|
| Hypothesis is falsifiable and specific | Strong / Adequate / Weak / Not Addressed | |
| Success criteria are binary and measurable | Strong / Adequate / Weak / Not Addressed | |
| Scope is the minimum needed to test hypothesis | Strong / Adequate / Weak / Not Addressed | |
| Time-box is realistic for the defined scope | Strong / Adequate / Weak / Not Addressed | |
| Decision framework is agreed upon before POC starts | Strong / Adequate / Weak / Not Addressed | |
| Acceptable shortcuts are explicitly documented | Strong / Adequate / Weak / Not Addressed | |
| Exit criteria are externally verifiable | Strong / Adequate / Weak / Not Addressed | |
| Risks focus on POC validity, not project-level concerns | Strong / Adequate / Weak / Not Addressed | |
| Technical approach is minimal and focused | Strong / Adequate / Weak / Not Addressed | |
| No fabricated criteria or assumed outcomes | Strong / Adequate / Weak / Not Addressed | |

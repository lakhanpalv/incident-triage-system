---
template: planning-package
version: 2.0
owner: Soren (Delivery Owner)
phase: shaping
trace: REQ-F-005, REQ-F-008, REQ-F-011, TASK-014
description: >
  Planning package template for the shaping phase. Consolidates epic
  decomposition, user story proposals, enablers, estimation notes, and
  delivery roadmap. This is the final shaping deliverable — it provides
  the bridge from "what and why" (shaping) to "how we build" (specs).
  Consumed by /new-spec to create individual spec folders per epic.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{shaping_mode}}"
  - "{{epic_name}}"
  - "{{epic_purpose}}"
  - "{{story_description}}"
  - "{{story_sp_estimate}}"
  - "{{story_confidence}}"
  - "{{enabler_name}}"
  - "{{enabler_type}}"
  - "{{enabler_description}}"
  - "{{enabler_sp_estimate}}"
---

<!-- TRACE: REQ-F-005, REQ-F-011, TASK-014, TC-050 -->

# Planning Package: {{initiative_name}}

**Date:** {{date}}
**Author:** {{author}}
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}
**Product Brief:** {{product_brief_reference}}
**Functional Spec:** {{functional_spec_reference}}
**Design Spec:** {{design_spec_reference}}

---

> **First estimation is NOT final at shaping stage.** These estimates are informed
> guesses based on product brief and high-level design. Actual effort will be
> determined during detailed requirements and design phases. Use these numbers
> for roadmap planning, not for delivery commitments.

---

## Epics

<!--
  Each epic represents a cohesive deliverable that can be independently
  specified, built, and validated. Epics map to individual spec folders
  created via /new-spec.

  Sizing guidance:
  - Target: 13-50 SP per epic
  - If > 50 SP: split into smaller epics
  - If < 8 SP: consider merging with related epic

  Each epic MUST have:
  - Clear purpose statement
  - 3+ acceptance criteria (plain language — refined to EARS during /requirements)
  - Proposed user stories with SP estimates
  - Identified enablers (if any)
-->

<!--
  EPIC SIZING GUIDANCE:
  - Target: 13-50 SP per epic
  - If > 50 SP: split into smaller epics
  - If < 8 SP: consider merging with related epic
  - Each epic becomes ONE spec created via /new-spec
  - Epics within the same spec SHOULD be of roughly comparable size

  NOTE: User stories are intentionally NOT authored at shaping level.
  Stories are too granular for this stage — they emerge during /requirements
  for each spec. At shaping we define epics, acceptance criteria, and enablers only.
-->

### EPIC-01: {{epic_name}}

**Purpose:** {{epic_purpose}}
**Feature Area:** {{feature_area}} (from functional-spec.md)
**Components:** {{components}} (from design-spec.md)
**Priority:** P0 / P1 / P2
**SP Estimate:** {{sp_estimate}} | **Confidence:** High / Medium / Low
**Depends On:** {{epic_dependencies}} (or "None")
**Can Start In Parallel With:** {{parallel_epics}} (or "None")

**Acceptance Criteria:**
<!--
  Shaping-level AC are intentionally lighter than EARS requirements.
  Format: Plain language checkboxes.
  These are refined into EARS requirements (WITH SHALL, ending with period)
  during the /requirements phase for each spec.
-->
- [ ] AC-1: {{acceptance_criterion}}
- [ ] AC-2: {{acceptance_criterion}}
- [ ] AC-3: {{acceptance_criterion}}

**Enablers:**

| ID | Enabler | Type | Description | SP Estimate | Blocks |
|---|---|---|---|---|---|
| ENABLER-01.01 | {{enabler_name}} | Infrastructure / Research / Tooling / Compliance | {{enabler_description}} | {{enabler_sp_estimate}} | Epic start |

---

### EPIC-02: {{epic_name}}

**Purpose:** {{epic_purpose}}
**Feature Area:** {{feature_area}}
**Components:** {{components}}
**Priority:** P0 / P1 / P2
**SP Estimate:** {{sp_estimate}} | **Confidence:** High / Medium / Low
**Depends On:** {{epic_dependencies}} (or "None")
**Can Start In Parallel With:** {{parallel_epics}} (or "None")

**Acceptance Criteria:**
- [ ] AC-1: {{acceptance_criterion}}
- [ ] AC-2: {{acceptance_criterion}}
- [ ] AC-3: {{acceptance_criterion}}

**Enablers:**

| ID | Enabler | Type | Description | SP Estimate | Blocks |
|---|---|---|---|---|---|
| ENABLER-02.01 | {{enabler_name}} | Infrastructure / Research / Tooling / Compliance | {{enabler_description}} | {{enabler_sp_estimate}} | Epic start |

---

### EPIC-03: {{epic_name}}

<!--
  Add additional epics as needed.
  Minimum 2 epics per planning package. Typical range: 3-7 epics.
-->

**Purpose:** {{epic_purpose}}
**Feature Area:** {{feature_area}}
**Components:** {{components}}
**Priority:** P0 / P1 / P2
**SP Estimate:** {{sp_estimate}} | **Confidence:** High / Medium / Low
**Depends On:** {{epic_dependencies}} (or "None")
**Can Start In Parallel With:** {{parallel_epics}} (or "None")

**Acceptance Criteria:**
- [ ] AC-1: {{acceptance_criterion}}
- [ ] AC-2: {{acceptance_criterion}}
- [ ] AC-3: {{acceptance_criterion}}

**Enablers:**

| ID | Enabler | Type | Description | SP Estimate | Blocks |
|---|---|---|---|---|---|
| — | — | — | No enablers identified | — | — |

---

## Decomposition Guidance

<!--
  Rules for when to split or merge work items.
  These rules apply during epic/story creation AND during detailed task breakdown.
-->

### When to Split an Epic

- Estimated SP > 50
- More than 12 stories
- Spans more than 3 architectural components (from design-spec.md)
- Cannot be independently validated (requires another epic to demo)
- Crosses more than 2 integration boundaries

### When to Split a Story

- SP > 8 (Fibonacci: 1, 2, 3, 5, 8, 13, 21)
- More than 5 acceptance criteria
- Touches more than 10 files (estimated)
- Requires more than 2 agent phases (e.g., both code + infrastructure)
- Contains both UI and API work that can be separated

### When to Merge Stories

- Two stories share > 80% of affected files
- Combined SP < 3
- One story is meaningless without the other

### Enabler vs Story

- **Enabler:** Produces no user-visible value; unblocks other work (infrastructure, research, tooling, compliance)
- **Story:** Produces user-visible value; can be demonstrated to stakeholders
- **Rule of thumb:** If you cannot demo it to a user, it is an enabler

---

## Estimation Notes

<!--
  Story Point scale: Fibonacci (1, 2, 3, 5, 8, 13, 21)
  Confidence ratings: High (+/-15%), Medium (+/-30%), Low (+/-50%)

  Estimation at shaping level is +/-50% accurate.
  Estimates are refined at each subsequent phase:
  - Requirements: +/-30%
  - Task breakdown: +/-15%
  - Actuals: exact (captured via /learning-loop)
-->

### SP Scale Reference

| SP | Complexity | Typical Scope | Example |
|---|---|---|---|
| 1 | Trivial | Config change, copy update | Update a template file |
| 2 | Simple | Single function, single test | Add a validation rule |
| 3 | Small | 2-3 functions, straightforward | CRUD endpoint |
| 5 | Medium | Multiple files, some complexity | Feature with business logic |
| 8 | Large | Cross-component, integration | New API with auth + validation |
| 13 | Complex | Major feature, multiple subsystems | New workflow engine |
| 21 | Very Complex | Full initiative, should split | Complete module rewrite |

### Confidence Scale

| Rating | Accuracy | When to Use |
|---|---|---|
| **High** | +/-15% | Similar work done before; well-understood domain |
| **Medium** | +/-30% | Some unknowns; partially familiar technology |
| **Low** | +/-50% | Significant unknowns; new technology or domain |

### Token Budget Estimates

<!--
  Optional at shaping level. Include if the team tracks token consumption.
  Formula: SP x ~20K tokens/SP (conservative: x 1.3)
-->

| Epic | SP Estimate | Token Budget (Normal) | Token Budget (Conservative) |
|---|---|---|---|
| EPIC-01 | {{sp}} | {{sp}} x 20K = {{tokens}}K | {{sp}} x 26K = {{tokens}}K |
| EPIC-02 | {{sp}} | {{sp}} x 20K = {{tokens}}K | {{sp}} x 26K = {{tokens}}K |
| EPIC-03 | {{sp}} | {{sp}} x 20K = {{tokens}}K | {{sp}} x 26K = {{tokens}}K |
| **Total** | **{{total_sp}}** | **{{total_tokens}}K** | **{{total_conservative}}K** |

---

## Delivery Roadmap

<!--
  Sequence epics based on dependencies and priority.
  Show which epics can run in parallel.
  This becomes the input for sprint planning (/sprint skill).
-->

### Dependency Graph

```
EPIC-01 (foundation) — Spec: {{spec_slug_01}}
  ├─ ENABLER-01.01: {{enabler_description}}
  └─ [AC-1, AC-2, AC-3 delivered as requirements in /requirements phase]
       ↓
EPIC-02 (core features) [depends on EPIC-01 design complete] — Spec: {{spec_slug_02}}
  ├─ ENABLER-02.01: {{enabler_description}}
  └─ [can start /requirements in parallel with EPIC-03 if independent scope]
      ↕ parallel
EPIC-03 (configuration) [depends on EPIC-01 requirements complete] — Spec: {{spec_slug_02}}
       ↓
EPIC-04 (integration) [depends on EPIC-01 + EPIC-02 validated] — Spec: {{spec_slug_03}}
```

### Delivery Waves

<!--
  Group epics into delivery waves.
  Wave N+1 MUST NOT start until all Wave N epics are completed.
  Within a wave, epics can run in parallel if they have no inter-dependencies.
-->

| Wave | Epics | Total SP | Dependencies | Duration Estimate |
|---|---|---|---|---|
| **Wave 1** | EPIC-01 | {{sp}} | None (foundation) | {{duration}} |
| **Wave 2** | EPIC-02 | {{sp}} | Wave 1 complete | {{duration}} |
| **Wave 3** | EPIC-03 | {{sp}} | Waves 1 + 2 complete | {{duration}} |
| **Total** | — | **{{total_sp}}** | — | **{{total_duration}}** |

### Parallelization Opportunities

<!--
  Identify tasks/stories that can start early (before their wave officially begins)
  because they have no actual dependency on prior wave deliverables.
-->

| Item | Official Wave | Can Start After | Rationale |
|---|---|---|---|
| {{item}} | Wave {{n}} | {{earlier_dependency}} | {{rationale}} |

### Milestone Schedule

| Milestone | Target Date | Deliverable | Success Criteria |
|---|---|---|---|
| M1: Foundation Complete | {{date}} | EPIC-01 validated | All AC pass |
| M2: Core Features Complete | {{date}} | EPIC-02 validated | All AC pass |
| M3: Integration Complete | {{date}} | EPIC-03 validated | All AC pass |
| M4: Full Validation | {{date}} | All epics validated | E2E tests pass |

---

## Estimation Summary

<!--
  Story-level decomposition is NOT done at shaping. SP here reflects epic-level estimates.
  Stories emerge during /requirements for each spec.
-->

| Epic | Enablers | Epic SP | Enabler SP | Total SP | Confidence | Spec |
|---|---|---|---|---|---|---|
| EPIC-01 | {{enabler_count}} | {{epic_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low | {{spec_slug_01}} |
| EPIC-02 | {{enabler_count}} | {{epic_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low | {{spec_slug_02}} |
| EPIC-03 | {{enabler_count}} | {{epic_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low | {{spec_slug_02}} |
| **Total** | **{{total_enablers}}** | **{{total_epic_sp}}** | **{{total_enabler_sp}}** | **{{grand_total_sp}}** | **{{overall_confidence}}** | — |

**Token budget estimate:** {{grand_total_sp}} SP × ~20K tokens/SP = ~{{token_estimate}}K tokens
**Conservative estimate:** {{grand_total_sp}} SP × ~26K tokens/SP = ~{{conservative_estimate}}K tokens

> **FIRST CUT — NOT FINAL.** These are shaping-level estimates (±50%). Refined during /requirements (±30%) and task breakdown (±15%).

---

## Risk Register

<!--
  Implementation risks for this initiative.
  Technical risks: architecture unknowns, technology bets, integration complexity.
  Delivery risks: estimation confidence, dependency chains, scope creep, team capacity.
  Process risks: governance gaps, approval bottlenecks, tooling readiness.

  Each risk MUST have: name, description, root cause, probability, impact, mitigation strategies, owner.
  Probability and Impact: High / Medium / Low
  Severity = Probability × Impact (High×High = Critical, High×Medium or Medium×High = High, etc.)
-->

| Risk ID | Risk Name | Description | Root Cause | Probability | Impact | Severity | Mitigation Strategies | Owner |
|---|---|---|---|---|---|---|---|---|
| RISK-001 | Low-confidence estimates | SP estimates at shaping level carry ±50% error margin; waves may run longer than planned | Insufficient detail at shaping stage; architectural unknowns not yet spiked | High | Medium | High | (1) Build 20% buffer into wave durations; (2) Spike high-uncertainty areas during Wave 0 enablers; (3) Refine estimates after requirements for each spec | Soren |
| RISK-002 | Cross-epic dependency blocking | Downstream epics cannot start if upstream epic is delayed or descoped | Tight dependency chain with insufficient parallelization planning | Medium | High | High | (1) Identify parallel-start opportunities per epic; (2) Design upstream epics with clear API contracts early; (3) Maintain impact-backlog.md for cross-epic blockers | Soren |
| RISK-003 | Enabler delays block feature work | Infrastructure or research enablers not completed before feature epics start | Enablers deprioritized in sprint planning; technical complexity underestimated | Medium | Medium | Medium | (1) Start enablers at Wave start, not mid-wave; (2) Mark enablers P0 in sprint backlog; (3) Spike enablers during shaping if high uncertainty | Paulo |
| RISK-004 | Scope creep during requirements | Functional requirements expand significantly beyond shaping AC during /requirements | Stakeholders surface new needs; under-specified AC at shaping level | Medium | Medium | Medium | (1) Lock shaping AC before starting /requirements for each spec; (2) Require PDR for any scope addition; (3) Log additions to impact-backlog.md with priority | Zoya |
| RISK-005 | {{risk_name}} | {{risk_description}} | {{root_cause}} | High / Medium / Low | High / Medium / Low | Critical / High / Medium / Low | (1) {{mitigation_1}}; (2) {{mitigation_2}} | {{owner}} |

### Risk Summary

| Severity | Count | Risks |
|---|---|---|
| **Critical** | 0 | — |
| **High** | 2 | RISK-001, RISK-002 |
| **Medium** | 2 | RISK-003, RISK-004 |
| **Low** | 0 | — |

**Overall Risk Level:** Medium — address High risks before Wave 2 begins.

---

## Spec Creation Plan

<!--
  Maps epics to spec folders created via /new-spec.
  Each spec groups one or more related epics of comparable size.
  Target: specs of roughly equal SP to balance parallel delivery.
  Each spec's .meta.json will include shaping_source referencing this package.

  Rework cycles: estimated number of requirements-design-test-implement loops.
  Low (1 cycle): well-understood, familiar technology, clear AC.
  Medium (2 cycles): some unknowns, integration complexity, new patterns.
  High (3+ cycles): significant unknowns, new technology, cross-system integration.
-->

| Spec Slug | Epics Included | Total SP | Token Budget (Normal) | Token Budget (Conservative) | Est. Rework Cycles | Priority | Depends On | Can Start In Parallel With |
|---|---|---|---|---|---|---|---|---|
| {{spec_slug_01}} | EPIC-01 | {{sp}} | {{sp}}×20K = {{tokens}}K | {{sp}}×26K = {{tokens}}K | Low (1) | P0 | — | — |
| {{spec_slug_02}} | EPIC-02, EPIC-03 | {{sp}} | {{sp}}×20K = {{tokens}}K | {{sp}}×26K = {{tokens}}K | Medium (2) | P0 | {{spec_slug_01}} design complete | {{spec_slug_03}} (after {{spec_slug_01}} foundation) |
| {{spec_slug_03}} | EPIC-04 | {{sp}} | {{sp}}×20K = {{tokens}}K | {{sp}}×26K = {{tokens}}K | High (3) | P1 | {{spec_slug_01}} requirements complete | {{spec_slug_02}} |

### Spec Creation Sequence & Next Steps

After planning-package.md is approved:

1. Run `/new-spec {{spec_slug_01}}` for EPIC-01 — start `/requirements` immediately (foundation, no dependencies)
2. Run `/new-spec {{spec_slug_02}}` for EPIC-02 + EPIC-03 — start `/requirements` after `{{spec_slug_01}}` design is approved
3. Run `/new-spec {{spec_slug_03}}` for EPIC-04 — start `/requirements` in parallel with `{{spec_slug_02}}` (independent scope)
4. Each spec's `.meta.json` will include `shaping_source: "Shaping-{{initiative_name}}"`
5. Begin `/requirements` for Wave 1 specs immediately
6. Update shaping `status.yaml` — `planning-package.status: "completed"`
7. Update shaping `status.yaml` — `specs_created: [list of created spec slugs]`
8. Track planned vs actual SP/tokens using `/learning-loop` after each spec completes

---

## Shaping Gate 2 Checklist

<!--
  This is the second and final shaping checkpoint (per REQ-F-012).
  Soren validates these criteria before transitioning to spec creation.
-->

- [ ] All epics have clear purpose statements
- [ ] All epics have 3+ acceptance criteria (plain language, not EARS yet)
- [ ] All epics have SP estimates with confidence ratings (Fibonacci)
- [ ] No epic exceeds 50 SP (split if needed)
- [ ] All enablers identified with type, SP, and what they block
- [ ] Delivery roadmap sequenced with explicit dependencies between epics
- [ ] Parallelization opportunities identified per epic
- [ ] Token budget calculated (normal + conservative per spec)
- [ ] Spec creation plan maps every epic to a spec slug with SP + rework cycles
- [ ] Risk register covers implementation AND delivery risks with root cause and owner
- [ ] At least 3 risks documented (no empty or placeholder risk rows)
- [ ] Estimation disclaimer present ("FIRST CUT" + "NOT FINAL")
- [ ] All open questions from prior steps resolved or have owners

---

## Backlog Tiers

<!--
  Classify stories by readiness for spec creation.
  Adapted from DDE backlog tiers.
-->

| Tier | Definition | Stories |
|---|---|---|
| **Ready** | Well-understood, sized, no blockers — can start spec immediately | {{story_ids}} |
| **Needs Spec** | Understood but requires detailed requirements before starting | {{story_ids}} |
| **Needs Shaping** | Still vague — requires further discovery before spec creation | {{story_ids}} |
| **Icebox** | Deprioritized — may revisit in future planning cycle | {{story_ids}} |

---

## Self-Evaluation

<!--
  Appended by Soren on completion. Do not fill in the template.
  Contains: key decisions made during authoring, assumptions with rationale,
  open questions remaining. User reviews before proceeding.
  TRACE: REQ-F-032
-->

---

## Next Steps

After planning-package.md is approved:

1. Run `/new-spec {{spec_slug_01}}` for EPIC-01 — start `/requirements` immediately (no dependencies)
2. Run `/new-spec {{spec_slug_02}}` for EPIC-02 — start `/requirements` after `{{spec_slug_01}}` design complete
3. Run `/new-spec {{spec_slug_03}}` for EPIC-03 — start `/requirements` in parallel with `{{spec_slug_02}}` if independent
4. Each spec's `.meta.json` will include `shaping_source: "Shaping-{{initiative_name}}"`
5. Begin `/requirements` for Wave 1 specs
6. Update shaping `status.yaml` — `planning-package.status: "completed"`
7. Update shaping `status.yaml` — `specs_created: [list of created spec slugs]`
8. Track planned vs actual SP/tokens using estimation data and `/learning-loop` after each spec completes

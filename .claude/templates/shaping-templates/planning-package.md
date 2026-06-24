---
template: planning-package
version: 1.0
owner: Soren (Delivery Owner)
phase: shaping
trace: REQ-F-008, REQ-F-011, TASK-017
description: >
  Planning package template for the shaping phase. Consolidates epic
  decomposition, user story proposals, enablers, estimation notes, and
  delivery roadmap. This is the final shaping deliverable — it provides
  the bridge from "what and why" (shaping) to "how we build" (specs).
  Consumed by /new-spec to create individual spec folders per epic.
placeholders:
  - "{{initiative_name}}"
  - "{{date}}"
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

# Planning Package: {{initiative_name}}

**Date:** {{date}}
**Author:** {{author}}
**Status:** Draft
**Shaping Mode:** {{shaping_mode}}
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

### EPIC-01: {{epic_name}}

**Purpose:** {{epic_purpose}}
**Feature Area:** {{feature_area}} (from functional-spec.md)
**Components:** {{components}} (from design-spec.md)
**Priority:** P0 / P1 / P2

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

**Proposed User Stories:**

| ID | Story | Description | SP Estimate | Confidence | Feature Ref |
|---|---|---|---|---|---|
| STORY-01.01 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-001 |
| STORY-01.02 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-002 |
| STORY-01.03 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-003 |

**Enablers:**

| ID | Enabler | Type | Description | SP Estimate | Blocks |
|---|---|---|---|---|---|
| ENABLER-01.01 | {{enabler_name}} | Infrastructure / Research / Tooling | {{enabler_description}} | {{enabler_sp_estimate}} | STORY-01.01 |

---

### EPIC-02: {{epic_name}}

**Purpose:** {{epic_purpose}}
**Feature Area:** {{feature_area}}
**Components:** {{components}}
**Priority:** P0 / P1 / P2

**Acceptance Criteria:**
- [ ] AC-1: {{acceptance_criterion}}
- [ ] AC-2: {{acceptance_criterion}}
- [ ] AC-3: {{acceptance_criterion}}

**Proposed User Stories:**

| ID | Story | Description | SP Estimate | Confidence | Feature Ref |
|---|---|---|---|---|---|
| STORY-02.01 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-004 |
| STORY-02.02 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-005 |

**Enablers:**

| ID | Enabler | Type | Description | SP Estimate | Blocks |
|---|---|---|---|---|---|
| ENABLER-02.01 | {{enabler_name}} | Infrastructure / Research / Tooling | {{enabler_description}} | {{enabler_sp_estimate}} | STORY-02.01 |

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

**Acceptance Criteria:**
- [ ] AC-1: {{acceptance_criterion}}
- [ ] AC-2: {{acceptance_criterion}}
- [ ] AC-3: {{acceptance_criterion}}

**Proposed User Stories:**

| ID | Story | Description | SP Estimate | Confidence | Feature Ref |
|---|---|---|---|---|---|
| STORY-03.01 | {{story_title}} | {{story_description}} | {{story_sp_estimate}} | High / Medium / Low | F-006 |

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
  Confidence ratings: High (±15%), Medium (±30%), Low (±50%)

  Estimation at shaping level is ±50% accurate.
  Estimates are refined at each subsequent phase:
  - Requirements: ±30%
  - Task breakdown: ±15%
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
| **High** | ±15% | Similar work done before; well-understood domain |
| **Medium** | ±30% | Some unknowns; partially familiar technology |
| **Low** | ±50% | Significant unknowns; new technology or domain |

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
EPIC-01 (foundation)
  ├─ ENABLER-01.01: {{enabler_description}}
  ├─ STORY-01.01: {{story_title}}
  └─ STORY-01.02: {{story_title}}
       ↓
EPIC-02 (core features) [depends on EPIC-01]
  ├─ STORY-02.01: {{story_title}}
  └─ STORY-02.02: {{story_title}}
       ↓
EPIC-03 (integration) [depends on EPIC-01 + EPIC-02]
  └─ STORY-03.01: {{story_title}}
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

| Epic | Stories | Enablers | Story SP | Enabler SP | Total SP | Confidence |
|---|---|---|---|---|---|---|
| EPIC-01 | {{story_count}} | {{enabler_count}} | {{story_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low |
| EPIC-02 | {{story_count}} | {{enabler_count}} | {{story_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low |
| EPIC-03 | {{story_count}} | {{enabler_count}} | {{story_sp}} | {{enabler_sp}} | {{total_sp}} | High / Medium / Low |
| **Total** | **{{total_stories}}** | **{{total_enablers}}** | **{{total_story_sp}}** | **{{total_enabler_sp}}** | **{{grand_total_sp}}** | **{{overall_confidence}}** |

**Token budget estimate:** {{grand_total_sp}} SP x ~20K tokens/SP = ~{{token_estimate}}K tokens
**Conservative estimate:** {{grand_total_sp}} SP x ~26K tokens/SP = ~{{conservative_estimate}}K tokens

---

## Risk Assessment

<!--
  Delivery risks specific to the planning and execution phases.
  Technical risks are in design-spec.md. These are delivery/process risks.
-->

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Low-confidence estimates prove inaccurate | Medium | High | Build 20% buffer into wave durations; refine during requirements |
| Cross-epic dependencies cause blocking | Low | High | Identify parallel start opportunities; buffer between waves |
| Enabler delays block story work | Medium | Medium | Prioritize enablers at wave start; spike early |
| Scope creep during requirements refinement | Medium | Medium | Lock shaping AC before starting requirements; CDR for scope changes |

---

## Spec Creation Plan

<!--
  Maps each epic to a spec folder that will be created via /new-spec.
  Each spec's .meta.json will include shaping_source referencing this package.
-->

| Epic | Spec Slug | Mode | Priority | Depends On | shaping_source |
|---|---|---|---|---|---|
| EPIC-01 | {{spec_slug}} | myarchitecture | P0 | — | Shaping-{{initiative_name}} |
| EPIC-02 | {{spec_slug}} | myarchitecture | P0 | {{spec_slug_01}} | Shaping-{{initiative_name}} |
| EPIC-03 | {{spec_slug}} | myarchitecture | P1 | {{spec_slug_01}}, {{spec_slug_02}} | Shaping-{{initiative_name}} |

### Spec Creation Sequence

1. Create `spec/{{spec_slug_01}}` (EPIC-01) — start requirements immediately
2. Create `spec/{{spec_slug_02}}` (EPIC-02) — start requirements after EPIC-01 design complete
3. Create `spec/{{spec_slug_03}}` (EPIC-03) — start after EPIC-01 + EPIC-02 requirements complete

---

## Shaping Gate 2 Checklist

<!--
  This is the second and final shaping checkpoint (per REQ-F-012).
  Soren validates these criteria before transitioning to spec creation.
-->

- [ ] All epics have clear purpose statements
- [ ] All epics have 3+ acceptance criteria
- [ ] All stories are sized (Fibonacci SP)
- [ ] All enablers are identified with type and blocks
- [ ] Delivery roadmap is sequenced with dependencies
- [ ] Estimation summary is complete with confidence ratings
- [ ] No epic exceeds 50 SP (split if needed)
- [ ] No story exceeds 8 SP (split if needed)
- [ ] Token budget is calculated (normal + conservative)
- [ ] Spec creation plan maps every epic to a spec slug
- [ ] Risk assessment covers delivery risks
- [ ] All open questions from product-brief.md are resolved or have owners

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

## Next Steps

After planning-package.md is approved:
1. Run `/new-spec` for each epic in the Spec Creation Plan
2. Each spec's `.meta.json` will include `shaping_source: "Shaping-{{initiative_name}}"`
3. Begin `/requirements` for Wave 1 epics
4. Update shaping `status.yaml` — `planning-package.status: "completed"`
5. Update shaping `status.yaml` — `specs_created: [list of created spec slugs]`
6. Track planned vs actual using estimation data and `/learning-loop`

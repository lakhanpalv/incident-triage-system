---
template: product-brief
version: 2.0
owner: Zoya (Product Manager)
phase: shaping
trace: REQ-F-005, REQ-F-008, REQ-F-011, TASK-014
description: >
  Product brief template for the shaping phase. Captures vision, problem
  statement, target users, goals, constraints, and stakeholder analysis.
  Used by Zoya as the first deliverable in both Full ADA and Light ADA modes.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{vision_statement}}"
  - "{{problem_description}}"
  - "{{problem_audience}}"
  - "{{problem_urgency}}"
  - "{{persona_name}}"
  - "{{persona_description}}"
  - "{{persona_key_need}}"
  - "{{goal_name}}"
  - "{{goal_metric}}"
  - "{{goal_target}}"
  - "{{non_goal}}"
  - "{{constraint}}"
  - "{{success_criterion}}"
  - "{{open_question}}"
  - "{{stakeholder_name}}"
  - "{{stakeholder_role}}"
  - "{{stakeholder_interest}}"
  - "{{stakeholder_influence}}"
  - "{{stakeholder_impact}}"
---

<!-- TRACE: REQ-F-005, REQ-F-011, TASK-014, TC-050 -->

# Product Brief: {{initiative_name}}

**Date:** {{date}}
**Author:** {{author}}
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}

---

## Vision

<!--
  One paragraph describing the aspirational end-state this initiative creates.
  Focus on the "what world are we creating?" question.
  Keep it concise (2-4 sentences) and inspiring yet grounded.
-->

{{vision_statement}}

---

## Problem Statement

<!--
  Describe the specific problem this initiative solves.
  Answer three questions: What? For whom? Why now?
  Be concrete — avoid vague descriptions of "pain points."
-->

### What Problem Are We Solving?

{{problem_description}}

### Who Experiences This Problem?

{{problem_audience}}

### Why Is This Problem Worth Solving Now?

{{problem_urgency}}

---

## Target Users

<!--
  Identify the primary user personas who will benefit from this initiative.
  Each persona should have a clear description and key need.
  During the requirements phase, Nora will expand these into full persona profiles.
-->

| Persona | Description | Key Need |
|---|---|---|
| {{persona_name}} | {{persona_description}} | {{persona_key_need}} |
| {{persona_name}} | {{persona_description}} | {{persona_key_need}} |
| {{persona_name}} | {{persona_description}} | {{persona_key_need}} |

### User Pain Points

<!--
  List the top 3-5 pain points experienced by the target users.
  These should be observable, not assumed.
-->

1. **{{pain_point_title}}:** {{pain_point_description}}
2. **{{pain_point_title}}:** {{pain_point_description}}
3. **{{pain_point_title}}:** {{pain_point_description}}

---

## Goals

<!--
  Define measurable outcomes for this initiative.
  Each goal must have a metric and a target value.
  Goals at the shaping level are intentionally higher-level than EARS requirements.
  They will be refined into specific FR/NFR during the requirements phase.
-->

| Goal | Metric | Target | Timeframe |
|---|---|---|---|
| {{goal_name}} | {{goal_metric}} | {{goal_target}} | {{goal_timeframe}} |
| {{goal_name}} | {{goal_metric}} | {{goal_target}} | {{goal_timeframe}} |
| {{goal_name}} | {{goal_metric}} | {{goal_target}} | {{goal_timeframe}} |

### Goal Prioritization

<!--
  Rank goals by priority (P0 = must-have, P1 = should-have, P2 = nice-to-have).
  P0 goals define the MVP scope.
-->

| Priority | Goals |
|---|---|
| **P0 (Must-Have)** | {{p0_goals}} |
| **P1 (Should-Have)** | {{p1_goals}} |
| **P2 (Nice-to-Have)** | {{p2_goals}} |

---

## Non-Goals

<!--
  Explicitly state what is OUT OF SCOPE for this initiative.
  Non-goals prevent scope creep and clarify boundaries.
  Each non-goal should explain WHY it is excluded.
-->

| Non-Goal | Rationale |
|---|---|
| {{non_goal}} | {{non_goal_rationale}} |
| {{non_goal}} | {{non_goal_rationale}} |
| {{non_goal}} | {{non_goal_rationale}} |

---

## Constraints

<!--
  List constraints that limit design and implementation choices.
  Categories: Budget, Timeline, Technology, Regulatory, Organizational.
-->

| Category | Constraint | Impact |
|---|---|---|
| **Budget** | {{constraint}} | {{impact}} |
| **Timeline** | {{constraint}} | {{impact}} |
| **Technology** | {{constraint}} | {{impact}} |
| **Regulatory** | {{constraint}} | {{impact}} |
| **Organizational** | {{constraint}} | {{impact}} |

---

## Stakeholder Analysis

<!--
  Identify all stakeholders with interest in or influence over this initiative.
  Use the Influence/Impact grid to classify stakeholder engagement strategy.
-->

### Stakeholder Registry

| ID | Stakeholder | Role | Interest | Influence | Impact |
|---|---|---|---|---|---|
| STK-01 | {{stakeholder_name}} | {{stakeholder_role}} | {{stakeholder_interest}} | High / Medium / Low | Critical / High / Medium / Low |
| STK-02 | {{stakeholder_name}} | {{stakeholder_role}} | {{stakeholder_interest}} | High / Medium / Low | Critical / High / Medium / Low |
| STK-03 | {{stakeholder_name}} | {{stakeholder_role}} | {{stakeholder_interest}} | High / Medium / Low | Critical / High / Medium / Low |

### Influence/Impact Grid

```
                High Influence
                     |
    Manage Closely   |   Keep Satisfied
    (High Inf,       |   (High Inf,
     High Impact)    |    Low Impact)
                     |
  -------------------+-------------------
                     |
    Keep Informed    |   Monitor
    (Low Inf,        |   (Low Inf,
     High Impact)    |    Low Impact)
                     |
                Low Influence
```

### Engagement Strategy

| Stakeholder | Quadrant | Strategy | Frequency |
|---|---|---|---|
| {{stakeholder_name}} | Manage Closely | {{strategy}} | {{frequency}} |
| {{stakeholder_name}} | Keep Satisfied | {{strategy}} | {{frequency}} |
| {{stakeholder_name}} | Keep Informed | {{strategy}} | {{frequency}} |

---

## Success Criteria

<!--
  How will we know this initiative has succeeded?
  Criteria should be measurable and time-bound.
  These feed into the validation phase of each derived spec.
-->

1. [ ] {{success_criterion}}
2. [ ] {{success_criterion}}
3. [ ] {{success_criterion}}
4. [ ] {{success_criterion}}

---

## Open Questions

<!--
  Unresolved decisions that affect scope, design, or priority.
  Each question should identify: who can answer it, and what is blocked until answered.
-->

| # | Question | Owner | Blocks | Status |
|---|---|---|---|---|
| 1 | {{open_question}} | {{owner}} | {{what_it_blocks}} | Open / Resolved |
| 2 | {{open_question}} | {{owner}} | {{what_it_blocks}} | Open / Resolved |
| 3 | {{open_question}} | {{owner}} | {{what_it_blocks}} | Open / Resolved |

---

## Appendix: Competitive Landscape

<!--
  Optional. Include if competitors exist for this initiative.
  Helps inform differentiation strategy during functional spec.
-->

| Competitor | Strengths | Weaknesses | Our Differentiation |
|---|---|---|---|
| {{competitor}} | {{strengths}} | {{weaknesses}} | {{differentiation}} |
| {{competitor}} | {{strengths}} | {{weaknesses}} | {{differentiation}} |

---

## Self-Evaluation

<!--
  Appended by Zoya on completion. Do not fill in the template.
  Contains: key decisions made during authoring, assumptions with rationale,
  open questions remaining. User reviews before proceeding.
  TRACE: REQ-F-032
-->

---

## Next Steps

After product-brief.md is approved:
1. Proceed to `functional-spec.md` (Zoya leads, Nora co-authors UX sections)
2. Update `status.yaml` — `product-brief.status: "completed"`
3. If Full ADA mode: Paulo begins `design-spec.md` in parallel

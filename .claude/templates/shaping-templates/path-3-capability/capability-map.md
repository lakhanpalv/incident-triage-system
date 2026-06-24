---
template: capability-map
version: 1.0
owner: Paulo (Solutions Architect)
phase: shaping
trace: REQ-F-010, REQ-F-011, TASK-016
description: >
  Capability map template for Path 3 (Capability Driven) shaping. Establishes
  a conceptual capability decomposition using an L0/L1/L2 hierarchy before any
  product or functional work begins. Captures current state assessment, target
  state definition, and gap analysis to drive investment decisions. Paulo leads
  this document with no co-agents.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{strategic_goal}}"
  - "{{required_capabilities}}"
  - "{{current_gap}}"
  - "{{l0_area}}"
  - "{{l1_capability}}"
  - "{{l2_component}}"
  - "{{capability_description}}"
  - "{{classification}}"
  - "{{maturity_level}}"
  - "{{supporting_systems}}"
  - "{{pain_points}}"
  - "{{current_owner}}"
  - "{{target_maturity}}"
  - "{{required_changes}}"
  - "{{technology_implications}}"
  - "{{estimated_timeline}}"
  - "{{gap_size}}"
  - "{{effort_to_close}}"
  - "{{business_impact}}"
  - "{{priority}}"
  - "{{current_technology}}"
  - "{{proposed_technology}}"
  - "{{migration_complexity}}"
  - "{{theme_name}}"
  - "{{capabilities_included}}"
  - "{{total_gap}}"
  - "{{strategic_rationale}}"
  - "{{estimated_sp_range}}"
---

<!-- TRACE: REQ-F-010, REQ-F-011, TASK-016, TC-017 -->

# Capability Map: {{initiative_name}}

**Date:** {{date}}
**Author:** Paulo (Solutions Architect)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}

---

## Strategic Context

<!--
  Describe the business strategy this capability map supports.
  What organizational goals are driving the need for new or improved capabilities?
  This section grounds the entire capability decomposition in business value —
  without it, the hierarchy becomes an academic exercise.

  Key questions to answer:
  - What is the organization trying to achieve in the next 12-24 months?
  - Which strategic goals depend on capabilities we do not yet have (or have inadequately)?
  - What external forces (market, regulation, competition) are accelerating the need?
-->

{{strategic_context_description}}

### Strategy-to-Capability Alignment

<!--
  Map each strategic goal to the capabilities it requires and the current gap.
  This table is the "why" behind every capability in the hierarchy below.
  If a capability cannot be traced to a strategic goal, question whether it belongs here.
-->

| Strategic Goal | Required Capabilities | Current Gap |
|---|---|---|
| {{strategic_goal}} | {{required_capabilities}} | {{current_gap}} |
| {{strategic_goal}} | {{required_capabilities}} | {{current_gap}} |
| {{strategic_goal}} | {{required_capabilities}} | {{current_gap}} |

---

## Capability Hierarchy

<!--
  Three-level decomposition of business capabilities.

  Levels:
  - L0 (Business Area): Top-level business domains. These are stable and rarely change.
    Examples: Customer Management, Product Development, Operations, Finance.
  - L1 (Business Capability): Specific capabilities within each L0 area. These describe
    WHAT the business does, not HOW it does it. L1 is the primary unit of assessment.
    Examples: Customer Onboarding, Order Fulfillment, Inventory Tracking.
  - L2 (Capability Component): Detailed sub-capabilities that can be individually assessed,
    invested in, and improved. L2 is where technology mapping happens.
    Examples: Identity Verification, Payment Processing, Stock Level Monitoring.

  Classification:
  - Core: Differentiating capabilities that provide competitive advantage. Invest heavily.
  - Supporting: Necessary but not differentiating. Optimize for efficiency.
  - Generic: Commodity capabilities. Buy or outsource where possible.

  Guidance: Start with L0/L1. Only decompose to L2 for capabilities in scope for this
  initiative. Not every L1 needs L2 detail — focus on areas with gaps.
-->

| L0 (Business Area) | L1 (Business Capability) | L2 (Capability Component) | Description | Classification |
|---|---|---|---|---|
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |
| {{l0_area}} | {{l1_capability}} | {{l2_component}} | {{capability_description}} | Core / Supporting / Generic |

### Hierarchy Visualization

<!--
  Text-based tree showing the L0 / L1 / L2 structure.
  Update this to match the table above.
-->

```
{{l0_area}}
├── {{l1_capability}}
│   ├── {{l2_component}}
│   └── {{l2_component}}
├── {{l1_capability}}
│   ├── {{l2_component}}
│   └── {{l2_component}}
{{l0_area}}
├── {{l1_capability}}
│   ├── {{l2_component}}
│   └── {{l2_component}}
```

---

## Current State Assessment

<!--
  Assess each L1 capability against a 5-level maturity model.
  Only assess capabilities that are in scope for this initiative — not the entire enterprise.

  Maturity Scale:
  1 - Ad Hoc:       No formal process. Outcomes depend on individual effort.
  2 - Repeatable:   Basic processes exist but are inconsistently applied.
  3 - Defined:      Standardized processes are documented and followed.
  4 - Managed:      Processes are measured, monitored, and controlled.
  5 - Optimizing:   Continuous improvement driven by quantitative feedback.

  Be honest in assessment. Inflated maturity scores produce misleading gap analysis.
  When uncertain, assess conservatively and note the uncertainty.
-->

| L1 Capability | Maturity (1-5) | Supporting Systems | Known Pain Points | Current Owner | Notes |
|---|---|---|---|---|---|
| {{l1_capability}} | {{maturity_level}} | {{supporting_systems}} | {{pain_points}} | {{current_owner}} | {{notes}} |
| {{l1_capability}} | {{maturity_level}} | {{supporting_systems}} | {{pain_points}} | {{current_owner}} | {{notes}} |
| {{l1_capability}} | {{maturity_level}} | {{supporting_systems}} | {{pain_points}} | {{current_owner}} | {{notes}} |
| {{l1_capability}} | {{maturity_level}} | {{supporting_systems}} | {{pain_points}} | {{current_owner}} | {{notes}} |

### Maturity Visualization

<!--
  Quick visual reference for the current maturity landscape.
  Replace the bars below with the actual assessed capabilities.
-->

```
Capability               1    2    3    4    5
                         Ad   Rep  Def  Mgd  Opt
{{l1_capability}}        [===========           ]  (3)
{{l1_capability}}        [=======               ]  (2)
{{l1_capability}}        [==================    ]  (4)
{{l1_capability}}        [====                  ]  (1)
```

---

## Target State Definition

<!--
  Define the desired future maturity for each L1 capability.
  Not every capability needs to reach Level 5 — target the maturity level
  that is sufficient for the strategic goals identified above.

  Prioritization guidance:
  - Core capabilities with large gaps: highest priority
  - Supporting capabilities: target Level 3 (Defined) as sufficient
  - Generic capabilities: consider outsourcing before investing in maturity
-->

| L1 Capability | Current Maturity | Target Maturity | Required Changes | Technology Implications | Estimated Timeline |
|---|---|---|---|---|---|
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | {{required_changes}} | {{technology_implications}} | {{estimated_timeline}} |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | {{required_changes}} | {{technology_implications}} | {{estimated_timeline}} |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | {{required_changes}} | {{technology_implications}} | {{estimated_timeline}} |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | {{required_changes}} | {{technology_implications}} | {{estimated_timeline}} |

### Prioritization Rationale

<!--
  Explain why certain capabilities are prioritized higher than others.
  Reference strategic goals from the Strategy-to-Capability Alignment table.
-->

1. **{{l1_capability}}** — {{prioritization_reason}}
2. **{{l1_capability}}** — {{prioritization_reason}}
3. **{{l1_capability}}** — {{prioritization_reason}}

---

## Gap Analysis Matrix

<!--
  The core analytical output of this document.
  Combines current state, target state, and business context into a prioritized view.

  Gap Size:
  - Small:  1 maturity level difference, no technology change required
  - Medium: 2 maturity levels, or 1 level with significant technology change
  - Large:  3+ maturity levels, or requires new technology + process change

  Priority is determined by the combination of Business Impact and Effort to Close,
  using the quadrant model below.
-->

| Capability (L1) | Current Maturity | Target Maturity | Gap Size | Effort to Close | Business Impact | Priority |
|---|---|---|---|---|---|---|
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | Small / Medium / Large | Low / Medium / High | Low / Medium / High | P0 / P1 / P2 |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | Small / Medium / Large | Low / Medium / High | Low / Medium / High | P0 / P1 / P2 |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | Small / Medium / Large | Low / Medium / High | Low / Medium / High | P0 / P1 / P2 |
| {{l1_capability}} | {{maturity_level}} | {{target_maturity}} | Small / Medium / Large | Low / Medium / High | Low / Medium / High | P0 / P1 / P2 |

### Gap Prioritization Quadrant

<!--
  Plot capabilities on the Impact vs Effort grid.
  Capabilities in the top-left quadrant (High Impact, Low Effort) are quick wins.
  Capabilities in the top-right (High Impact, High Effort) are strategic investments.
  Bottom-left (Low Impact, Low Effort) are fill-ins for slack time.
  Bottom-right (Low Impact, High Effort) should be deprioritized or dropped.
-->

```
              High Business Impact
                      |
  QUICK WINS          |    STRATEGIC INVESTMENTS
  (High Impact,       |    (High Impact,
   Low Effort)        |     High Effort)
  {{l1_capability}}   |    {{l1_capability}}
                      |
  ────────────────────+────────────────────
                      |
  FILL-INS            |    DEPRIORITIZE
  (Low Impact,        |    (Low Impact,
   Low Effort)        |     High Effort)
  {{l1_capability}}   |    {{l1_capability}}
                      |
              Low Business Impact
```

---

## Capability Dependencies

<!--
  Document prerequisite relationships between capabilities.
  A capability dependency means one capability must reach its target maturity
  before another can be effectively improved.

  This is critical for sequencing investment themes and sprint planning.
  Circular dependencies should be flagged and resolved.
-->

### Dependency Map

```
{{l1_capability}} ──→ {{l1_capability}} ──→ {{l1_capability}}
                                        └──→ {{l1_capability}}

{{l1_capability}} ──→ {{l1_capability}}
```

### Dependency Table

| Capability | Depends On | Dependency Type | Notes |
|---|---|---|---|
| {{l1_capability}} | {{l1_capability}} | Hard (blocks) / Soft (enhances) | {{notes}} |
| {{l1_capability}} | {{l1_capability}} | Hard (blocks) / Soft (enhances) | {{notes}} |
| {{l1_capability}} | {{l1_capability}} | Hard (blocks) / Soft (enhances) | {{notes}} |

### Foundation Capabilities

<!--
  Capabilities with no upstream dependencies that must be built first.
  These form the foundation layer of the investment roadmap.
-->

- {{l1_capability}} — {{reason_it_is_foundational}}
- {{l1_capability}} — {{reason_it_is_foundational}}

---

## Technology Mapping

<!--
  Map capabilities to the technologies that support them.
  This section bridges the capability view (what the business needs)
  to the technology view (what systems deliver it).

  Migration Complexity:
  - Low:    Configuration change, no code, no data migration
  - Medium: New integration or moderate code change, limited data migration
  - High:   Platform replacement, significant data migration, retraining required
-->

| Capability (L1) | Current Technology | Proposed Technology | Migration Complexity | Rationale for Change |
|---|---|---|---|---|
| {{l1_capability}} | {{current_technology}} | {{proposed_technology}} | Low / Medium / High | {{rationale}} |
| {{l1_capability}} | {{current_technology}} | {{proposed_technology}} | Low / Medium / High | {{rationale}} |
| {{l1_capability}} | {{current_technology}} | {{proposed_technology}} | Low / Medium / High | {{rationale}} |
| {{l1_capability}} | {{current_technology}} | {{proposed_technology}} | Low / Medium / High | {{rationale}} |

### Technology Consolidation Opportunities

<!--
  Identify cases where multiple capabilities use overlapping or redundant technologies.
  Consolidation reduces operational cost and simplifies the architecture.
-->

| Opportunity | Capabilities Affected | Current State | Proposed Consolidation | Savings Estimate |
|---|---|---|---|---|
| {{opportunity}} | {{capabilities}} | {{current_state}} | {{proposed_consolidation}} | {{savings}} |

---

## Investment Themes

<!--
  Group related capabilities into investment themes for planning and communication.
  Each theme represents a cohesive package of work that delivers measurable value.
  Themes map directly to epics in the planning-package.md.

  SP ranges use the project's Fibonacci scale (1, 2, 3, 5, 8, 13, 21).
  At shaping level, estimate the range (e.g., 13-34 SP) rather than a point value.
  These will be refined during /requirements and /create-tasks.
-->

| Theme Name | Capabilities Included | Total Gap | Strategic Rationale | Estimated SP Range |
|---|---|---|---|---|
| {{theme_name}} | {{capabilities_included}} | {{total_gap}} | {{strategic_rationale}} | {{estimated_sp_range}} |
| {{theme_name}} | {{capabilities_included}} | {{total_gap}} | {{strategic_rationale}} | {{estimated_sp_range}} |
| {{theme_name}} | {{capabilities_included}} | {{total_gap}} | {{strategic_rationale}} | {{estimated_sp_range}} |

### Theme Sequencing

<!--
  Recommended order of investment based on dependencies and quick wins.
  Reference the dependency map and gap prioritization quadrant above.
-->

1. **{{theme_name}}** — {{sequencing_rationale}}
2. **{{theme_name}}** — {{sequencing_rationale}}
3. **{{theme_name}}** — {{sequencing_rationale}}

### Total Investment Summary

| Metric | Value |
|---|---|
| **Total Themes** | {{count}} |
| **Total Estimated SP** | {{total_sp_range}} |
| **Capabilities Addressed** | {{count}} of {{total}} L1 capabilities |
| **Estimated Duration** | {{duration}} |

---

## Next Steps

After capability-map.md is approved:
1. Proceed to `product-brief.md` — informed by capability gaps and investment themes (Zoya leads)
2. Investment themes become the basis for epic decomposition in `planning-package.md`
3. Technology mapping informs `design-spec.md` when Paulo revisits architecture scope
4. Update `status.yaml` — `capability-map.status: "completed"`

---

## Self-Evaluation

<!--
  To be completed by the author (Paulo) before requesting review.
  Score each dimension: Strong / Adequate / Weak / Not Addressed.
-->

| Dimension | Score | Notes |
|---|---|---|
| Strategic alignment is explicit and traceable | Strong / Adequate / Weak / Not Addressed | |
| L0/L1/L2 hierarchy is complete for in-scope areas | Strong / Adequate / Weak / Not Addressed | |
| Current state assessment is evidence-based, not aspirational | Strong / Adequate / Weak / Not Addressed | |
| Target state is justified by strategic goals | Strong / Adequate / Weak / Not Addressed | |
| Gap analysis uses consistent sizing criteria | Strong / Adequate / Weak / Not Addressed | |
| Dependencies are identified and sequencing is feasible | Strong / Adequate / Weak / Not Addressed | |
| Technology mapping covers all in-scope capabilities | Strong / Adequate / Weak / Not Addressed | |
| Investment themes are cohesive and actionable | Strong / Adequate / Weak / Not Addressed | |
| SP estimates are within defensible ranges | Strong / Adequate / Weak / Not Addressed | |
| No fabricated data or assumed maturity scores | Strong / Adequate / Weak / Not Addressed | |

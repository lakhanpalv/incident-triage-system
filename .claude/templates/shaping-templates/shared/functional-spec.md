---
template: functional-spec
version: 2.0
owner: Zoya (Product Manager)
phase: shaping
trace: REQ-F-005, REQ-F-008, REQ-F-011, TASK-014
description: >
  Functional specification template for the shaping phase. Defines what
  the system does from the user's perspective: user journeys, feature map,
  business rules, data requirements, and integration points.
  Used by Zoya with UX input from Nora. Feeds into EARS requirements.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{overview}}"
  - "{{journey_name}}"
  - "{{feature_area}}"
  - "{{feature_name}}"
  - "{{feature_description}}"
  - "{{feature_priority}}"
  - "{{feature_size}}"
  - "{{rule_name}}"
  - "{{rule_description}}"
  - "{{rule_exception}}"
  - "{{data_entity}}"
  - "{{data_description}}"
  - "{{data_source}}"
  - "{{data_sensitivity}}"
  - "{{system_name}}"
  - "{{integration_direction}}"
  - "{{integration_protocol}}"
---

<!-- TRACE: REQ-F-005, REQ-F-011, TASK-014, TC-050 -->

# Functional Specification: {{initiative_name}}

**Date:** {{date}}
**Author:** {{author}}
**Status:** Draft
**Product Brief:** {{product_brief_reference}}
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}

---

## Overview

<!--
  What does the system do? Write from the user's perspective.
  This is not architecture — this is behavior. Describe what users experience,
  not how the system is built internally.
  Keep to 2-3 paragraphs maximum.
-->

{{overview}}

---

## User Journeys

<!--
  Key workflows from the user's perspective.
  Each journey describes a complete interaction sequence.
  During requirements, these will become EARS-formatted FR-XXX entries.
  During UX work, Nora will expand these into detailed journey maps.

  Guidelines:
  - Name each journey with a verb phrase (e.g., "Register New Account")
  - Number each step sequentially
  - Include decision points (IF/THEN branches)
  - Note error/exception paths
-->

### Journey 1: {{journey_name}}

**Persona:** {{persona_name}}
**Trigger:** {{trigger_event}}
**Goal:** {{journey_goal}}

| Step | Actor | Action | System Response |
|---|---|---|---|
| 1 | User | {{user_action}} | {{system_response}} |
| 2 | System | {{system_action}} | {{outcome}} |
| 3 | User | {{user_action}} | {{system_response}} |

**Happy Path Outcome:** {{happy_path_outcome}}

**Alternative Paths:**
- **IF** {{condition}} **THEN** {{alternative_flow}}
- **IF** {{condition}} **THEN** {{alternative_flow}}

**Error Paths:**
- **IF** {{error_condition}} **THEN** {{error_handling}}

---

### Journey 2: {{journey_name}}

**Persona:** {{persona_name}}
**Trigger:** {{trigger_event}}
**Goal:** {{journey_goal}}

| Step | Actor | Action | System Response |
|---|---|---|---|
| 1 | User | {{user_action}} | {{system_response}} |
| 2 | System | {{system_action}} | {{outcome}} |
| 3 | User | {{user_action}} | {{system_response}} |

**Happy Path Outcome:** {{happy_path_outcome}}

**Alternative Paths:**
- **IF** {{condition}} **THEN** {{alternative_flow}}

**Error Paths:**
- **IF** {{error_condition}} **THEN** {{error_handling}}

---

### Journey 3: {{journey_name}}

<!--
  Add additional journeys as needed.
  Minimum 2 journeys per functional spec. No maximum, but aim for 3-7.
-->

---

## Feature Map

<!--
  All features grouped by functional area.
  Priority: P0 (must-have for MVP), P1 (should-have), P2 (nice-to-have)
  Size Estimate: S (1-3 SP), M (5-8 SP), L (13-21 SP), XL (>21 SP, should be split)

  Each feature area will typically map to one or more epics in the planning package.
  Each feature will map to one or more EARS requirements during the requirements phase.
-->

### Feature Area 1: {{feature_area}}

| ID | Feature | Description | Priority | Size | Journey Ref |
|---|---|---|---|---|---|
| F-001 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 1 |
| F-002 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 1, 2 |
| F-003 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 2 |

### Feature Area 2: {{feature_area}}

| ID | Feature | Description | Priority | Size | Journey Ref |
|---|---|---|---|---|---|
| F-004 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 3 |
| F-005 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 3 |

### Feature Area 3: {{feature_area}}

| ID | Feature | Description | Priority | Size | Journey Ref |
|---|---|---|---|---|---|
| F-006 | {{feature_name}} | {{feature_description}} | P0 / P1 / P2 | S / M / L / XL | Journey 1, 3 |

---

### Feature Summary

| Priority | Count | Total Size Estimate |
|---|---|---|
| **P0 (Must-Have)** | {{count}} | {{total_sp}} SP |
| **P1 (Should-Have)** | {{count}} | {{total_sp}} SP |
| **P2 (Nice-to-Have)** | {{count}} | {{total_sp}} SP |
| **Total** | {{total_count}} | {{grand_total_sp}} SP |

---

## Business Rules

<!--
  Rules that govern system behavior.
  Business rules are constraints on functionality — they define WHAT the system
  must enforce, independent of HOW it is implemented.

  During requirements, each rule will map to one or more EARS requirements:
  - Conditional rules -> IF/WHEN/WHILE patterns
  - Universal rules -> "The system SHALL" pattern
-->

| ID | Rule | Description | Exception | Source |
|---|---|---|---|---|
| BR-001 | {{rule_name}} | {{rule_description}} | {{rule_exception}} | {{rule_source}} |
| BR-002 | {{rule_name}} | {{rule_description}} | {{rule_exception}} | {{rule_source}} |
| BR-003 | {{rule_name}} | {{rule_description}} | {{rule_exception}} | {{rule_source}} |

### Rule Dependencies

<!--
  Document which rules interact with or constrain each other.
-->

| Rule | Depends On | Conflict With | Notes |
|---|---|---|---|
| BR-001 | — | — | {{notes}} |
| BR-002 | BR-001 | — | {{notes}} |

---

## Data Requirements

<!--
  What data the system needs to create, read, update, or delete.
  Sensitivity levels: Public, Internal, Confidential, Restricted.
  This section informs database design and data flow architecture.
-->

### Data Entities

| ID | Entity | Description | Source | Sensitivity | Retention |
|---|---|---|---|---|---|
| DE-001 | {{data_entity}} | {{data_description}} | {{data_source}} | Public / Internal / Confidential / Restricted | {{retention_policy}} |
| DE-002 | {{data_entity}} | {{data_description}} | {{data_source}} | Public / Internal / Confidential / Restricted | {{retention_policy}} |
| DE-003 | {{data_entity}} | {{data_description}} | {{data_source}} | Public / Internal / Confidential / Restricted | {{retention_policy}} |

### Data Relationships

<!--
  High-level entity relationships. Detailed ERDs belong in design-spec.md.
-->

```
{{entity_a}} ──── 1:N ───→ {{entity_b}}
{{entity_b}} ──── N:M ───→ {{entity_c}}
{{entity_a}} ──── 1:1 ───→ {{entity_d}}
```

### Data Volume Estimates

| Entity | Initial Volume | Growth Rate | Peak Load |
|---|---|---|---|
| {{data_entity}} | {{initial}} | {{growth_per_month}} | {{peak}} |

---

## Integration Points

<!--
  External systems this initiative touches.
  Direction: Inbound (we consume), Outbound (we produce), Bidirectional.
  Protocol: REST, GraphQL, gRPC, Message Queue, File Transfer, Webhook, etc.
-->

| ID | System | Direction | Protocol | Data Exchanged | Frequency | Notes |
|---|---|---|---|---|---|---|
| INT-001 | {{system_name}} | Inbound / Outbound / Bidirectional | {{integration_protocol}} | {{data_description}} | {{frequency}} | {{notes}} |
| INT-002 | {{system_name}} | Inbound / Outbound / Bidirectional | {{integration_protocol}} | {{data_description}} | {{frequency}} | {{notes}} |

### Integration Dependencies

<!--
  Which integrations block which features?
-->

| Integration | Blocks Features | Required By Phase |
|---|---|---|
| INT-001 | F-001, F-002 | MVP |
| INT-002 | F-004 | Phase 2 |

---

## Assumptions

<!--
  Things we believe to be true but have not verified.
  Each assumption carries risk — if proven wrong, it may change scope.
  Flag assumptions that need validation before requirements phase.
-->

| ID | Assumption | Risk If Wrong | Validation Plan | Status |
|---|---|---|---|---|
| ASM-001 | {{assumption}} | {{risk}} | {{how_to_validate}} | Unvalidated / Validated / Invalidated |
| ASM-002 | {{assumption}} | {{risk}} | {{how_to_validate}} | Unvalidated / Validated / Invalidated |
| ASM-003 | {{assumption}} | {{risk}} | {{how_to_validate}} | Unvalidated / Validated / Invalidated |

---

## Acceptance Criteria (Shaping Level)

<!--
  Shaping-level acceptance criteria are intentionally lighter than EARS requirements.
  Format: Plain language checkboxes.
  These will be refined into EARS requirements (WITH SHALL, ending with period)
  during the /requirements phase.
-->

- [ ] {{acceptance_criterion}}
- [ ] {{acceptance_criterion}}
- [ ] {{acceptance_criterion}}
- [ ] {{acceptance_criterion}}
- [ ] {{acceptance_criterion}}

---

## Feature-to-Epic Mapping

<!--
  This table maps features to planned epics in the planning package.
  Helps ensure every feature is accounted for in delivery planning.
-->

| Feature Area | Features | Proposed Epic | Notes |
|---|---|---|---|
| {{feature_area}} | F-001, F-002, F-003 | EPIC-01 | {{notes}} |
| {{feature_area}} | F-004, F-005 | EPIC-02 | {{notes}} |
| {{feature_area}} | F-006 | EPIC-03 | {{notes}} |

---

## Shaping Gate 1 Checklist

<!--
  This is the first shaping checkpoint (per REQ-F-012).
  Soren validates these criteria before proceeding to design-spec.md.
-->

- [ ] Problem clearly defined (Problem Statement section complete)
- [ ] Target users identified with key needs (Target Users section complete)
- [ ] At least 2 user journeys documented with happy + error paths
- [ ] Feature map complete with priorities and size estimates
- [ ] Business rules documented with exceptions
- [ ] Data requirements identified with sensitivity levels
- [ ] Integration points documented
- [ ] All assumptions listed with validation plans
- [ ] Open questions from product-brief.md addressed or carried forward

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

After functional-spec.md is approved:
1. Proceed to `planning-package.md` (Zoya leads epic decomposition)
2. If Full ADA mode: Paulo completes `design-spec.md`
3. Update `status.yaml` — `functional-spec.status: "completed"`
4. Features map to epics in the planning package
5. User journeys become EARS requirements during `/requirements` phase

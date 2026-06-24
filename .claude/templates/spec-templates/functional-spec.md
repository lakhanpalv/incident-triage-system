---
template: functional-spec
version: 1.0
owner: Zoya (Product Manager)
phase: design
trace: "Bridges requirements.md (EARS) -> design.md (architecture)"
description: >
  Spec-level functional specification. Translates approved EARS requirements
  into detailed feature specifications with user journey flows, formalized
  business rules, product-level acceptance criteria, and PDR references.
  Produced by Zoya during the design phase, alongside Paulo's design.md.
placeholders:
  - "{{specName}}"
  - "{{slug}}"
  - "{{date}}"
  - "{{author}}"
---

# Functional Specification: {{specName}}

**Date:** {{date}}
**Author:** Zoya (Product Manager)
**Status:** Draft
**Spec:** .myArchitecture/specs/{{slug}}/
**Requirements:** requirements.md (approved)

---

## Overview

<!--
  Summarize the product scope of this spec from the user's perspective.
  Reference the approved requirements (FR-XXX, NFR-XXX).
  This is NOT architecture -- Paulo owns that in design.md.
  This is behavior: what users experience and what the product delivers.
  Keep to 2-3 paragraphs maximum.
-->

---

## Feature Specifications

<!--
  Detailed specification for each functional requirement.
  Each feature maps to one or more FR-XXX from requirements.md.
  Include: behavior description, inputs, outputs, edge cases, error states.
  Minimum 1 FS-XXX per FR-XXX. Related FRs may share an FS-XXX.
-->

### FS-001: {{featureName}}

**Traces to:** FR-001, FR-002
**Priority:** P0 / P1 / P2
**User Story:** As a [role], I want [feature], so that [benefit].

**Behavior:**
<!-- Detailed description of what the system does from the user's perspective -->

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| {{field}} | {{type}} | {{rules}} | Yes / No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| {{output}} | {{when}} | {{format}} |

**Edge Cases:**
- IF {{condition}} THEN {{behavior}}.
- IF {{condition}} THEN {{behavior}}.

**Error States:**
- IF {{errorCondition}} THEN {{errorResponse}}.

---

### FS-002: {{featureName}}

**Traces to:** FR-003
**Priority:** P0 / P1 / P2
**User Story:** As a [role], I want [feature], so that [benefit].

**Behavior:**

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|

**Outputs:**

| Output | Condition | Format |
|---|---|---|

**Edge Cases:**

**Error States:**

<!--
  Repeat FS-XXX structure for each functional requirement group.
-->

---

## User Journey Flows

<!--
  Detailed user journeys mapped to requirements.
  Each journey references specific FR-XXX entries.
  If shaping was done, carry forward and refine journeys from
  the shaping functional-spec. If shaping was skipped, create fresh.
-->

### Journey 1: {{journeyName}}

**Traces to:** FR-001, FR-002, FR-005
**Persona:** {{persona}}
**Trigger:** {{triggerEvent}}
**Goal:** {{journeyGoal}}

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | User | {{action}} | {{response}} | FR-001 |
| 2 | System | {{action}} | {{response}} | FR-002 |
| 3 | User | {{action}} | {{response}} | FR-005 |

**Happy Path Outcome:** {{outcome}}

**Alternative Paths:**
- IF {{condition}} THEN {{alternative}} (FR-003)

**Error Paths:**
- IF {{error}} THEN {{handling}} (FR-004)

---

### Journey 2: {{journeyName}}

<!--
  Add additional journeys as needed.
  Minimum 2 journeys per functional spec. Aim for 2-5.
-->

---

## Business Rules

<!--
  Formalized business rules derived from requirements.
  Each rule traces to FR-XXX or NFR-XXX.
  Format: structured IF/WHEN/THEN aligned with EARS syntax.
-->

| ID | Rule | EARS Pattern | Traces To | Exception |
|---|---|---|---|---|
| BR-001 | {{ruleName}} | WHEN {{trigger}} the system SHALL {{action}}. | FR-001 | {{exception}} |
| BR-002 | {{ruleName}} | IF {{condition}} THEN the system SHALL {{action}}. | FR-003 | {{exception}} |

---

## Acceptance Criteria (Product-Level)

<!--
  Product-level acceptance criteria that complement the EARS requirements.
  These are testable assertions from the product perspective.
  Maia will map these to test cases in test-plan.md.
-->

| ID | Criterion | Traces To | Validation Method |
|---|---|---|---|
| AC-001 | {{criterion}} | FR-001, FS-001 | {{method}} |
| AC-002 | {{criterion}} | FR-002, FS-001 | {{method}} |
| AC-003 | {{criterion}} | NFR-001 | {{method}} |

---

## Product Decisions

<!--
  Product decisions made during the design phase.
  Each PDR is created using the existing PDR template at
  .claude/templates/steering-templates/pdr-template/pdr-template.md
  and registered in decision-records.yaml.

  If no product-impacting decisions arise, state:
  "No product-impacting decisions identified during this design phase."
-->

| PDR ID | Title | Status | Traces To |
|---|---|---|---|
| PDR-001 | {{title}} | proposed | FR-001, FS-001 |

---

## Shaping Continuity

<!--
  If this spec originated from a shaping package, reference it here.
  If shaping was skipped, state: "No shaping package -- requirements-first workflow."
-->

**Shaping Source:** {{shapingSource}} or "None -- direct requirements workflow"
**Carried Forward:** {{list of features/journeys refined from shaping functional-spec}}
**New Additions:** {{features/journeys added during spec-level work}}

---

## Traceability Matrix

<!--
  Cross-reference from Feature Specifications to Requirements to Design.
  Paulo will reference FS-XXX IDs from design.md components.
-->

| FS-ID | FR-IDs | Journey Refs | BR-IDs | AC-IDs | Design Component |
|---|---|---|---|---|---|
| FS-001 | FR-001, FR-002 | Journey 1 | BR-001 | AC-001, AC-002 | (Paulo fills after design.md) |
| FS-002 | FR-003 | Journey 1 | BR-002 | AC-003 | (Paulo fills after design.md) |

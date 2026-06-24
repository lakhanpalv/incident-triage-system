---
template: requirements-analysis
version: 1.0
owner: Zoya (Product Manager)
phase: shaping
trace: REQ-F-012, REQ-F-011, TASK-016
description: >
  Requirements analysis template for Path 4 (Requirements Driven) shaping.
  Synthesizes the extracted information from ingested documents into a product
  context that feeds the product-brief. Zoya leads with no co-agents.
  Extracts vision, stakeholders, features, constraints, and business rules
  from the document-ingestion output.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{synthesized_vision}}"
  - "{{stakeholder_name}}"
  - "{{stakeholder_role}}"
  - "{{feature_id}}"
  - "{{feature_description}}"
  - "{{rule_id}}"
  - "{{rule_description}}"
  - "{{constraint}}"
  - "{{data_entity}}"
  - "{{system_name}}"
  - "{{gap_area}}"
---

<!-- TRACE: REQ-F-012, REQ-F-011, TASK-016, TC-017 -->

# Requirements Analysis: {{name}}

**Date:** {{date}}
**Author:** Zoya (Product Manager)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Shaping Path:** {{path}} -- {{path_name}}
**Source Document:** document-ingestion.md

---

## 1. Synthesized Vision

<!--
  Combined vision statement derived from all ingested documents.
  Zoya interprets, refines, and reconciles the raw extracted vision(s)
  from document-ingestion.md into a single coherent vision statement.
  Include source attribution for traceability.
-->

### Vision Statement

{{synthesized_vision}}

### Source Attribution

<!--
  Where did this vision come from? Reference specific documents and sections.
-->

| Element | Source | Section/Page |
|---|---|---|
| {{vision_element}} | DOC-001 | {{section_reference}} |
| {{vision_element}} | DOC-003 | {{section_reference}} |

### Zoya's Refinements

<!--
  What did Zoya add, clarify, or reframe compared to the raw source material?
  This makes the interpretation transparent and reviewable.
-->

- {{refinement}}

---

## 2. Stakeholder Synthesis

<!--
  Unified stakeholder list extracted across all ingested documents.
  Flag stakeholders mentioned in multiple documents (higher confidence)
  versus single-source stakeholders (may need validation).
-->

| Stakeholder | Role | Source Document(s) | Interest | Influence Level | Notes |
|---|---|---|---|---|---|
| {{stakeholder_name}} | {{stakeholder_role}} | DOC-001, DOC-002 | {{interest}} | High / Medium / Low | Multi-source |
| {{stakeholder_name}} | {{stakeholder_role}} | DOC-001 | {{interest}} | High / Medium / Low | Single-source -- validate |
| {{stakeholder_name}} | {{stakeholder_role}} | DOC-003 | {{interest}} | High / Medium / Low | Single-source -- validate |

### Stakeholder Coverage Assessment

| Coverage | Count | Action |
|---|---|---|
| **Multi-source stakeholders** (mentioned in 2+ documents) | {{count}} | High confidence -- include in product-brief |
| **Single-source stakeholders** (mentioned in 1 document) | {{count}} | Validate with user before including |
| **Inferred stakeholders** (not mentioned but likely relevant) | {{count}} | Discuss with user |

---

## 3. Feature Candidates

<!--
  Features extracted from source documents, normalized and deduplicated.
  Grouped by functional area. Confidence reflects how explicitly the feature
  was stated in the source material:
    High = explicitly described as a requirement or feature
    Medium = implied by a business process or user story
    Low = inferred by Zoya from context
-->

### Functional Area: {{functional_area}}

| Feature ID | Feature Description | Source Document(s) | Confidence | Priority Indicator | Notes/Assumptions |
|---|---|---|---|---|---|
| FC-001 | {{feature_description}} | DOC-001, DOC-002 | High / Medium / Low | {{priority_if_stated}} | {{notes}} |
| FC-002 | {{feature_description}} | DOC-001 | High / Medium / Low | {{priority_if_stated}} | {{notes}} |
| FC-003 | {{feature_description}} | DOC-003 | High / Medium / Low | {{priority_if_stated}} | {{notes}} |

### Functional Area: {{functional_area}}

| Feature ID | Feature Description | Source Document(s) | Confidence | Priority Indicator | Notes/Assumptions |
|---|---|---|---|---|---|
| FC-004 | {{feature_description}} | DOC-002 | High / Medium / Low | {{priority_if_stated}} | {{notes}} |
| FC-005 | {{feature_description}} | DOC-001, DOC-003 | High / Medium / Low | {{priority_if_stated}} | {{notes}} |

### Feature Summary

| Confidence | Count | Action |
|---|---|---|
| **High** (explicitly stated) | {{count}} | Include in product-brief as-is |
| **Medium** (implied) | {{count}} | Validate with user, refine wording |
| **Low** (inferred) | {{count}} | Present as candidates, user decides |
| **Total** | {{total}} | |

### Deduplicated Features

<!--
  Features that appeared in multiple documents with different wording.
  Document the merge decision.
-->

| Merged Feature ID | Original References | Merged Description | Merge Rationale |
|---|---|---|---|
| FC-001 | DOC-001 "{{wording_a}}", DOC-002 "{{wording_b}}" | {{merged_description}} | {{rationale}} |

---

## 4. Business Rules Extracted

<!--
  Rules found in source documents that govern system behavior.
  Flag rules that seem contradictory across documents.
-->

| Rule ID | Rule Description | Source | Exceptions Mentioned | Confidence |
|---|---|---|---|---|
| BR-001 | {{rule_description}} | DOC-001 | {{exceptions}} | High / Medium / Low |
| BR-002 | {{rule_description}} | DOC-002, DOC-003 | {{exceptions}} | High / Medium / Low |
| BR-003 | {{rule_description}} | DOC-001 | {{exceptions}} | High / Medium / Low |

### Contradictory Rules

<!--
  Rules from different documents that conflict with each other.
  Each contradiction needs resolution before the product-brief.
-->

| Rule A | Rule B | Conflict Description | Resolution Recommendation |
|---|---|---|---|
| BR-001 (DOC-001) | BR-003 (DOC-002) | {{conflict_description}} | {{recommendation}} |

---

## 5. Constraints Catalog

<!--
  All constraints from source documents consolidated into categories.
  Negotiable = Yes means the constraint may be relaxable with stakeholder approval.
-->

### Technical Constraints

| Constraint | Source | Impact Assessment | Negotiable |
|---|---|---|---|
| {{constraint}} | DOC-001 | {{impact}} | Yes / No |

### Budget Constraints

| Constraint | Source | Impact Assessment | Negotiable |
|---|---|---|---|
| {{constraint}} | DOC-002 | {{impact}} | Yes / No |

### Timeline Constraints

| Constraint | Source | Impact Assessment | Negotiable |
|---|---|---|---|
| {{constraint}} | DOC-001, DOC-003 | {{impact}} | Yes / No |

### Regulatory Constraints

| Constraint | Source | Impact Assessment | Negotiable |
|---|---|---|---|
| {{constraint}} | DOC-003 | {{impact}} | Yes / No |

### Organizational Constraints

| Constraint | Source | Impact Assessment | Negotiable |
|---|---|---|---|
| {{constraint}} | DOC-001 | {{impact}} | Yes / No |

---

## 6. Data Requirements

<!--
  Data entities, volumes, and sensitivity levels extracted from documents.
  This feeds into the functional-spec data requirements section.
-->

| Entity | Description | Source | Sensitivity | Volume Indicators |
|---|---|---|---|---|
| {{data_entity}} | {{entity_description}} | DOC-001 | Public / Internal / Confidential / Restricted | {{volume}} |
| {{data_entity}} | {{entity_description}} | DOC-002, DOC-003 | Public / Internal / Confidential / Restricted | {{volume}} |
| {{data_entity}} | {{entity_description}} | DOC-001 | Public / Internal / Confidential / Restricted | {{volume}} |

### Data Sensitivity Summary

| Sensitivity Level | Entity Count | Special Handling Required |
|---|---|---|
| **Restricted** | {{count}} | {{handling_notes}} |
| **Confidential** | {{count}} | {{handling_notes}} |
| **Internal** | {{count}} | {{handling_notes}} |
| **Public** | {{count}} | None |

---

## 7. Integration Landscape

<!--
  External systems and integration points mentioned across all documents.
  Direction: Inbound (we consume), Outbound (we produce), Bidirectional.
-->

| System | Integration Type | Source Document | Direction | Current Status |
|---|---|---|---|---|
| {{system_name}} | {{integration_type}} | DOC-001 | Inbound / Outbound / Bidirectional | Exists / Planned / Unknown |
| {{system_name}} | {{integration_type}} | DOC-002, DOC-003 | Inbound / Outbound / Bidirectional | Exists / Planned / Unknown |
| {{system_name}} | {{integration_type}} | DOC-001 | Inbound / Outbound / Bidirectional | Exists / Planned / Unknown |

### Integration Risk Assessment

| System | Risk Level | Concern | Mitigation |
|---|---|---|---|
| {{system_name}} | High / Medium / Low | {{concern}} | {{mitigation}} |

---

## 8. Gap Analysis

<!--
  What the source documents DON'T cover that a complete product-brief needs.
  This drives the user engagement strategy for the next phase.
-->

| Missing Area | Importance for Product-Brief | Recommended Action |
|---|---|---|
| {{gap_area}} | Critical / High / Medium / Low | Ask stakeholder / Workshop / Assume / Defer to requirements phase |
| {{gap_area}} | Critical / High / Medium / Low | Ask stakeholder / Workshop / Assume / Defer to requirements phase |
| {{gap_area}} | Critical / High / Medium / Low | Ask stakeholder / Workshop / Assume / Defer to requirements phase |
| {{gap_area}} | Critical / High / Medium / Low | Ask stakeholder / Workshop / Assume / Defer to requirements phase |

### Gap Categories

| Category | Gap Count | Blocking Product-Brief? |
|---|---|---|
| **Vision/Strategy** | {{count}} | Yes / No |
| **Users/Personas** | {{count}} | Yes / No |
| **Features/Scope** | {{count}} | Yes / No |
| **Constraints** | {{count}} | Yes / No |
| **Data/Integration** | {{count}} | Yes / No |
| **Success Criteria** | {{count}} | Yes / No |

---

## 9. Recommendation for Product-Brief

<!--
  Zoya's recommended approach for the product-brief based on the analysis.
  This section provides actionable guidance for the next step in the shaping flow.
-->

### Feature Prioritization Recommendation

<!--
  Which features should be prioritized in the product-brief?
  Based on: explicit priority indicators from source documents, stakeholder influence,
  feasibility signals, and cross-document consensus.
-->

| Priority | Feature Candidates | Rationale |
|---|---|---|
| **P0 (Must-Have)** | FC-001, FC-002 | {{rationale}} |
| **P1 (Should-Have)** | FC-003, FC-004 | {{rationale}} |
| **P2 (Nice-to-Have)** | FC-005 | {{rationale}} |

### Stakeholders to Engage Further

<!--
  Which stakeholders need additional input before the product-brief is complete?
-->

| Stakeholder | Why | What to Ask |
|---|---|---|
| {{stakeholder_name}} | {{reason}} | {{question}} |

### Constraints to Challenge

<!--
  Which constraints might be negotiable or overstated?
  Zoya recommends which ones to push back on during stakeholder engagement.
-->

| Constraint | Why Challenge | Proposed Alternative |
|---|---|---|
| {{constraint}} | {{reason}} | {{alternative}} |

### Assumptions to Validate

<!--
  Key assumptions that should be confirmed before the product-brief is finalized.
-->

| Assumption | Risk If Wrong | Validation Approach |
|---|---|---|
| {{assumption}} | {{risk}} | {{approach}} |

---

## 10. Next Steps

After requirements-analysis.md is complete:
1. Proceed to `product-brief.md` informed by this analysis (Zoya leads)
2. Update `status.yaml` -- `requirements-analysis.status: "completed"`
3. Resolve any critical gaps identified in section 8 before starting product-brief
4. Carry forward unresolved questions as open questions in the product-brief

---

## 11. Self-Evaluation

<!--
  Zoya completes this section after requirements analysis is finished.
  This supports the learning loop and quality tracking.
-->

| Dimension | Rating (1-5) | Notes |
|---|---|---|
| **Synthesis Quality** -- Coherent vision from fragmented sources | | |
| **Feature Extraction** -- Complete and accurately categorized | | |
| **Stakeholder Coverage** -- All relevant stakeholders identified | | |
| **Constraint Completeness** -- All categories represented | | |
| **Gap Identification** -- Missing areas surfaced with actions | | |
| **Actionability** -- Recommendations are concrete and useful | | |

**Overall Confidence in Analysis:** High / Medium / Low

**Notes for Product-Brief Phase:**
{{handoff_notes}}

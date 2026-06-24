---
template: document-ingestion
version: 1.0
owner: Soren (Delivery Owner)
phase: shaping
trace: REQ-F-012, REQ-F-011, TASK-016
description: >
  Document ingestion template for Path 4 (Requirements Driven) shaping.
  This is a working document that Soren fills as documents are ingested,
  not a blank template the user fills. Captures structured extraction from
  existing documents (RFP, SOW, existing analysis) that the client provides.
  Supports markdown (.md), PDF (.pdf), and Word (.docx) formats.
  Ingested documents are stored in the ingested-docs/ subfolder.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{ingestion_session_date}}"
  - "{{document_id}}"
  - "{{original_filename}}"
  - "{{document_format}}"
  - "{{document_source}}"
  - "{{page_word_count}}"
  - "{{ingestion_status}}"
  - "{{stored_path}}"
  - "{{document_description}}"
---

<!-- TRACE: REQ-F-012, REQ-F-011, TASK-016, TC-017 -->

# Document Ingestion: {{name}}

**Date:** {{date}}
**Author:** Soren (Delivery Owner)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Shaping Path:** {{path}} -- {{path_name}}
**Ingestion Session Date:** {{ingestion_session_date}}

---

## 1. Source Documents Registry

<!--
  Soren maintains this registry as documents are ingested.
  For each document the user provides:
  1. Soren prompts the user for the document path
  2. Soren reads the document using the Read tool
  3. Soren records metadata in the table below
  4. Soren stores a markdown copy in the ingested-docs/ subfolder

  Supported formats: .md (markdown), .pdf (PDF), .docx (Word)
  Storage location: .myArchitecture/shaping/Shaping-{{name}}/ingested-docs/
-->

| Document ID | Original Filename | Format | Source (who / when) | Page/Word Count | Ingestion Status | Stored Path | Description |
|---|---|---|---|---|---|---|---|
| DOC-001 | {{original_filename}} | {{document_format}} | {{document_source}} | {{page_word_count}} | pending / ingested / failed | ingested-docs/{{stored_path}} | {{document_description}} |
| DOC-002 | {{original_filename}} | {{document_format}} | {{document_source}} | {{page_word_count}} | pending / ingested / failed | ingested-docs/{{stored_path}} | {{document_description}} |
| DOC-003 | {{original_filename}} | {{document_format}} | {{document_source}} | {{page_word_count}} | pending / ingested / failed | ingested-docs/{{stored_path}} | {{document_description}} |

**Total Documents:** {{total_count}}
**Ingested:** {{ingested_count}} | **Pending:** {{pending_count}} | **Failed:** {{failed_count}}

---

## 2. Extraction Checklist

<!--
  For EACH ingested document, Soren checks what information was found.
  This provides a systematic sweep to ensure no critical information is missed.
  Mark [x] for found, [ ] for not found, [~] for partially found.
-->

### DOC-001: {{original_filename}}

- [ ] Vision or mission statement
- [ ] Problem statement or business need
- [ ] Target users / stakeholders identified
- [ ] Functional requirements or features listed
- [ ] Non-functional requirements (performance, security, compliance)
- [ ] Business rules or constraints
- [ ] Data requirements or entity descriptions
- [ ] Integration points or external systems
- [ ] Timeline or milestone references
- [ ] Budget or resource constraints
- [ ] Success criteria or KPIs
- [ ] Assumptions
- [ ] Risks identified
- [ ] Architectural constraints or preferences
- [ ] Regulatory or compliance requirements

### DOC-002: {{original_filename}}

- [ ] Vision or mission statement
- [ ] Problem statement or business need
- [ ] Target users / stakeholders identified
- [ ] Functional requirements or features listed
- [ ] Non-functional requirements (performance, security, compliance)
- [ ] Business rules or constraints
- [ ] Data requirements or entity descriptions
- [ ] Integration points or external systems
- [ ] Timeline or milestone references
- [ ] Budget or resource constraints
- [ ] Success criteria or KPIs
- [ ] Assumptions
- [ ] Risks identified
- [ ] Architectural constraints or preferences
- [ ] Regulatory or compliance requirements

### DOC-003: {{original_filename}}

- [ ] Vision or mission statement
- [ ] Problem statement or business need
- [ ] Target users / stakeholders identified
- [ ] Functional requirements or features listed
- [ ] Non-functional requirements (performance, security, compliance)
- [ ] Business rules or constraints
- [ ] Data requirements or entity descriptions
- [ ] Integration points or external systems
- [ ] Timeline or milestone references
- [ ] Budget or resource constraints
- [ ] Success criteria or KPIs
- [ ] Assumptions
- [ ] Risks identified
- [ ] Architectural constraints or preferences
- [ ] Regulatory or compliance requirements

<!--
  Add additional per-document checklists as more documents are ingested.
  Copy the checklist block above for each new DOC-XXX entry.
-->

---

## 3. Extraction Summary Per Document

<!--
  For each ingested document, Soren writes a structured summary of what was extracted.
  This section is the primary working output of the ingestion phase.
-->

### DOC-001: {{original_filename}}

**Key Themes:**
- {{theme}}

**Relevant Sections (with page/section references):**
| Section/Page | Topic | Relevance |
|---|---|---|
| {{section_reference}} | {{topic}} | {{relevance_notes}} |

**Extracted Requirements:**
1. {{extracted_requirement}}
2. {{extracted_requirement}}
3. {{extracted_requirement}}

**Extracted Constraints:**
- {{extracted_constraint}}

**Gaps/Ambiguities Found:**
- {{gap_or_ambiguity}}

**Questions for Stakeholders:**
- {{stakeholder_question}}

---

### DOC-002: {{original_filename}}

**Key Themes:**
- {{theme}}

**Relevant Sections (with page/section references):**
| Section/Page | Topic | Relevance |
|---|---|---|
| {{section_reference}} | {{topic}} | {{relevance_notes}} |

**Extracted Requirements:**
1. {{extracted_requirement}}
2. {{extracted_requirement}}
3. {{extracted_requirement}}

**Extracted Constraints:**
- {{extracted_constraint}}

**Gaps/Ambiguities Found:**
- {{gap_or_ambiguity}}

**Questions for Stakeholders:**
- {{stakeholder_question}}

---

### DOC-003: {{original_filename}}

**Key Themes:**
- {{theme}}

**Relevant Sections (with page/section references):**
| Section/Page | Topic | Relevance |
|---|---|---|
| {{section_reference}} | {{topic}} | {{relevance_notes}} |

**Extracted Requirements:**
1. {{extracted_requirement}}
2. {{extracted_requirement}}
3. {{extracted_requirement}}

**Extracted Constraints:**
- {{extracted_constraint}}

**Gaps/Ambiguities Found:**
- {{gap_or_ambiguity}}

**Questions for Stakeholders:**
- {{stakeholder_question}}

<!--
  Add additional per-document extraction summaries as more documents are ingested.
  Copy the summary block above for each new DOC-XXX entry.
-->

---

## 4. Cross-Document Consistency Analysis

<!--
  After all documents are ingested, Soren compares them to identify agreements,
  contradictions, and areas that need resolution before proceeding.
-->

### Agreements

<!--
  Topics where documents align and reinforce each other.
-->

| Topic | Documents That Agree | Shared Position |
|---|---|---|
| {{topic}} | DOC-001, DOC-002 | {{shared_position}} |

### Contradictions

<!--
  Topics where documents disagree. Each contradiction needs a resolution
  strategy before proceeding to requirements-analysis.
-->

| Topic | Document A Says | Document B Says | Conflict? | Resolution Needed |
|---|---|---|---|---|
| {{topic}} | DOC-001: {{position_a}} | DOC-002: {{position_b}} | Yes / No | {{resolution_action}} |
| {{topic}} | DOC-001: {{position_a}} | DOC-003: {{position_b}} | Yes / No | {{resolution_action}} |

### Overlapping Coverage

<!--
  Topics covered by multiple documents with complementary (not contradictory) detail.
-->

| Topic | Documents | Notes |
|---|---|---|
| {{topic}} | DOC-001, DOC-003 | {{notes}} |

---

## 5. Synthesized Context

<!--
  Combined view across ALL ingested documents. This is the consolidated
  starting point that feeds into requirements-analysis.md.
-->

### Consolidated Vision

<!--
  Merged vision/mission from all documents. Note sources.
-->

{{consolidated_vision}}

*Sources: {{source_references}}*

### Unified Stakeholder List

| Stakeholder | Role | Mentioned In | Notes |
|---|---|---|---|
| {{stakeholder}} | {{role}} | DOC-001, DOC-002 | {{notes}} |

### Merged Feature Candidates

| # | Feature | Source Document(s) | Confidence |
|---|---|---|---|
| 1 | {{feature}} | DOC-001, DOC-003 | High / Medium / Low |
| 2 | {{feature}} | DOC-002 | High / Medium / Low |
| 3 | {{feature}} | DOC-001 | High / Medium / Low |

### Combined Constraints

| Constraint | Category | Source(s) | Impact |
|---|---|---|---|
| {{constraint}} | Technical / Budget / Timeline / Regulatory / Organizational | DOC-001 | {{impact}} |

### Aggregated Risks

| Risk | Source(s) | Severity | Likelihood |
|---|---|---|---|
| {{risk}} | DOC-001, DOC-002 | High / Medium / Low | High / Medium / Low |

---

## 6. Information Gaps

<!--
  What critical information is MISSING from all provided documents?
  Identifying gaps early prevents incomplete product-briefs and requirements.
-->

| Gap | Impact on Shaping | How to Fill |
|---|---|---|
| {{gap_description}} | {{impact}} | Ask stakeholder / Make assumption / Defer to requirements phase |
| {{gap_description}} | {{impact}} | Ask stakeholder / Make assumption / Defer to requirements phase |
| {{gap_description}} | {{impact}} | Ask stakeholder / Make assumption / Defer to requirements phase |

### Critical Gaps (must be resolved before proceeding)

<!--
  Gaps that block the transition to requirements-analysis.md.
  Soren should prompt the user to resolve these before moving on.
-->

1. {{critical_gap}}
2. {{critical_gap}}

---

## 7. Next Steps

After document-ingestion.md is complete:
1. Proceed to `requirements-analysis.md` where Zoya synthesizes the extracted context
2. Update `status.yaml` -- `document-ingestion.status: "completed"`
3. Ensure all critical information gaps are resolved or documented as assumptions
4. All ingested documents remain in `ingested-docs/` for reference during later phases

---

## 8. Self-Evaluation

<!--
  Soren completes this section after document ingestion is finished.
  This supports the learning loop and quality tracking.
-->

| Dimension | Rating (1-5) | Notes |
|---|---|---|
| **Completeness** -- All provided documents ingested | | |
| **Extraction Depth** -- Key information captured per document | | |
| **Cross-Document Analysis** -- Contradictions and agreements identified | | |
| **Gap Identification** -- Missing information flagged | | |
| **Stakeholder Questions** -- Actionable questions generated | | |

**Overall Confidence in Synthesized Context:** High / Medium / Low

**Notes for Zoya (requirements-analysis lead):**
{{handoff_notes}}

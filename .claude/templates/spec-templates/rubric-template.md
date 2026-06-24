---
id: rubric-template
title: "Spec Quality Rubric Template"
version: "1.0"
created_at: "2026-04-06"
author: "Axel (Software Engineer)"
traces_to: "REQ-F-017, TASK-029"
adapted_from: "DDE SPEC_QUALITY_RUBRIC.md"
---

<!--
TRACE: REQ-F-017 (Spec Quality Rubric)
TRACE: TASK-029 (Create rubric-template.md)
TRACE: TC-021, TC-022
-->

# Spec Quality Rubric

**Purpose:** Standardized 10-dimension grading system for myArchitecture spec artifacts.
**Scoring:** 1-5 per dimension, 50 points maximum.
**EARS Awareness:** Recognizes SHALL, WHEN/THEN, IF/THEN, WHILE patterns per EARS syntax.

---

## 10-Dimension Rubric (1-5 each, 50 max)

| # | Dimension | 1 (Absent/Stub) | 2 (Incomplete) | 3 (Adequate) | 4 (Strong) | 5 (Exemplary) |
|---|-----------|-----------------|----------------|--------------|------------|---------------|
| D1 | **EARS Compliance** | No EARS syntax. Requirements use informal prose ("should", "might", "could"). | Some requirements contain SHALL but lack EARS pattern structure (no WHEN/WHILE/IF/WHERE prefixes where needed). | All requirements contain SHALL and end with period. Basic EARS pattern usage but some misapplied patterns. | Correct EARS pattern selection: Ubiquitous (SHALL), Event-Driven (WHEN/THEN), State-Driven (WHILE), Optional (WHERE), Unwanted (IF/THEN). Minor issues. | Perfect EARS compliance. Every requirement uses the correct pattern for its intent. No ambiguous language. |
| D2 | **Requirement Completeness** | No requirements or only vague bullets. | REQ-F-### IDs present but descriptions are sparse or missing acceptance criteria. | All FRs have IDs, descriptions, and at least one acceptance criterion. NFRs present but some lack measurable targets. | Full FR and NFR coverage. Every FR has acceptance criteria. NFRs have measurable targets (latency, coverage %, budget). | Comprehensive: all FRs, NFRs, constraints, dependencies, and edge cases documented. Traceability to stakeholders complete. |
| D3 | **Context and Motivation** | No problem statement or background. | Brief overview only (1-2 sentences). No "why now" or current-state analysis. | Problem statement present with current state and desired state. Stakeholders identified. | Clear problem statement, impact analysis, risk-if-not-addressed, and stakeholder mapping with priorities. | Full context: problem, impact, prior art, alternatives considered, success metrics, and connection to strategic objectives. |
| D4 | **Architecture and Design** | No design section or technical approach. | Brief notes ("use existing pattern") without specifics. | Architecture approach documented. Key components identified. At least one ADR referenced or created. | Component design with interfaces, data flow, and technology decisions justified via ADRs. Integration points documented. | Full architecture: component diagrams, interface contracts, data models, ADRs for every non-trivial choice, deployment topology, and failure modes. |
| D5 | **Test Coverage** | No test plan or test cases. | Test plan exists but lacks TC-### IDs or traceability to requirements. | TC-### IDs mapped to REQ-F-### for every FR. Test layers identified (unit/integration/E2E). Coverage target stated. | Complete traceability matrix. Gherkin scenarios with realistic data. Edge cases and error paths covered. Coverage target >= 80%. | Exhaustive: every FR and NFR has tests, boundary analysis complete, performance tests defined, regression strategy documented. |
| D6 | **Acceptance Criteria Quality** | No acceptance criteria or vague ("it should work"). | Present but not independently verifiable. Mixed with implementation details. | Numbered, independently verifiable criteria per FR. Each can be tested in isolation. | Precise criteria with expected inputs, outputs, and boundary conditions. Written in Given/When/Then or equivalent testable format. | Acceptance criteria are production-grade test specifications. Include happy path, error paths, edge cases, and performance bounds. |
| D7 | **Task Decomposition** | No task breakdown. | Tasks exist but lack traceability (no REQ-F-### or TC-### references). | TASK-### IDs with REQ and TC traceability. Epics and stories structured. SP estimates present. | Full breakdown: epics, stories, tasks with SP, dependencies, and wave/sprint assignments. Execution order documented. | Professional delivery plan: dependency graph, critical path identified, parallelization opportunities, risk buffers, and agent assignments. |
| D8 | **Dependencies and Constraints** | No dependencies section. | Dependencies named only ("requires Redis") without relationship type. | Dependencies documented with relationship type (blocks, extends, consumes). Constraints listed. | Full dependency graph with internal and external dependencies. Constraints justified. Risk assessment per dependency. | Comprehensive: dependency matrix, constraint rationale, fallback strategies, version pinning, and migration paths for breaking changes. |
| D9 | **Traceability Chain** | No traceability. IDs are inconsistent or missing. | Partial traceability: some requirements link to tests OR tasks, but chain is broken. | Requirement -> Test -> Task chain present for most items. TRACE comments specified. ID formats consistent. | Complete chain: every REQ links to TCs, every TC links to TASKs, TRACE comments mandated. Traceability matrix present. | Bidirectional traceability: forward (req -> test -> task -> code) and backward (code -> task -> test -> req). Gap analysis performed. |
| D10 | **CDR/ADR Governance** | No decision records referenced or created. | Decisions mentioned in prose but not formalized as ADR/PDR/CDR records. | At least one ADR per spec. Decisions reference requirements. Enforcement levels stated. | All non-trivial decisions recorded. CDRs include LLM-CONTEXT blocks. Enforcement levels (strict/recommended/informational) applied correctly. | Full governance: decisions indexed in decision-records.yaml, connected to specs, enforcement verified, and review protocol documented. |

---

## EARS Pattern Recognition Guide

When grading D1 (EARS Compliance), the rubric evaluator checks for these patterns:

| EARS Pattern | Keyword Structure | Use Case |
|---|---|---|
| **Ubiquitous** | `The system SHALL [action].` | Always-true behavior |
| **Event-Driven** | `WHEN [trigger] THEN the system SHALL [action].` | Response to event |
| **State-Driven** | `WHILE [state] the system SHALL [action].` | During condition |
| **Optional** | `WHERE [condition] the system SHALL [action].` | Configurable feature |
| **Unwanted** | `IF [condition] THEN the system SHALL [action].` | Error/exception handling |

**Compliance checks:**
- Every requirement MUST contain "SHALL" (uppercase).
- Every requirement MUST end with a period.
- Event-driven requirements MUST use WHEN...THEN structure.
- State-driven requirements MUST use WHILE prefix.
- Unwanted behavior requirements MUST use IF...THEN structure.
- No requirement should use "should", "might", "could", or "may" (ambiguous language).

---

## Scoring Rules

1. **Score 1-5 per dimension.** No zeros. Even a stub spec scores 1 on each dimension.
2. **N/A dimensions:** If a dimension genuinely does not apply to the artifact being graded (e.g., D7 Task Decomposition when grading requirements.md), score it 5 and mark "N/A — not applicable to this phase." The rubric measures completeness relative to what the artifact SHOULD contain.
3. **Phase-appropriate grading:** Not all dimensions apply equally to all phases. Use the Phase Applicability Matrix below.
4. **Evidence-based scoring:** Every score must cite specific evidence from the artifact (section name, requirement ID, or absence thereof).
5. **Err toward the lower score** when in doubt between two adjacent scores.

---

## Phase Applicability Matrix

| Dimension | requirements | design | test-plan | tasks |
|---|---|---|---|---|
| D1 EARS Compliance | **Primary** | Secondary | Secondary | Secondary |
| D2 Requirement Completeness | **Primary** | Secondary | Reference | Reference |
| D3 Context and Motivation | **Primary** | **Primary** | Reference | Reference |
| D4 Architecture and Design | N/A | **Primary** | Reference | Reference |
| D5 Test Coverage | Reference | Reference | **Primary** | Reference |
| D6 Acceptance Criteria Quality | **Primary** | Secondary | **Primary** | Secondary |
| D7 Task Decomposition | N/A | Reference | N/A | **Primary** |
| D8 Dependencies and Constraints | **Primary** | **Primary** | Secondary | **Primary** |
| D9 Traceability Chain | **Primary** | **Primary** | **Primary** | **Primary** |
| D10 CDR/ADR Governance | Reference | **Primary** | Reference | Reference |

**Legend:**
- **Primary:** This dimension is fully graded against the artifact. Full 1-5 scale.
- **Secondary:** Relevant but partial. Grade on what is present; absence is expected and not penalized below 3.
- **Reference:** Dimension checks that upstream artifacts are referenced, not that this artifact defines them. Score 3 minimum if references are present.
- **N/A:** Not applicable. Score 5 automatically.

---

## Grade Thresholds

| Grade | Score Range | Interpretation |
|---|---|---|
| **A** | 45-50 | Exemplary -- zero clarification needed. Artifact is implementation-ready. |
| **B** | 38-44 | Adequate -- 1-2 minor clarifications expected. Solid foundation for next phase. |
| **C** | 30-37 | Needs Work -- multiple gaps or ambiguities. Requires rework before proceeding. |
| **D** | 22-29 | Deficient -- significant rework needed. Major sections missing or incomplete. |
| **F** | Below 22 | Inadequate -- placeholder or stub. Not a usable specification artifact. |

---

## Review Tiers and Minimum Grades

| Tier | Criteria | Minimum Grade | Rubric Required? |
|---|---|---|---|
| **Lite** | S/M size, low risk, internal tooling | No minimum | No (rubric optional) |
| **Standard** | P1, M+ size, API/data model changes, or default | B (38+) | Yes -- CDR-V2-004 BLOCKING |
| **Full** | P0, L/XL size, security/pipeline/domain-critical | A (45+) | Yes -- CDR-V2-004 BLOCKING |

### Tier Detection

1. Check `.meta.json` for a `tier` field. If present, use it directly.
2. If `tier` field is absent, default to **Standard**.
3. Tier values are case-insensitive: `lite`, `Lite`, `LITE` all match.

### CDR-V2-004 Enforcement

```yaml
# LLM-CONTEXT — CDR-V2-004: Rubric Gate
enforcement_level: strict
must_use:
  - "Check rubric grade before approving Standard/Full tier specs"
must_not:
  - "Approve Standard tier without B grade (38+)"
  - "Approve Full tier without A grade (45+)"
on_fail: block
```

---

## Rubric Report Format

When `/rubric <phase>` is invoked, produce the following report:

```markdown
## Rubric Report: [phase]

**Spec:** [slug]
**Artifact:** [artifact file]
**Date:** [YYYY-MM-DD]
**Graded by:** Rubric Skill (automated)

### Per-Dimension Scores

| # | Dimension | Score | Applicability | Evidence |
|---|-----------|-------|---------------|----------|
| D1 | EARS Compliance | [1-5] | [Primary/Secondary/Reference/N/A] | [Specific evidence from artifact] |
| D2 | Requirement Completeness | [1-5] | ... | ... |
| D3 | Context and Motivation | [1-5] | ... | ... |
| D4 | Architecture and Design | [1-5] | ... | ... |
| D5 | Test Coverage | [1-5] | ... | ... |
| D6 | Acceptance Criteria Quality | [1-5] | ... | ... |
| D7 | Task Decomposition | [1-5] | ... | ... |
| D8 | Dependencies and Constraints | [1-5] | ... | ... |
| D9 | Traceability Chain | [1-5] | ... | ... |
| D10 | CDR/ADR Governance | [1-5] | ... | ... |

### Summary

**Total Score:** [X] / 50
**Grade:** [A-F]
**Tier:** [Lite/Standard/Full]
**Meets Tier Minimum:** [Yes/No]

### Improvement Recommendations

[List top 3 specific, actionable improvements to raise the grade]
```

---

## Grading Guidelines by Phase

### Grading requirements.md

Focus dimensions: D1 (EARS Compliance), D2 (Requirement Completeness), D3 (Context and Motivation), D6 (Acceptance Criteria Quality), D8 (Dependencies), D9 (Traceability).

Key checks:
- Every FR uses correct EARS pattern (SHALL is present, period at end).
- NFRs have measurable targets (no "fast" or "scalable" without numbers).
- Acceptance criteria are independently verifiable.
- Stakeholder traceability is present.
- No ambiguous language (should, might, could).

### Grading design.md

Focus dimensions: D3 (Context), D4 (Architecture and Design), D8 (Dependencies), D9 (Traceability), D10 (CDR/ADR Governance).

Key checks:
- At least one ADR referenced or created.
- Component design with interfaces documented.
- Technology decisions justified.
- Requirements referenced in design decisions.
- File manifest or modification list present.

### Grading test-plan.md

Focus dimensions: D5 (Test Coverage), D6 (Acceptance Criteria Quality), D9 (Traceability).

Key checks:
- TC-### IDs mapped to REQ-F-### for every FR.
- Test layers identified (unit, integration, E2E).
- Coverage target >= 80% stated.
- Gherkin scenarios with realistic data (if applicable).
- Traceability matrix complete.

### Grading tasks.md

Focus dimensions: D7 (Task Decomposition), D8 (Dependencies), D9 (Traceability).

Key checks:
- TASK-### IDs with REQ and TC traceability.
- Epic/story structure with SP estimates.
- Dependency graph and execution order.
- Wave/sprint assignment.
- Agent assignments present.

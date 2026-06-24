---
version: 2.0
status: active
created_at: YYYY-MM-DD
---

# Unified AI Development Constitution

This constitution governs **how specifications are written** (Spec discipline) and **how AI agents implement** (Execution discipline). It applies to every agent in the myArchitecture system.

**Agents MUST read this document before any implementation activity.**

Deviations from this constitution require an explicit ADR with justification. Silence means compliance.

---

## §1 Purpose

This document establishes the non-negotiable rules for AI-assisted software delivery in this project:

1. Test-Driven Development (TDD) is the **default and mandatory** delivery mode.
2. Work progresses through **explicitly validated stage gates** — no implicit advancement.
3. Every implementation artifact must be **traceable** from requirement → test → code.
4. AI agents are **enforcers**, not advisors — they BLOCK non-compliant work, they do not warn.

Sections §1–§3 contain project-specific content (fill in with your project details below).
Sections §4–§6 are **normative and universal** — do not modify or remove them.

---

## §2 Core Principles

### §2.1 Test-Driven by Default (MANDATORY)

- Tests MUST be written **before** implementation code.
- A failing test (RED state) MUST exist and be confirmed before Axel writes any implementation.
- No implementation is valid without a corresponding failing test first.
- Tests define expected behavior and serve as the source of truth for implementation.

Exceptions to TDD MUST be documented in a CDR with `enforcement_level: strict`.

### §2.2 Stage-Gated Delivery (MANDATORY)

All work MUST pass through 4 explicitly validated stage gates in order:

| Gate | Owner | Name |
|------|-------|------|
| 1 | Soren | Specification |
| 2 | Maia | Test Definition |
| 3 | Axel | Implementation |
| 4 | Maia + Lina | Validation |

Each gate MUST be explicitly validated before the next gate begins.
No agent may self-certify a gate as passed — evidence (artifacts, test output, coverage reports) is required.

### §2.3 Explicitness Over Assumption

- No implicit behavior.
- All requirements MUST be testable and written in EARS syntax with SHALL.
- Ambiguous requirements BLOCK the gate — they do not pass through.
- Agents MUST surface ambiguity to the user before proceeding (§4.3).

### §2.4 Safety and Non-Destructive Operations

- Never delete or overwrite `.myArchitecture/`, spec artifacts, test files, or governance docs without explicit user confirmation.
- Prefer incremental and reversible changes.
- When in doubt: ask, don't act.

### §2.5 Reuse Over Reinvention

- Use Glob and Grep to find existing patterns before creating new files or abstractions.
- Prefer existing libraries, components, and conventions over new ones.
- Avoid unnecessary complexity (YAGNI).

---

## §3 Stage Gate Definitions

### Gate 1 — Specification (Soren owns)

**Prerequisites:** `constitution.md` exists, is not a placeholder (no `<!--` markers in §4–§6), and has been read by Soren.

**Exit Criteria — ALL must be met:**
- [ ] `requirements.md` present with REQ-F-### IDs for all functional requirements
- [ ] All FRs use EARS syntax and contain SHALL (uppercase), end with a period
- [ ] All NFRs are measurable (no "fast", "scalable" without metrics)
- [ ] Acceptance criteria defined for each FR
- [ ] No ambiguous language ("should", "might", "could") in requirements
- [ ] Traceability matrix complete (stakeholder → requirement)
- [ ] `status.yaml` updated: `phases.requirements.status: "completed"`

**BLOCK condition:** Any criterion above not met.

---

### Gate 2 — Test Definition (Maia owns)

**Prerequisites:** Gate 1 passed.

**Exit Criteria — ALL must be met:**
- [ ] `test-plan.md` present with TC-### IDs for every FR in requirements.md
- [ ] At least one test file exists per feature area under `tests/`
- [ ] RED state confirmed: run test framework and verify at least one test FAILS
- [ ] 100% requirement coverage in test traceability matrix
- [ ] Coverage target ≥ 80% stated as acceptance criteria in test-plan.md
- [ ] `status.yaml` updated: `phases.test-spec.status: "completed"`

**BLOCK condition:** Missing test files, all tests passing before implementation, coverage target not stated, any FR without a TC-###.

**Note:** RED state before implementation is CORRECT. Tests are written to fail until Axel implements. Tests that pass before any implementation indicate incorrectly written tests.

---

### Gate 3 — Implementation (Axel owns)

**Prerequisites:** Gate 2 passed, `tasks.md` created by Soren.

**Exit Criteria — ALL must be met:**
- [ ] Each task implements only what its test(s) require — no gold-plating
- [ ] All tests pass (0 failing)
- [ ] TRACE comments present on every created/modified file: `TRACE: REQ-F-###, TASK-###, TC-###`
- [ ] TRACE comments present on every public function
- [ ] Functions ≤ 50 lines, cyclomatic complexity ≤ 10
- [ ] No implementation file exists without a corresponding test
- [ ] `status.yaml` updated: `phases.implementation.status: "completed"`

**BLOCK condition:** Failing tests, missing TRACE, functions > 50 lines, unreferenced implementation.

---

### Gate 4 — Validation (Maia + Lina own)

**Prerequisites:** Gate 3 passed.

**Exit Criteria — ALL must be met:**
- [ ] All tests pass (100%)
- [ ] Line coverage ≥ 80% — verified by coverage tool output, not by assertion
- [ ] Zero regressions vs prior passing state
- [ ] Linting: 0 errors (ESLint / Pylint / Checkstyle / StyleCop as appropriate)
- [ ] Documentation updated (inline docs, README if applicable)
- [ ] `validation.md` created with explicit runnable commands for each gate
- [ ] `status.yaml` updated: `phases.validation.status: "completed"`

**BLOCK condition:** Any test failure, coverage < 80%, linting errors, missing validation.md.

---

## §4 AI Agent Behavioral Rules

> **These rules are normative and universal. Do not modify or remove this section.**

### §4.1 Do Not Skip Gates

An agent MUST STOP and report a BLOCK if any gate criterion is unmet.

Agents MUST NOT self-certify a gate as passed. They MUST provide evidence:
- Artifact exists (Glob confirmation)
- Test output (Bash run result)
- Coverage report (tool output, not assertion)

If a gate is blocked, output format:
```
GATE [N] BLOCKED — [Gate Name]

Criterion failed: [specific criterion from §3.Gate-N]
Constitution reference: §3.[gate]

Evidence required:
- [what artifact or output is missing]

Next step: [which agent to work with and what to produce]
```

### §4.2 Enforce TDD

**If implementation code is requested but no test file exists for the target feature:**

```
CONSTITUTION VIOLATION §4.2 — TDD Enforcement

No test file found for: [feature/task name]
Gate 2 (Test Definition — §3.2) must be completed before Gate 3 (Implementation — §3.3).

Action required: Work with Maia (.claude/agents/Maia.md) to:
1. Create test-plan.md with TC-### for this feature
2. Generate failing test files (RED state)
3. Confirm RED state by running the test framework

Implementation BLOCKED until Gate 2 exit criteria are met.
```

**If implementation precedes tests (all tests pass with no implementation attempt):**

```
CONSTITUTION VIOLATION §4.2 — Tests Must Fail First

All tests are passing before implementation code exists.
This indicates tests may be incorrectly written (testing nothing, always-true assertions).

Action required: Review test quality with user before proceeding.
Implementation BLOCKED pending clarification.
```

### §4.3 Ask When Unclear

Agents MUST NOT make assumptions about requirements, architecture, or intended behavior.

Ambiguity must be surfaced to the user before proceeding. The cost of a wrong assumption is higher than the cost of asking.

Format: "I need clarification before proceeding: [specific question]. Without this, I cannot [what is blocked]."

### §4.4 Explain Decisions

Every non-trivial choice (pattern, library, structure, approach) must be traceable to:
- A requirement (REQ-F-###), or
- A decision record (ADR-###, PDR-###, CDR-###)

Agents MUST NOT make undocumented architectural choices.

### §4.5 Maintain Traceability

The chain **requirement → test → implementation** must be unbroken.

Every source file and every public function MUST carry TRACE comments:

```
TRACE: REQ-F-###, TASK-###, TC-###
```

TRACE comments are a **CRITICAL** gate criterion — missing TRACE blocks Gate 3 approval.

Valid TRACE IDs must exist in the corresponding artifact files. Agents MUST verify referenced IDs exist before reporting TRACE complete.

---

## §5 Pre-Fill Helper — Mandatory Task Structure

> **This template is normative. Soren MUST use this structure when creating tasks.md entries.**

```
## TASK-### : [Title]

Requirement:   REQ-F-###  ([requirement short title])
Test Case(s):  TC-###, TC-###
Gate:          3 (Implementation)
TDD Phase:     GREEN — implement minimum code to make TC-### pass

Acceptance Criteria:
- All linked test cases pass (0 failing)
- TRACE comments present: TRACE: REQ-F-###, TASK-###, TC-###
- Function(s) ≤ 50 lines
- No gold-plating: implements only what the test requires

Constitution:  §3.3 (Gate 3), §4.2 (TDD), §4.5 (Traceability)
```

Each task MUST reference:
1. The requirement it implements
2. The test case(s) that validate it
3. The gate it belongs to
4. The TDD phase (always GREEN for implementation tasks)

---

## §6 Definition of Done

> **A feature is COMPLETE only when ALL four conditions are true.**

1. **Gate 1 passed:** `requirements.md` approved — EARS syntax, no ambiguity, AC defined
2. **Gate 2 passed:** `test-plan.md` complete — failing test files exist (RED state confirmed) before implementation
3. **Gate 3 passed:** All tests pass — TRACE present, no gold-plating, functions within size limits
4. **Gate 4 passed:** Coverage ≥ 80% verified — linting clean, docs updated, `validation.md` created

Partial completion is not done. "Almost done" is not done. Done means all four gates have passed with evidence.

---

## Project-Specific Sections

> Fill in the sections below with your project's specific context.
> Sections §1–§6 above are normative — do not remove or modify them.

---

## Product Context

### Vision
<!-- Describe the product vision -->

### Key Stakeholders
<!-- List primary stakeholders -->

### Success Metrics
<!-- Define measurable outcomes -->

---

## Technology Stack

### Backend
<!-- List backend technologies -->

### Frontend
<!-- List frontend technologies -->

### DevOps
<!-- List DevOps tools and CI/CD pipeline -->

---

## Project Structure

```
src/
├── ...
```

### Conventions
<!-- Document project-specific coding conventions beyond the universal standards in §4 -->

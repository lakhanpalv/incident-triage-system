---
version: 2.0
status: active
created_at: 2026-06-22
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

## Product Context

### Vision

The Incident Triage System is a **decision intelligence layer for incident management** — not a chatbot, LLM demo, or generic agent framework. It ingests heterogeneous incident signals (logs, alerts, tickets), evaluates severity, identifies probable root causes, recommends remediation actions, and routes incidents to appropriate teams with human-in-the-loop oversight.

The system reduces:
- **Mean Time to Triage (MTTT)** — structured AI-assisted first pass in under 2 seconds
- **Mean Time to Resolution (MTTR)** — confident severity classification and root cause scoping delivered to responders
- **Cognitive load on engineers during outages** — consistent, traceable decisions instead of ad-hoc expert judgment

This is also a structured personal learning vehicle for: agentic system design, failure-first engineering, HITL systems, evaluation-driven development, MCP-style memory orchestration, and Azure-based deployment patterns.

**Core principle:** Optimize for correctness of decisions under uncertainty, not for fluency of responses.

### Target Users

- SRE / DevOps engineers
- Incident commanders
- Platform engineering teams
- Support operations teams

### Non-Goals

- Fully autonomous production remediation
- Replacing human incident responders
- Generic conversational AI
- Multi-product incident correlation across companies (early phases)
- Real-time production integration in early phases

### System Runtime Constraints

The following 11 rules govern the incident triage runtime. They are non-negotiable and apply to all code, prompts, and system components built for this project. Any violation is treated as a system design failure.

| Rule | Description |
|------|-------------|
| 1. Schema Supremacy | All inputs and outputs MUST conform to defined schemas. No free-form text in agent communication. Schema validation is mandatory at every boundary. |
| 2. Orchestrator Authority | Only the orchestrator controls state transitions. Agents are stateless and cannot modify global state. No agent may call another agent directly. |
| 3. Deterministic Execution | The system must behave predictably for identical inputs. Randomness must be controlled or logged. Outputs must be reproducible. |
| 4. Evaluation Before Optimization | No optimization is allowed without evaluation metrics. Performance must be measured before improvement attempts. Synthetic data must exist before tuning. |
| 5. Explicit Uncertainty Handling | Every decision must include a confidence score and reasoning trace. Low confidence must trigger fallback or escalation. |
| 6. Human-in-the-Loop Safety | High-risk decisions (Sev0/Sev1 + High urgency) must require human approval. System must support override and audit. Human feedback must be captured. |
| 7. Observability by Default | Every decision must be logged. Every state transition must be traceable. Failures must be diagnosable. |
| 8. Failure as First-Class Citizen | Failures must be handled explicitly. No silent failures allowed. Fallback paths must always exist. |
| 9. No Hidden Logic | All decision-making logic must be visible. Prompts must be version-controlled. Reasoning must be inspectable. |
| 10. System Over Prompts | System design takes precedence over prompt engineering. Architecture decisions outweigh prompt tweaks. |
| 11. Incremental Complexity | System must evolve in layers. No premature optimization. No over-engineering early phases. |

### Success Metrics

| Metric | Target |
|--------|--------|
| Severity classification accuracy | ≥ 85% |
| Root cause correctness | ≥ 70% |
| Schema adherence | 100% |
| Unhandled pipeline failures | Zero |
| Total triage latency | < 2 seconds end-to-end |

---

## Technology Stack

### Backend

- **Language:** Python 3.10+
- **LLM Provider:** Azure OpenAI (GPT-4) — enterprise compliance, private endpoint deployment
- **Runtime:** Azure Functions (HTTP trigger + Durable Functions for state machine) — serverless, scales to zero, event-driven
- **Schema Validation:** Pydantic — schema-first, catches LLM hallucinations at every boundary
- **Testing:** pytest
- **Ingestion:** Azure Event Hub — high-throughput decoupled streaming, buffers high-volume alert spikes
- **State Store:** Azure Cosmos DB — low-latency reads, JSON-native; collections: `incidents`, `agent_outputs`, `decision_traces`, `evaluation_results`
- **Observability:** Azure Application Insights — native to Azure Functions; tracks latency per agent, token usage, failure rates, schema validation failures, state transition logs
- **API Gateway:** Azure API Management — single external entry point

### Frontend

- **HITL Dashboard:** Azure Web App (React or lightweight equivalent) — displays incident summary, agent reasoning, and exposes approve / override / escalate actions
- **Integration:** Durable Function pauses at `HITL_GATE` state; resumes on human input event

### DevOps

- **CI/CD:** Azure DevOps Pipeline or GitHub Actions
- **Evaluation pipeline:** Synthetic incident generator → full agent pipeline → comparison vs ground truth → evaluation scorecards + regression alerts
- **Security:** Azure Managed Identity for all services; role-based access for HITL dashboard; audit logs in immutable Blob Storage with retention lock
- **Scaling:** Event Hub partitions + Durable Functions scale-out + stateless agent execution; LLM rate limiting layer with queue-based backpressure

---

## Project Structure

```
incident-triage-system/
├── docs/
│   ├── 00_strategy/          # Vision, scope, positioning
│   ├── 01_requirements/      # FR/NFR artifacts
│   ├── 11_implementation/    # Architecture docs (azure_agent_runtime_architecture.md)
│   └── 99_schemas/           # Canonical JSON schemas (source of truth for all agent I/O)
│       ├── incident.schema.json
│       ├── classification.schema.json
│       ├── diagnosis.schema.json
│       ├── recommendation.schema.json
│       ├── routing.schema.json
│       ├── decision.schema.json
│       ├── synthetic_incident.schema.json
│       └── ground_truth.schema.json
├── .myArchitecture/          # myArchitecture governance scaffolding
│   ├── steering/             # constitution.md, decision-records.yaml
│   └── specs/                # Per-feature spec folders (requirements, design, tests, tasks)
├── .claude/                  # Agent framework
│   ├── agents/               # Agent persona definitions (Soren, Maia, Axel, Paulo, etc.)
│   ├── docs/                 # system-context.md, data-guide.md, process-flow.md, quirks.md
│   └── templates/            # Steering and spec templates
├── synthetic_data/           # Generated incident datasets with ground truth labels
├── tests/                    # pytest test suite (mirrors src/ structure)
├── src/                      # Implementation (populated phase by phase)
│   ├── agents/               # Classification, Diagnosis, Recommendation, Routing agents
│   ├── orchestrator/         # runtime_handle_incident() state machine
│   ├── schemas/              # Pydantic models (generated from docs/99_schemas/)
│   └── evaluation/           # Evaluation harness and scoring
├── constitution.md           # System runtime rules (11 non-negotiable constraints)
├── build-plan.md             # Phased build plan and success criteria
└── CLAUDE.md                 # Agent operating guide
```

### Conventions

**Schema-first:** All new agent inputs and outputs MUST have a JSON schema defined in `docs/99_schemas/` before any implementation begins. Pydantic models in `src/schemas/` are derived from these canonical schemas — never the reverse.

**Orchestrator as single authority:** All state transitions occur inside `runtime_handle_incident()` in `src/orchestrator/`. No agent may call another agent or mutate shared state directly.

**Agent statelessness:** Each agent function accepts a validated input schema and returns a validated output schema. No side effects. No global state reads or writes.

**Evaluation gate:** No phase advances without a passing evaluation run. Synthetic data in `synthetic_data/` must exist and evaluation metrics must be computed before the next phase begins.

**Observability by default:** Every agent call logs: `incident_id`, `agent_name`, `input_hash`, `output_schema_valid`, `confidence`, `latency_ms`, `token_usage`. This is non-negotiable regardless of environment (local dev, CI, production).

**Separation of concerns:**

| Layer | Responsibility |
|-------|----------------|
| `docs/99_schemas/` | Contracts — what data looks like |
| `src/agents/` | Decisions — classification, diagnosis, recommendation, routing |
| `src/orchestrator/` | Control flow — `runtime_handle_incident()` owns all state transitions |
| `src/evaluation/` | Correctness — golden inputs, ground truth, regression gates |
| `.myArchitecture/specs/` | Development artifacts — requirements, design, test plans, tasks |

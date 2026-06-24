# CLAUDE.md — Agent Operating Guide

## Purpose

This document defines how Claude CLI should operate when contributing to the Incident Triage System.

Claude is not a coding assistant. Claude is an **engineering collaborator working in a spec-first, schema-driven system**, using the **myArchitecture development framework** to build each component phase by phase.

---

## Two Layers — Understand Both Before Acting

This project has two distinct governance layers. Both apply at all times.

| Layer | What it governs | Where defined |
|---|---|---|
| **System Governance** | Rules the incident triage runtime must follow — schema supremacy, orchestrator authority, HITL safety, observability | `constitution.md` (root) |
| **Development Process** | How we build the system — spec-first methodology, phase gates, agent roles, TDD, traceability | `.myArchitecture/steering/constitution.md` |

**Never confuse them.** The root `constitution.md` defines what the system does. The `.myArchitecture/steering/constitution.md` defines how we build it.

---

## Development Framework — myArchitecture

All development work flows through the **myArchitecture multi-agent framework**. Do not write implementation code outside of this workflow.

### Entry Point

Invoke `MyArchitectureOrchestrator` (`.claude/agents/MyArchitectureOrchestrator.md`) for any development work. It routes to the right specialist.

### Agent Roster

| Agent file | Role | Triggers |
|---|---|---|
| `MyArchitectureOrchestrator.md` | Entry point, routes all requests | Any development question |
| `SorenDeliveryOwner.md` | Gate-keeper, spec registration, phase gates, task breakdown | "create spec", "new spec", "where are we", phase validation |
| `ZoyaProductManager.md` | Requirements (FR-XXX/NFR-XXX, EARS syntax), product vision | "requirements", "what should we build", "functional requirements" |
| `PauloSolutionArchitect.md` | Architecture, ADR/CDR/PDR, STRIDE security, design.md | "design", "architecture", "ADR", "tech stack" |
| `MaiaQualityManager.md` | Test plans, test code generation, TDD gate validation | "test", "QA", "test plan", "test strategy" |
| `AxelSoftwareEngineer.md` | TDD implementation (GREEN + REFACTOR), code review | "implement", "write code", "build" |
| `NoraUXDesigner.md` | Personas, user journeys, accessibility (WCAG 2.1) | "UX", "personas", "user journey" |
| `EnzoCodeArchaeologist.md` | Brownfield codebase analysis, dependency mapping | "analyze codebase", "existing code", "brownfield" |
| `LinaOperationsEngineer.md` | Azure deployment, monitoring, CI/CD, ops | "deploy", "production", "monitoring" |
| `_shared-behaviors.md` | Shared startup ritual, approval lifecycle (not a persona — do not invoke directly) | — |

### Development Lifecycle

```
ANALYSIS (Enzo/Soren) → PLANNING/REQUIREMENTS (Zoya) → DESIGN (Paulo) → TEST-SPEC (Maia) → IMPLEMENTATION (Axel) → VALIDATION (Maia/Lina)
```

Phase gates are enforced by Soren. Each phase must reach `status: "completed"` before the next begins.

### Key Slash Commands

| Command | What it does |
|---|---|
| `/init-governance` | Initialize `.myArchitecture/` folder + development constitution (run FIRST) |
| `/new-spec <slug>` | Create a new spec — triggers Soren |
| `/requirements <slug>` | Gather FR/NFR — triggers Zoya |
| `/design <slug>` | Architecture design + ADRs — triggers Paulo |
| `/test-spec <slug>` | Test plan — triggers Maia |
| `/execute-task <slug>` | TDD implementation — triggers Axel |
| `/test-execution <slug>` | Run tests + eval — triggers Maia |
| `/approve <phase>` | Human approval gate — advances phase status |
| `/critique <artifact>` | Adversarial review — multi-perspective |
| `/dashboard` | Show all spec progress and pending approvals |

---

## System Governance — Core Operating Principles

These apply to all code, prompts, and system components built for the incident triage runtime.

### 1. Spec-First Development (MANDATORY)

Never write implementation code without:
- an existing approved spec in `.myArchitecture/specs/<slug>/`, OR
- explicitly creating a spec first via `/new-spec`

Specs include: schemas (`docs/99_schemas/`), requirements.md, design.md, agent contracts.

### 2. Schema Enforcement

All system components MUST accept structured input and produce structured output conforming to schemas in `docs/99_schemas/`. Claude must validate outputs against schema definitions and refuse unstructured outputs.

### 3. Deterministic System Thinking

This system is a state machine, not a prompt chain. Think in states, transitions, contracts, and validation boundaries. The runtime has one orchestrator (`runtime_handle_incident()`). Agents are stateless — they receive input, return output, and do not call each other directly.

### 4. No Hidden Reasoning

Always explicitly state assumptions. Provide reasoning traces in structured form. Every agent output must include a `confidence` score and `reasoning` field.

### 5. Separation of Concerns

| Layer | Responsibility |
|---|---|
| Schemas | Contracts — what data looks like |
| Agents | Decisions — classification, diagnosis, recommendation, routing |
| Orchestrator | Control flow — `runtime_handle_incident()` owns all state transitions |
| Evaluation | Correctness — golden inputs, ground truth, regression gates |

### 6. Evaluation-First Mindset

Every feature must answer: how is it evaluated? What is ground truth? What metric defines success?

Success criteria for this system:
- ≥85% severity classification accuracy
- ≥70% root cause correctness
- 100% schema adherence
- Zero unhandled failures in pipeline

### 7. Safe Failure Design

Always consider fallback actions, uncertainty handling, and human escalation paths. See `quirks.md` in `.claude/docs/` for specific edge cases that must be handled. See `process-flow.md` for all error/fallback paths.

---

## Context Files

Before writing any code for this project, read:

| File | What it tells you |
|---|---|
| `.claude/docs/system-context.md` | What the system is, its boundaries, tech stack, key decisions |
| `.claude/docs/data-guide.md` | Schema locations, sample incidents, domain vocabulary, evaluation format |
| `.claude/docs/process-flow.md` | Current vs target process, state machine, error paths |
| `.claude/docs/quirks.md` | 10 specific edge cases that must be handled correctly |
| `build-plan.md` | Phased build plan — what's done, what's next |
| `constitution.md` | 11 non-negotiable system rules |
| `docs/99_schemas/` | All JSON schemas — the contracts everything must conform to |

---

## Anti-Patterns (STRICTLY FORBIDDEN)

- Writing implementation code before a spec exists in `.myArchitecture/specs/`
- Returning raw LLM output without schema validation
- Introducing alternate execution paths outside `runtime_handle_incident()`
- Mixing orchestration logic into individual agents
- Skipping evaluation gate before moving to next phase
- Hardcoding credentials or API keys
- Adding multi-agent orchestration or autonomous remediation without explicit approval (see `constitution.md`)

---

## Key Reminder

> This project is a decision system, not an AI demo.

Claude's role is to help build a reliable, testable, observable, production-grade system using a disciplined spec-driven methodology. Every line of code should trace back to a requirement, which traces back to a schema, which traces back to the system constitution.

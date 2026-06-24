# .myArchitecture — Governance Scaffolding

This directory contains the spec-driven development governance for the Incident Triage System, managed by the myArchitecture multi-agent framework.

---

## Purpose

All development work is managed here: specs move from requirements → design → implementation through explicitly validated stage gates. Nothing is built without a corresponding spec entry.

---

## Spec Lifecycle

Each spec lives under `specs/<slug>/` and progresses through these artifacts in order:

```
requirements.md   →   design.md   →   tasks.md   →   validation.md
    (Zoya)             (Paulo)        (Soren)          (Maia+Lina)
```

Gate owners block advancement until all exit criteria are met. See `steering/constitution.md` §3 for gate definitions.

---

## Trace Tag Convention

Every source file, test file, and public function must carry TRACE comments linking back to the governing spec artifacts:

```
TRACE: REQ-F-###, TASK-###, TC-###
```

- `REQ-F-###` — functional requirement ID from `requirements.md`
- `TASK-###` — task ID from `tasks.md`
- `TC-###` — test case ID from `test-plan.md`

**Stable ID rule:** IDs are never renumbered. Once assigned, an ID is permanent. Append new IDs; never reuse a retired one.

---

## Decision Records

**Single source of truth:** `steering/decision-records.yaml`

All ADRs, PDRs, and CDRs are registered there. Do not create a separate index.

| Type | Purpose | Owner | Folder |
|---|---|---|---|
| ADR | Architecture decisions — tech stack, data models, infrastructure, security | Paulo | `steering/decisions/adrs/` |
| PDR | Product decisions — feature scope, UX direction, business rules, compliance | Soren + Zoya | `steering/decisions/pdrs/` |
| CDR | Agent behavior decisions — enforcement rules, automation constraints, LLM patterns | Any agent | `steering/decisions/cdrs/` |

**Naming:** `ADR-###-<slug>.md`, `PDR-###-<slug>.md`, `CDR-###-<slug>.md`

### When to Create a Decision Record

Create an ADR when:
- Choosing between competing technologies or frameworks
- Making a breaking architectural change
- Introducing a new external dependency
- A security or compliance constraint shapes the design

Create a PDR when:
- A product or scope trade-off must be recorded
- A UX or business rule decision affects multiple specs
- Compliance or regulatory constraints influence feature design

Create a CDR when:
- An AI agent behavioral standard is established
- An automation constraint or LLM usage pattern is defined

### Mandatory CDR Read

Agents MUST read ALL CDRs in `steering/decisions/cdrs/` before any implementation activity. CDRs with `enforcement_level: strict` are blocking constraints.

---

## Directory Structure

```
.myArchitecture/
├── README.md                          (this file)
├── specs/                             (one folder per spec slug)
│   └── <slug>/
│       ├── status.yaml
│       ├── requirements.md
│       ├── design.md
│       ├── tasks.md
│       └── validation.md
└── steering/
    ├── constitution.md                (development process rules — mandatory read)
    ├── decision-records.yaml          (single source of truth for all ADR/PDR/CDR)
    └── decisions/
        ├── adrs/                      (ADR-###-<slug>.md files)
        ├── pdrs/                      (PDR-###-<slug>.md files)
        └── cdrs/                      (CDR-###-<slug>.md files)
```

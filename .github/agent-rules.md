# Agent Rules — Incident Triage System

## Purpose

This document defines **mandatory constraints for AI coding agents** interacting with this repository.

The Incident Triage System is designed as a **controlled AI-assisted operational tool**, not an experimental AI playground. Agents must prioritize **system reliability, safety, and predictability** over feature expansion.

Violating these rules may introduce operational risks or degrade system reliability.

---

# Core Development Rules

## Rule 1 — Schema Validation is Mandatory

All LLM outputs must pass validation using the Pydantic models defined in:

```
domain/models.py
```

Agents must never allow raw LLM outputs to be returned directly from the system.

Required workflow:

```
LLM Output
    ↓
JSON Parsing
    ↓
Schema Validation
    ↓
Canonical Output
```

If schema validation fails, the system must return a safe failure response.

---

## Rule 2 — Preserve the Single Runtime Orchestrator

All system execution must pass through:

```
runtime_handle_incident()
```

Agents must **not introduce alternate execution paths** or bypass the orchestrator.

The orchestrator ensures:

- consistent behavior
- telemetry capture
- policy enforcement
- evaluation compatibility

---

## Rule 3 — Prompt Changes Require Evaluation

Prompts are located in:

```
prompts/
```

Agents may modify prompts only if:

1. JSON output format remains consistent
2. schema fields remain unchanged
3. regression tests pass

Prompt modifications must always be validated with the evaluation framework.

---

## Rule 4 — Evaluation Framework Must Remain Functional

Evaluation files are located in:

```
eval/
```

Agents must not remove or disable:

- golden input datasets
- assertion tests
- adversarial tests
- regression runner

Before committing behavioral changes, agents should run:

```
python eval/run_regression.py
```

---

# Log Query Safety Rules

The system includes a controlled log query mechanism.

Agents must follow these restrictions.

### Allowed

- parameterized query templates
- predefined query registries
- validated query rendering

### Forbidden

- free-form LLM-generated queries
- arbitrary query execution
- runtime query injection
- queries constructed directly from user input

Log queries must pass validation before execution.

---

# LLM Usage Constraints

Agents must follow these guidelines when working with the LLM layer.

### Required

- structured JSON outputs
- deterministic evaluation mode support
- temperature control

### Forbidden

- streaming responses
- uncontrolled prompt generation
- multi-step agent reasoning chains
- autonomous tool execution

The LLM is used **only for structured triage analysis**.

---

# Feature Restrictions

Agents must **not introduce the following capabilities** without explicit human approval.

## Forbidden Features

### Multi-Agent Architectures

Do not introduce:

- planner agents
- tool agents
- autonomous agent loops

The system is intentionally designed as **single-agent orchestration**.

---

### Autonomous Remediation

The system must **never modify infrastructure automatically**.

Forbidden actions include:

- restarting services
- executing runbooks
- modifying deployments
- changing cloud resources

The system performs **triage analysis only**.

---

### External Tool Execution

Agents must not add external tools capable of modifying systems.

Examples:

- shell execution
- infrastructure automation
- cloud resource manipulation

---

# Repository Integrity Rules

Agents must preserve the existing repository structure.

```
domain/
infrastructure/
prompts/
eval/
telemetry_schema/
```

New files should be placed in appropriate directories.

Agents should avoid:

- moving core files
- renaming core modules
- introducing unrelated directories

---

# Environment Configuration Rules

Secrets and configuration must remain external.

Allowed sources:

```
.env
local.settings.json
environment variables
```

Agents must **never hardcode credentials or API keys**.

---

# Safe Code Change Guidelines

Agents should follow these practices.

### Prefer Small Changes

Large architectural changes increase the risk of regressions.

### Maintain Backward Compatibility

Existing schema outputs must remain stable unless explicitly updated.

### Avoid Hidden Side Effects

Functions should remain deterministic and predictable.

### Add Documentation

New features should include clear documentation.

---

# Testing Guidelines

Agents should validate system behavior using the following methods.

## Local Function Runtime

Start the Azure Function locally:

```
func start
```

## Example Request

```
POST http://localhost:7071/api/triage
```

Example payload:

```
{
  "input_text": "Payment service latency spike detected"
}
```

Agents should verify:

- valid schema output
- appropriate severity classification
- correct escalation behavior

---

# Incident Triage Scope

The system performs **incident triage enrichment only**.

It does NOT perform:

- automated remediation
- infrastructure modification
- alert suppression
- operational automation

Agents must preserve this boundary.

---

# Guiding Principle

When modifying this repository, agents should follow this rule:

> Prefer reliability, clarity, and safety over experimentation.

The system should behave as a **predictable operational service**, not an experimental AI workflow.

---

# If Unsure

If a proposed change may affect:

- system architecture
- evaluation framework
- triage policies
- log query safety

the agent should **avoid implementing the change automatically** and instead suggest the modification for human review.
# Incident Triage System — Architecture (Entry-Point Summary)

> **Authority notice:** This is a high-level entry-point summary written before the numbered doc structure existed.
> Canonical architecture documentation is in:
> - [`docs/02_system_design/orchestration.md`](02_system_design/orchestration.md) — state machine and orchestration model
> - [`docs/11_implementation/azure_agent_runtime_architecture.md`](11_implementation/azure_agent_runtime_architecture.md) — full Azure deployment architecture
>
> If this file and the numbered docs conflict, the numbered docs are authoritative.

---

# Incident Triage System — Architecture

## 1. Architectural Overview

The Incident Triage System is designed as a **modular AI-assisted triage service** that converts unstructured incident descriptions into structured triage decisions.

The architecture emphasizes:

- **Separation of concerns**
- **Schema-first system design**
- **Evaluation-driven development**
- **Human-in-the-loop safeguards**
- **Deterministic runtime behavior**

The system is implemented as an **Azure Function-based service** that exposes a REST API and orchestrates a structured runtime pipeline involving LLM inference, schema validation, and policy evaluation.

---

# 2. System Architecture

The system follows a layered architecture separating infrastructure, orchestration, domain logic, and evaluation.

```
External Systems
(ServiceNow / Alerting Systems / Monitoring)

        │
        ▼

API Layer
Azure Function Endpoint
POST /triage

        │
        ▼

Runtime Orchestrator
runtime_handle_incident()

        │
        ▼

LLM Processing Layer
Azure OpenAI

        │
        ▼

Schema Validation
(Pydantic Models)

        │
        ▼

Policy Engine
(Human-in-the-Loop Evaluation)

        │
        ▼

Structured Triage Output
(JSON Response)
```

Each stage in the architecture has clearly defined responsibilities to ensure maintainability and evaluation consistency.

---

# 3. Runtime Execution Flow

The core execution flow of the system is orchestrated by a single runtime entry point.

### Primary Runtime Function

```
runtime_handle_incident(payload)
```

### Runtime Flow

```
Receive Incident Payload
        │
        ▼
Input Parsing
        │
        ▼
Prompt Construction
        │
        ▼
LLM Inference (Azure OpenAI)
        │
        ▼
JSON Parsing
        │
        ▼
Schema Validation
        │
        ▼
HITL Policy Evaluation
        │
        ▼
Structured Output Generation
        │
        ▼
HTTP Response
```

This execution pipeline ensures that every request goes through the **same deterministic system behavior**.

---

# 4. Component Responsibilities

## 4.1 API Layer

The API layer exposes the service to external systems.

Technology:
- Azure Functions
- HTTP trigger

Endpoint:

```
POST /triage
```

Responsibilities:

- Accept incident payload
- Perform request parsing
- Invoke runtime orchestrator
- Return structured response

This layer intentionally contains **minimal logic** to keep runtime behavior centralized.

---

# 4.2 Runtime Orchestrator

The runtime orchestrator coordinates all processing stages.

Primary responsibilities:

- Input validation
- Prompt preparation
- LLM invocation
- Schema normalization
- Policy evaluation
- Response generation

Key design principle:

> All system execution paths must pass through the runtime orchestrator.

This ensures consistent behavior across:

- production runtime
- evaluation harness
- integration tests

---

# 4.3 LLM Processing Layer

The LLM layer performs semantic analysis of incident descriptions.

Model provider:

Azure OpenAI

Capabilities used:

- incident summarization
- signal extraction
- risk identification
- severity classification
- urgency classification
- triage outcome generation

LLM responses are expected to return **JSON structured outputs**.

Prompt templates guide the model to produce consistent results.

---

# 4.4 Prompt Layer

Prompt templates are stored separately from code.

Example location:

```
prompts/incident_triage_system_v1.txt
```

Prompt responsibilities:

- define incident triage reasoning instructions
- enforce structured JSON responses
- provide classification guidelines
- reduce model ambiguity

Prompt versioning enables:

- evaluation stability
- prompt experimentation
- regression testing

---

# 4.5 Domain Model Layer

The domain layer defines the **canonical structure of incident triage outputs**.

Implemented using **Pydantic models**.

Example fields include:

- incident_id
- incident_summary
- description
- primary_signals
- risks_or_unknowns
- severity
- urgency
- triage_outcome
- timestamp

The domain model ensures that the system produces **consistent machine-readable outputs**.

---

# 4.6 Schema Validation Layer

LLM outputs are validated using strict schema enforcement.

Validation process:

1. Parse JSON returned by the model
2. Validate using Pydantic
3. Normalize using:

```
model_dump()
```

Benefits:

- guarantees consistent output format
- prevents schema drift
- removes unexpected fields

This step is critical for **LLM reliability**.

---

# 4.7 Human-in-the-Loop Policy Engine

The policy engine evaluates whether a triage decision requires human intervention.

Policy inputs:

- incident severity
- urgency classification
- triage outcome
- signal completeness

Possible HITL states:

| Mode | Description |
|-----|-------------|
| blocking | requires human approval |
| non_blocking | notify human but continue |
| degraded | operate with restrictions |
| autonomous | no human involvement required |

Example escalation rule:

```
severity in {Sev0, Sev1}
AND
urgency in {High, Critical}
```

This layer introduces **safety control into the AI decision pipeline**.

---

# 4.8 Telemetry Layer

The telemetry layer captures runtime execution information.

Telemetry fields may include:

- run_id
- model name
- token usage
- inference latency
- validation status
- escalation decisions

Telemetry enables:

- system debugging
- runtime monitoring
- performance analysis
- evaluation traceability

Telemetry schemas are defined in:

```
telemetry_schema/
```

---

# 4.9 Evaluation Layer

Evaluation assets are stored in the **eval directory**.

Structure:

```
eval/
 ├── golden_inputs/
 ├── assertions/
 ├── adversarial/
 ├── integration/
 └── run_regression.py
```

Evaluation allows developers to verify that:

- prompts remain stable
- model behavior does not drift
- runtime logic remains correct

Regression tests use predefined incident scenarios.

---

# 5. Design Principles

The architecture follows several key engineering principles.

## Schema-First Outputs

All system outputs must conform to a defined schema.

## Deterministic Evaluation

The system supports deterministic regression runs through evaluation mode.

## Human Safety

Human escalation policies prevent unsafe autonomous decisions.

## Modular Architecture

Each system component can evolve independently.

## Observability

Telemetry and evaluation frameworks provide insight into runtime behavior.

---

# 6. System Boundaries

The Incident Triage System currently performs **triage enrichment only**.

It does NOT:

- automatically remediate incidents
- trigger infrastructure changes
- execute operational runbooks

These capabilities may be explored in later phases but are intentionally excluded from the initial system scope.

---

# 7. Future Architectural Extensions

Several architectural enhancements are planned.

## Log Enrichment

Integration with **Azure Log Analytics** to provide contextual signals.

Future pipeline:

```
Incident Description
        │
        ▼
Log Query (KQL)
        │
        ▼
Signal Extraction
        │
        ▼
LLM Analysis
```

---

## Incident Correlation

Future versions may correlate incidents with:

- historical alerts
- service dependency graphs
- operational metrics

---

## Evaluation Automation

Advanced evaluation frameworks may include:

- semantic scoring
- model drift detection
- automatic failure detection

---

# 8. Why This Architecture Matters

This architecture moves beyond simple LLM wrappers by introducing:

- schema validation
- deterministic evaluation
- safety policies
- structured orchestration

The result is a **controlled AI system suitable for operational environments** rather than an experimental prompt pipeline.
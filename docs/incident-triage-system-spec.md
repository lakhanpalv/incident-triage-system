# Incident Triage System — Technical Specification

## 1. System Overview

The **Incident Triage System** is an AI-assisted service designed to ingest incident descriptions, analyze them using a Large Language Model (LLM), and produce structured triage outcomes. The system converts unstructured operational signals into structured decisions that can guide incident response teams.

The system is designed primarily for **Site Reliability Engineering (SRE), DevOps, and support operations teams**. Its goal is to improve the efficiency and consistency of incident triage by generating structured summaries, severity classification, risk identification, and escalation guidance.

The system emphasizes:

- Schema-first outputs
- Deterministic evaluation capability
- Policy-based escalation
- Human-in-the-loop safety
- Evaluation-driven development

The service is implemented as an **HTTP-triggered Azure Function** and designed to integrate with incident management platforms such as ServiceNow.

---

## 2. System Objectives

### Primary Objectives

1. Convert **unstructured incident descriptions** into structured triage outputs.
2. Identify operational signals and risks from incident descriptions.
3. Classify incidents by severity and urgency.
4. Determine a triage outcome (action required, monitoring, clarification needed, etc.).
5. Apply **Human-in-the-Loop (HITL)** escalation policies.
6. Produce deterministic outputs suitable for automated systems.

### Secondary Objectives

- Enable regression-based evaluation
- Support adversarial testing
- Capture runtime telemetry
- Provide a foundation for log enrichment in later phases

---

## 3. System Architecture Overview

The system follows a layered architecture.

External System (ServiceNow / Alerting Systems)  
↓  
Azure Function API  
`POST /triage`  
↓  
Runtime Orchestrator  
`runtime_handle_incident()`  
↓  
LLM Processing Layer (Azure OpenAI)  
↓  
Schema Validation (Pydantic Models)  
↓  
Human-in-the-Loop Policy Engine  
↓  
Structured JSON Output

This architecture separates **inference, validation, and policy decisions**, making the system easier to evaluate, maintain, and evolve.

---

## 4. Key Components

### 4.1 API Layer

The API layer exposes the system through an **Azure Function endpoint**.

Endpoint:

POST /triage

Responsibilities:

- Receive incident payload
- Forward request to runtime orchestrator
- Return structured response
- Handle request validation errors

Example request:

```json
{
  "input_text": "Database latency spike observed in production cluster"
}
```

---

### 4.2 Runtime Orchestrator

Primary control function:

`runtime_handle_incident(payload)`

Responsibilities:

1. Parse input payload
2. Construct LLM prompt
3. Call the LLM service
4. Parse model response
5. Normalize output using schema validation
6. Execute HITL policy evaluation
7. Return structured output

The runtime orchestrator ensures that **all system behavior flows through a single execution path**.

---

### 4.3 LLM Processing Layer

The system uses **Azure OpenAI** to perform semantic analysis of incidents.

Key responsibilities:

- Extract primary operational signals
- Generate incident summaries
- Identify risks and unknowns
- Classify severity and urgency
- Suggest triage outcomes

Configuration is provided through environment variables.

Example:

```
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_API_KEY
AZURE_OPENAI_DEPLOYMENT
AZURE_OPENAI_API_VERSION
```

---

### 4.4 Prompt System

Prompt templates are stored as versioned files.

Example location:

`prompts/incident_triage_system_v1.txt`

Prompts instruct the LLM to:

- analyze incident descriptions
- extract structured information
- return JSON-formatted responses

Prompt versioning supports:

- regression testing
- model drift detection
- prompt improvements without breaking evaluation pipelines

---

### 4.5 Domain Model (Schema)

Structured outputs are enforced using **Pydantic models**.

Example fields:

- incident_id
- incident_summary
- description
- primary_signals
- risks_or_unknowns
- triage_outcome
- severity
- urgency
- timestamp

Example severity levels:

```
Sev0
Sev1
Sev2
Sev3
Sev4
```

Enumerations ensure valid classification values.

---

### 4.6 Schema Normalization

All LLM outputs are normalized through schema validation.

Process:

1. Parse JSON output from LLM
2. Validate using Pydantic models
3. Return canonical structure using:

`model_dump()`

This ensures:

- deterministic output shape
- removal of extraneous fields
- strict schema compliance

---

### 4.7 Human-in-the-Loop (HITL) Policy Engine

The system evaluates whether incidents require human intervention.

Policies are based on:

- severity classification
- urgency classification
- triage outcome
- presence or absence of signals

Possible HITL modes include:

| Mode | Description |
|-----|-------------|
| blocking | human approval required |
| non_blocking | continue autonomously but notify human |
| degraded | restricted operation |
| autonomous | no escalation required |

Example escalation condition:

Severity Sev0 or Sev1  
AND  
Urgency High or Critical

---

### 4.8 Evaluation Framework

The project includes a built-in evaluation framework.

Directory:

`eval/`

Structure:

```
golden_inputs/
assertions/
adversarial/
integration/
run_regression.py
```

Golden inputs represent representative incident scenarios.

Regression tests validate system behavior across prompt and code changes.

---

### 4.9 Telemetry System

Telemetry captures runtime execution metadata.

Schemas are defined in:

`telemetry_schema/`

Typical telemetry fields:

- run_id
- model name
- token usage
- latency
- validation result
- escalation decision

Telemetry supports debugging, monitoring, and future performance analysis.

---

## 5. Evaluation Methodology

Regression tests run against predefined golden inputs.

Test pipeline:

golden input  
↓  
runtime execution  
↓  
schema validation  
↓  
policy evaluation  
↓  
assertion checks  

Failures indicate either:

- prompt drift
- model behavior changes
- runtime bugs

---

## 6. Security and Safety Controls

Safety mechanisms include:

- strict schema validation
- JSON-only responses
- controlled LLM temperature
- human escalation policies
- runtime error handling

Future improvements may include:

- prompt injection defenses
- input sanitization
- rate limiting
- operational guardrails

---

## 7. Configuration

Configuration is environment-driven.

Example variables:

```
RUN_MODE=prod | eval
LLM_TEMPERATURE
MAX_TOKENS
LOG_QUERY_TIMEOUT
CONFIDENCE_THRESHOLD
```

Eval mode enables deterministic runs for regression testing.

---

## 8. Deployment Model

Deployment environment:

Azure Functions

Deployment stages:

local development  
→ staging  
→ production  

Future integrations may include:

- Azure Monitor Logs
- Application Insights
- ServiceNow incident workflows

---

## 9. Planned Enhancements

### Log Enrichment

Integration with:

Azure Log Analytics

to retrieve contextual operational signals.

### Incident Correlation

Link incidents with:

- related alerts
- service dependencies
- historical incidents

### Advanced Evaluation

Introduce automated metrics for:

- semantic correctness
- safety compliance
- output stability

---

## 10. Design Principles

The system follows these principles:

1. Schema-first outputs
2. Evaluation-driven development
3. Deterministic regression capability
4. Human-in-the-loop safety
5. Controlled LLM usage
6. Modular architecture

---

## 11. Repository Structure

```
incident-triage-system
│
├── domain/
│   ├── models.py
│   ├── query_renderer.py
│   ├── template_registry.py
│   └── template_validator.py
│
├── infrastructure/
│   ├── llm_client.py
│   ├── log_query_executor.py
│   └── executor_wrappers.py
│
├── prompts/
│
├── telemetry_schema/
│
├── eval/
│   ├── golden_inputs/
│   ├── assertions/
│   ├── adversarial/
│   └── run_regression.py
│
├── function_app.py
└── host.json
```

---

## 12. Success Criteria

The system is considered production-ready when:

- all outputs pass schema validation
- regression tests consistently pass
- HITL policies trigger correctly
- triage outputs remain stable across runs
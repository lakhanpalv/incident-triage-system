# Incident Triage System — Development Roadmap (Entry-Point Summary)

> **Authority notice:** This roadmap predates the current build plan and uses different phase numbering.
> The canonical, up-to-date build plan is [`build-plan.md`](../build-plan.md) at the project root.
> If phase numbering or scope conflicts between this file and `build-plan.md`, `build-plan.md` is authoritative.

---

# Incident Triage System — Development Roadmap

## 1. Roadmap Purpose

This roadmap outlines the **evolution of the Incident Triage System from prototype to production-grade AI-assisted operational tool**.

The roadmap provides:

- a structured development progression
- alignment between architecture and implementation
- clear milestones for learning and system maturity
- guardrails to prevent uncontrolled feature expansion

The roadmap intentionally follows an **incremental capability model**, where each phase stabilizes the system before new capabilities are introduced.

---

# 2. Development Philosophy

The system follows several core development principles.

### Evaluation-Driven Development

Every major capability must be accompanied by:

- evaluation tests
- regression datasets
- behavioral assertions

### Controlled System Expansion

Capabilities are introduced only when the previous stage is stable.

### Reliability Before Autonomy

The system prioritizes:

1. correctness
2. predictability
3. safety

before expanding toward automation.

### Minimal Complexity First

The roadmap intentionally avoids early introduction of:

- multi-agent architectures
- autonomous remediation
- complex orchestration

until the core triage pipeline is stable.

---

# 3. Phase 1 — Foundational System

### Objective

Establish the core triage pipeline and schema-driven outputs.

### Capabilities

- Azure Function HTTP endpoint
- Incident ingestion API
- Prompt-driven LLM triage
- Structured JSON outputs
- Pydantic schema validation
- Domain models
- Prompt versioning
- Basic runtime orchestration

### Key Components Implemented

```
function_app.py
domain/models.py
prompts/
infrastructure/llm_client.py
```

### Deliverables

- working triage endpoint
- deterministic schema output
- LLM integration via Azure OpenAI

### Success Criteria

- system produces structured triage responses
- schema validation consistently passes
- API endpoint functions correctly

---

# 4. Phase 2 — Schema Normalization and Domain Structure

### Objective

Strengthen system reliability through strict schema enforcement and domain separation.

### Capabilities

- domain model normalization
- schema validation pipeline
- JSON output enforcement
- canonical response structures

### Key Improvements

- removal of loose LLM outputs
- strict typing of incident data
- stable structured responses

### Deliverables

- normalized incident schema
- domain-driven architecture

### Success Criteria

- consistent machine-readable outputs
- schema violations detected early

---

# 5. Phase 3 — Human-in-the-Loop Policies

### Objective

Introduce safety policies governing triage outcomes.

### Capabilities

- severity classification
- urgency classification
- triage outcome categories
- escalation policy evaluation

### Policy Logic Examples

Escalate when:

```
severity in {Sev0, Sev1}
AND
urgency in {High, Critical}
```

Possible escalation modes:

- blocking
- non_blocking
- degraded
- autonomous

### Deliverables

- policy evaluation layer
- escalation metadata in outputs

### Success Criteria

- correct escalation behavior
- predictable policy decisions

---

# 6. Phase 4 — Evaluation Framework

### Objective

Introduce regression testing and evaluation discipline.

### Capabilities

- golden incident scenarios
- behavioral assertions
- adversarial inputs
- regression runner

### Directory Structure

```
eval/
├── golden_inputs/
├── assertions/
├── adversarial/
└── run_regression.py
```

### Evaluation Coverage

- severity classification
- urgency classification
- triage outcome correctness
- schema compliance

### Success Criteria

- regression suite runs successfully
- behavioral drift detectable

---

# 7. Phase 5 — Telemetry and Observability

### Objective

Capture system execution data for monitoring and debugging.

### Capabilities

- telemetry schema definitions
- runtime execution logging
- inference metadata capture

Telemetry fields may include:

- model name
- token usage
- latency
- policy decision
- validation status

### Deliverables

```
telemetry_schema/
```

### Success Criteria

- runtime metrics captured
- debugging visibility improved

---

# 8. Phase 6 — Log Enrichment (Planned)

### Objective

Enhance incident analysis using operational signals from logs.

### Capabilities

- controlled log query templates
- query validation
- log query execution
- signal enrichment

Architecture extension:

```
Incident Description
        │
        ▼
Log Query Generation
        │
        ▼
Azure Log Analytics
        │
        ▼
Signal Extraction
        │
        ▼
LLM Triage
```

### Deliverables

```
infrastructure/log_query_executor.py
domain/query_renderer.py
domain/template_registry.py
```

### Success Criteria

- safe query execution
- logs integrated into triage analysis

---

# 9. Phase 7 — Controlled Query Execution

### Objective

Ensure safe and validated log queries.

### Capabilities

- query template validation
- parameterized query rendering
- query cost controls
- execution safeguards

Example safeguards:

- query timeout limits
- maximum result size
- template allowlists

### Deliverables

- controlled log query engine
- validated query templates

### Success Criteria

- no arbitrary query generation
- predictable log retrieval behavior

---

# 10. Phase 8 — Evaluation Expansion

### Objective

Expand evaluation coverage and reliability.

### Capabilities

- adversarial evaluation sets
- integration testing
- runtime evaluation metrics
- behavioral scoring

Evaluation dimensions:

- classification accuracy
- escalation correctness
- schema compliance
- output stability

### Deliverables

expanded evaluation dataset

### Success Criteria

- improved reliability tracking
- automated regression monitoring

---

# 11. Phase 9 — Production Hardening

### Objective

Prepare the system for real operational environments.

### Capabilities

- deployment automation
- monitoring integration
- failure handling
- system resilience improvements

Potential integrations:

- Azure Application Insights
- Azure Monitor
- CI/CD pipelines

### Deliverables

production deployment workflow

### Success Criteria

- stable production deployment
- operational monitoring available

---

# 12. Phase 10 — Advanced Capabilities (Future)

These capabilities are intentionally deferred until the system is stable.

### Incident Correlation

Link incidents to:

- historical incidents
- service dependencies
- infrastructure signals

### Retrieval-Augmented Context

Introduce operational knowledge sources such as:

- runbooks
- architecture documentation
- troubleshooting guides

### Intelligent Summarization

Provide structured summaries for incident reports.

---

# 13. Out-of-Scope Capabilities (Intentional)

The system deliberately excludes the following capabilities during early phases:

- autonomous remediation
- infrastructure modification
- multi-agent orchestration
- automated runbook execution

These features introduce significant operational risk and should only be considered after triage reliability is well established.

---

# 14. Long-Term Vision

The long-term goal is to evolve the system into a **reliable AI-assisted incident intelligence layer** that helps operations teams:

- understand incidents faster
- prioritize correctly
- detect risks early
- improve operational response time

However, the system will remain **human-guided**, ensuring that critical operational decisions remain under expert supervision.

---

# 15. Current System Status

Current progress includes:

- core triage pipeline
- schema normalization
- Azure OpenAI integration
- initial evaluation framework
- Azure Function deployment

Next development focus:

- log enrichment
- query validation
- expanded evaluation coverage
- system testing and validation
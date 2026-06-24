# Azure Agent Runtime Architecture — Incident Triage System

## Overview

This system is deployed as a **state-machine driven agent orchestration platform** on Azure, designed for:

- deterministic multi-agent execution
- schema-validated outputs
- human-in-the-loop gating
- continuous evaluation using synthetic + real incidents

---

## Core Design Principle

> LLMs are execution components inside a controlled orchestration system—not the system itself.

---

# 1. High-Level Architecture

## Control Plane vs Data Plane

### Control Plane (Orchestration + Decisions)
- Azure Functions (Orchestrator)
- Azure Durable Functions (state machine engine)
- Azure API Management (entry point)

### Data Plane (Signals + Storage)
- Azure Event Hub (incident ingestion stream)
- Azure Blob Storage (raw logs, traces)
- Azure Cosmos DB (structured incident state)
- Azure Monitor / App Insights (telemetry)

---

# 2. System Flow
  External Systems (Logs / Alerts / Tickets)
  ↓
  Azure Event Hub (Ingestion Layer)
  ↓
  Azure Function (Normalizer)
  ↓
  Durable Orchestrator (State Machine)
  ↓
  Agent Execution Layer (LLM Calls)
  ↓
  Cosmos DB (Incident State Store)
  ↓
  HITL Gateway (Approval / Override UI)
  ↓
  Final Action Routing (Teams / PagerDuty / Email)


---

# 3. Core Runtime Components

---

## 3.1 Ingestion Layer

### Azure Event Hub

Responsibilities:
- ingest streaming incident signals
- decouple producers from system
- buffer high-volume spikes

Inputs:
- logs
- alerts
- ticket events

Output:
- normalized event payload

---

## 3.2 Normalization Layer

### Azure Function: `incident-normalizer`

Responsibilities:
- convert raw events → `incident.schema.json`
- enrich with metadata
- attach correlation IDs

---

## 3.3 Orchestration Layer (Core Brain)

### Azure Durable Functions (State Machine Engine)

This is the **central control system**.

### States:
  INGEST
  → CLASSIFY
  → DIAGNOSE
  → RECOMMEND
  → ROUTE
  → HITL_GATE
  → EXECUTE
  → COMPLETE

Each state:
- calls one agent
- validates schema
- persists output to Cosmos DB
- decides next transition

---

## 3.4 Agent Execution Layer

### Azure OpenAI Service (or equivalent LLM endpoint)

Each agent is implemented as:

- prompt template
- structured output contract (JSON schema)
- validation wrapper

### Agent execution pattern:
  Durable Function Activity
  ↓
  Prompt Builder
  ↓
  Azure OpenAI Call
  ↓
  Schema Validator
  ↓
  Persist to Cosmos DB


---

## 3.5 State Store

### Azure Cosmos DB

Stores:

- incident state
- agent outputs
- decision history
- evaluation metadata

### Core collections:

- `incidents`
- `agent_outputs`
- `decision_traces`
- `evaluation_results`

---

## 3.6 HITL Layer (Human-in-the-loop)

### Azure Web App (React or lightweight dashboard)

Responsibilities:

- show incident summary
- display agent reasoning
- allow:
  - approve
  - override
  - escalate

### Integration:

- Durable Function pauses at HITL_GATE state
- resumes based on user input event

---

## 3.7 Evaluation Layer (Offline + CI/CD)

### Azure DevOps Pipeline OR GitHub Actions

Runs:

- synthetic incident generator
- full agent pipeline execution
- comparison vs ground truth

Outputs:

- evaluation scorecards
- regression alerts

---

# 4. Agent Runtime Model

Each agent runs as a **stateless function invocation**:

## Execution Contract
  Input JSON (schema-validated)
  → LLM prompt execution
  → Output JSON (schema-enforced)
  → Validation gate
  → Persisted state update


---

## Key Constraint

> No agent is allowed to mutate state directly. Only the orchestrator updates system state.

---

# 5. Observability Architecture

### Azure Monitor + Application Insights

Tracks:

- latency per agent
- token usage per call
- failure rates
- schema validation failures
- state transition logs

---

## Distributed Trace Model

Each incident has:
  incident_id
  ├── classification_trace
  ├── diagnosis_trace
  ├── recommendation_trace
  ├── routing_trace
  └── final_decision_trace


---

# 6. Security & Governance

- Azure Managed Identity for all services
- OpenAI endpoint secured via private networking (optional advanced stage)
- Role-based access for HITL dashboard
- Audit logs stored in immutable storage (Blob with retention lock)

---

# 7. Scaling Model

### Horizontal scaling:

- Event Hub partitions
- Durable Functions scale-out
- Stateless agent execution

### Bottleneck controls:

- LLM rate limiting layer
- queue-based backpressure between states

---

# 8. Failure Handling Strategy

| Failure Type | Handling |
|------|--------|
| LLM timeout | retry with fallback prompt |
| schema violation | route to SAFE_RETRY state |
| missing data | downgrade confidence |
| orchestration failure | persist + resume state |

---

# 9. Deployment Topology
  Azure Subscription
  │
  ├── Resource Group: incident-triage-prod
  │ ├── Event Hub
  │ ├── Function Apps (Orchestrator + Agents)
  │ ├── Cosmos DB
  │ ├── App Insights
  │ ├── Azure OpenAI
  │ ├── Storage Account
  │ └── Web App (HITL UI)


---

# 10. Key Architectural Insight

This system is:

> A stateful distributed decision engine built on top of stateless LLM calls.

Not:

- a chatbot system
- a prompt pipeline
- an agent framework experiment

---

# 11. Why This Design Works

It enforces:

### 1. Determinism (via state machine)
### 2. Observability (via full traceability)
### 3. Evaluability (via schemas + ground truth)
### 4. Safety (via HITL gating)
### 5. Scalability (via event-driven architecture)

---

# 12. Future Enhancements (Optional)

- Multi-region incident correlation engine
- Active learning loop (auto prompt tuning)
- Reinforcement learning from HITL overrides
- Incident clustering across time windows

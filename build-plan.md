# Build Plan — Incident Triage Agent System

## Objective

Incrementally build a production-grade, schema-driven, multi-agent incident triage system with Azure deployment.

---

# Phase 1 — Foundations (COMPLETE / NEAR COMPLETE)

## Goals

* define domain
* define schemas
* define agent contracts

## Deliverables

* [x] Incident schema
* [x] Classification schema
* [x] Diagnosis schema
* [x] Recommendation schema
* [x] Routing schema
* [x] Decision schema
* [x] Synthetic incident schema
* [x] Ground truth schema

---

# Phase 2 — Synthetic Data System + HITL Design

## Goals

* generate testable incidents
* enable evaluation-first workflow
* **design HITL system before agents are built** (routing agent depends on HITL policy rules)

## Tasks

### 2a — HITL Specification (must complete before Phase 3)

* [ ] define HITL trigger rules (priority matrix → HITL conditions)
* [ ] specify blocking vs non-blocking vs autonomous behaviour per severity/priority
* [ ] design HITL approval UI (approve / override / escalate actions) — Nora UX spec
* [ ] define human override capture schema and audit trail requirements
* [ ] define HITL timeout behaviour and escalation-on-timeout rules

### 2b — Synthetic Data

* [ ] implement synthetic incident generator
* [ ] generate dataset (100–1000 incidents)
* [ ] attach ground truth labels (expected_severity, expected_urgency, expected_priority, expected_team, hitl_required)
* [ ] store in `/synthetic_data/`
* [ ] complete golden incident trace (docs/10_data/golden_incident_trace.md) with full agent outputs

## Output

* reproducible incident dataset with ground truth labels
* HITL design spec ready for routing agent implementation

---

# Phase 3 — Agent Layer (Core Intelligence)

## Agents

### 1. Classification Agent

* input: incident
* output: classification.schema.json

### 2. Diagnosis Agent

* input: incident + classification
* output: diagnosis.schema.json

### 3. Recommendation Agent

* input: incident + classification + diagnosis
* output: recommendation.schema.json

### 4. Routing Agent

* input: classification + severity
* output: routing.schema.json

---

## Tasks

* [ ] define prompts per agent
* [ ] enforce structured outputs
* [ ] implement schema validation layer
* [ ] implement retry/fallback logic

---

# Phase 4 — Orchestration Layer

## Goals

* build state machine execution

## Tasks

* [ ] implement state transitions
* [ ] integrate agents as steps
* [ ] persist state to storage
* [ ] handle failures and retries

---

## State Flow

INGEST → CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE → HITL → COMPLETE

---

# Phase 5 — Evaluation System (CRITICAL)

## Goals

* measure correctness
* enable regression testing

## Tasks

* [ ] build evaluation harness
* [ ] compare outputs vs ground truth
* [ ] define scoring metrics:

  * severity accuracy
  * root cause accuracy
  * action relevance
* [ ] generate evaluation reports

---

# Phase 6 — Azure Deployment

## Goals

* deploy scalable runtime

## Tasks

* [ ] deploy Event Hub (ingestion)
* [ ] deploy Functions (orchestration)
* [ ] deploy Cosmos DB (state)
* [ ] deploy OpenAI service (LLM)
* [ ] deploy App Insights (observability)

---

# Phase 7 — HITL System

## Goals

* introduce safety + oversight

## Tasks

* [ ] build approval UI
* [ ] integrate pause/resume flow
* [ ] capture human overrides
* [ ] feed overrides into evaluation loop

---

# Phase 8 — CI/CD + Regression Testing

## Goals

* prevent system drift

## Tasks

* [ ] integrate synthetic tests into CI
* [ ] block deploy on regression
* [ ] track performance over time

---

# Phase 9 — Advanced Capabilities (Optional)

* [ ] incident clustering
* [ ] multi-incident correlation
* [ ] learning from human feedback
* [ ] adaptive prompt tuning

---

# Success Criteria

System is considered successful when:

* ≥85% severity classification accuracy
* ≥70% root cause correctness
* consistent schema adherence (100%)
* zero unhandled failures in pipeline

---

# Key Principle

> Do not move to next phase until current phase is testable and evaluated.

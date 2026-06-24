# System Context — Incident Triage System

## What This Project Is

An **AI-assisted Incident Triage System** that converts unstructured incident descriptions into structured, actionable triage decisions. Deployed as an **Azure Functions HTTP API** backed by **Azure OpenAI**.

The system does NOT remediate incidents. It classifies, diagnoses, recommends, and routes — then hands off to a human responder.

---

## Problem Being Solved

Operations teams receive incident reports in free text (Slack messages, alert payloads, on-call descriptions). Determining severity, root cause area, and the right team to engage currently requires human expert judgment and takes minutes. At scale this is a bottleneck.

This system provides an AI-assisted first pass: structured triage in under 2 seconds, with human escalation for Sev0/Sev1.

---

## System Boundaries

**IN SCOPE:**
- Classify incident severity (Sev0–Sev3)
- Diagnose probable root cause area (infrastructure, application, data, network, security)
- Recommend immediate actions
- Route to the appropriate team/runbook
- Escalate high-risk decisions to a human
- Log every decision with reasoning trace

**OUT OF SCOPE:**
- Executing remediation actions
- Modifying infrastructure
- Sending alerts or notifications
- Integrating with ticketing systems (Phase 9+)

---

## Architecture (Target State)

```
Event Hub (ingest)
    ↓
Azure Function: runtime_handle_incident()
    ↓ ─────────────────────────────────────
    │  Classification Agent  →  classification.schema.json
    │  Diagnosis Agent       →  diagnosis.schema.json
    │  Recommendation Agent  →  recommendation.schema.json
    │  Routing Agent         →  routing.schema.json
    ↓ ─────────────────────────────────────
HITL Gate (Sev0/Sev1 with High urgency)
    ↓
Cosmos DB (state + audit log)
    ↓
HTTP Response (decision.schema.json)
```

All agent outputs are validated against Pydantic schemas before returning. No raw LLM output propagates.

---

## Key Technical Decisions (Already Made)

| Decision | Choice | Rationale |
|---|---|---|
| LLM provider | Azure OpenAI | Enterprise compliance, private deployment |
| Runtime | Azure Functions (HTTP trigger) | Serverless, scales to zero, event-driven |
| State store | Azure Cosmos DB | Low-latency reads, JSON-native |
| Ingest | Azure Event Hub | High-throughput, decoupled from processing |
| Output validation | Pydantic | Schema-first, catches LLM hallucinations at boundary |
| Observability | Azure App Insights | Native to Azure Functions |

---

## Non-Negotiable Constraints (from constitution.md)

1. All inputs and outputs must conform to defined schemas — no free-form text in agent communication
2. Only the orchestrator controls state transitions — agents are stateless
3. System must behave predictably for identical inputs — deterministic execution
4. No optimization without evaluation metrics — evaluation before iteration
5. Every decision must include confidence score and reasoning trace
6. High-risk decisions (Sev0/Sev1 + High urgency) require human approval
7. Every decision must be logged and traceable
8. No silent failures — explicit fallback paths always exist
9. All decision-making logic must be visible — prompts version-controlled
10. System design > prompt engineering
11. System must be testable at every phase

---

## Build Status

| Phase | Description | Status |
|---|---|---|
| 1 | Domain schemas + docs | ✅ Complete |
| 2 | Synthetic incident generator | ⬜ Next |
| 3 | Agent layer (classification, diagnosis, recommendation, routing) | ⬜ Planned |
| 4 | Orchestration layer (state machine) | ⬜ Planned |
| 5 | Evaluation system | ⬜ Planned |
| 6 | Azure deployment | ⬜ Planned |
| 7 | HITL system | ⬜ Planned |
| 8 | CI/CD + regression testing | ⬜ Planned |

See `build-plan.md` at project root for full phase details.

# Process Flow — Incident Triage System

## Current State (Manual Triage)

```
Incident Occurs
    ↓
Alert fires (PagerDuty / Datadog / CloudWatch)
    ↓
On-call engineer receives notification
    ↓
Engineer reads raw alert + checks dashboards (5–15 min)
    ↓
Engineer classifies severity manually
    ↓
Engineer identifies probable cause (10–30 min for unfamiliar incidents)
    ↓
Engineer routes to correct team via Slack/ticket
    ↓
Team responds — often re-does the same investigation
```

**Pain points:**
- Mean time to classify: 5–15 min for familiar incidents, 30+ for novel ones
- Knowledge is personal — senior engineers carry pattern recognition, juniors repeat from scratch
- No structured reasoning trace — post-mortems reconstruct from memory and chat logs
- Routing errors (wrong team paged) add 15–30 min MTTR penalty

---

## Target State (AI-Assisted Triage)

```
Incident signal arrives (Event Hub)
    ↓
Azure Function: runtime_handle_incident()
    ↓
[Classification Agent]
    Input:  incident (raw description + signals)
    Output: severity, urgency, confidence, reasoning
    Time:   <500ms
    ↓
[Diagnosis Agent]
    Input:  incident + classification
    Output: probable root cause, affected layer, unknowns
    Time:   <500ms
    ↓
[Recommendation Agent]
    Input:  diagnosis
    Output: immediate actions, runbook reference, escalation path
    Time:   <500ms
    ↓
[Routing Agent]
    Input:  classification + computed priority (from orchestrator)
    Output: target team, escalation level, escalation mode, routing confidence
    Time:   <200ms
    ↓
[HITL Gate — conditional]
    Triggered when:
      - priority is P1 (unconditional), OR
      - priority is P2 AND classification confidence < 0.5, OR
      - category is security (hard gate, any severity)
    Non-production incidents: always autonomous (HITL never triggered)
    Mode: blocking (Sev0), non_blocking (Sev1), degraded (validation failure)
    ↓
[Decision assembled]
    Output: decision.schema.json
    Logged to: Cosmos DB with full audit trail
    ↓
HTTP Response returned to caller
    Total time: <2 seconds (non-HITL path)
```

---

## State Machine (Orchestration Layer — Phase 4)

```
INGEST → CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE → [HITL?] → COMPLETE
                                                         ↓
                                                    PENDING_APPROVAL
                                                         ↓
                                                    APPROVED / REJECTED
```

State transitions are controlled exclusively by `runtime_handle_incident()`. Agents do not call each other directly. Each agent receives its input, returns its output, and the orchestrator advances the state.

---

## Error / Fallback Paths

| Failure point | Fallback behaviour |
|---|---|
| Classification agent fails | Default to Sev1 + High urgency; flag as low-confidence; trigger HITL |
| Diagnosis agent fails | Return classification result only; flag diagnosis as unavailable |
| Recommendation agent fails | Return default runbook reference; flag as unvalidated |
| Routing agent fails | Route to default on-call team; flag as fallback routing |
| Schema validation fails | Return structured error; never return raw LLM output |
| LLM timeout | Retry once with reduced prompt; if still fails, trigger HITL with partial result |

---

## Evaluation Flow (Phase 5)

```
Golden Input Dataset (synthetic_data/)
    ↓
runtime_handle_incident() run against each
    ↓
Schema validation (must pass 100%)
    ↓
Classification accuracy vs ground_truth
    ↓
Diagnosis accuracy vs ground_truth
    ↓
Routing correctness vs ground_truth
    ↓
Evaluation Report (eval/reports/)
```

Success criteria:
- ≥85% severity classification accuracy
- ≥70% root cause correctness
- 100% schema adherence
- Zero unhandled failures

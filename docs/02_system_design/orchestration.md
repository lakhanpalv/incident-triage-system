# Orchestration Model — Incident Triage Agent

## Model Choice

The system uses a **state-machine based orchestration layer**.

---

## Core States

1. INGEST
2. CLASSIFY
3. DIAGNOSE
4. RECOMMEND
5. ROUTE
6. WAIT_FOR_HITL
7. EXECUTE_OR_ESCALATE
8. CLOSED

---

## Flow

Incident → INGEST → CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE → HITL GATE → FINAL ACTION

---

## Design Principles

- Every state produces structured output
- Transitions are deterministic where possible
- LLMs are used within states, not as the orchestrator
- All transitions are logged for evaluation

---

## Key Constraint

No state is allowed to return free-form output without schema validation.
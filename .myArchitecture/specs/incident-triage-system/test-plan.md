# Test Plan — Incident Triage System: AI-Assisted Decision Intelligence Layer

**Feature:** Incident Triage System — AI-Assisted Decision Intelligence Layer
**Created:** 2026-06-24
**Version:** 1.0
**Author:** Maia (Quality Manager)
**Spec:** `.myArchitecture/specs/incident-triage-system/`
**Artifacts:** requirements.md (approved), design.md (approved), functional-spec.md (approved)
**Coverage Target (constitution §3.4):** ≥ 80% line coverage (pytest-cov)

---

## Overview

This test plan governs all quality gates for the Incident Triage System. It defines test cases, test environments, entry and exit criteria per phase gate, risk-based prioritisation, and coverage targets. Every test case maps to one or more FR/NFR requirements and product-level acceptance criteria (AC-XXX) from functional-spec.md.

The system under test is a state machine, not a prompt chain. Testing must validate states, transitions, schema contracts, fallback paths, evaluation accuracy gates, and HITL lifecycle behaviours — not conversational quality. The primary test harness is `pytest` with `MockLLMClient` injection (ADR-005), enabling full pipeline execution without live Azure services (NFR-014).

---

## Test Strategy

### Testing Layers

| Layer | Tool | When Run | Gate |
|---|---|---|---|
| Unit | pytest + MockLLMClient | Every commit | Gate 3 (CDR-002) |
| Integration | pytest + InMemoryRepository | Every PR | Gate 4 (§3.4) |
| Evaluation Pipeline | `eval/run_eval.py --mock` | Every PR | CI gates (FR-050–FR-053) |
| End-to-End | pytest + Azure Functions Core Tools | Pre-deployment staging | Deployment gate |
| Performance | pytest + locust | NFR validation sprint | NFR-001, NFR-002 |
| Security / Static Analysis | pylint + bandit + grep | Every PR | CDR-001, CDR-002, NFR-007 |
| Accessibility | axe-core (React) | Every HITL dashboard PR | NFR-015, AC-022 |

### LLM Client Strategy

All unit and integration tests inject `MockLLMClient` via the `llm_client: LLMClientProtocol` parameter on each agent's `run()` function. The `MockLLMClient` returns deterministic responses that conform to each agent's output schema. No live Azure OpenAI calls are made in unit or integration tests. The evaluation pipeline uses `--mock` flag to run the full synthetic dataset without live LLM (ADR-005). Live LLM calls are used only in staging E2E and production validation runs.

**Fixture data management:** All `MockLLMClient` responses are defined as typed Pydantic model instances (not raw dicts) in `tests/fixtures/mock_responses.py`. Each fixture is the correct output type for its agent (e.g., `ClassificationResult`, `DiagnosisResult`). Because Pydantic validates at construction time, any agent output schema change causes `mock_responses.py` to fail at import — breaking all tests loudly rather than silently passing with a stale fixture. New test cases MUST add their mock responses to this file.

### Repository Strategy

Unit tests inject `InMemoryRepository` implementing `IncidentRepository` protocol (CDR-001, ADR-002, NFR-014). Integration tests use `InMemoryRepository` for orchestrator flow tests. The `TableStorageRepository` is tested in isolation via dedicated repository integration tests (Section 6).

---

## Test Environments

| Environment | LLM Client | Repository | Azure Services | Usage |
|---|---|---|---|---|
| **Local** | `MockLLMClient` | `InMemoryRepository` | None | Unit and integration tests; evaluation pipeline `--mock` |
| **CI** | `MockLLMClient` | `InMemoryRepository` | None | All unit + integration + evaluation pipeline; CI gates |
| **Staging** | Live Azure OpenAI | `TableStorageRepository` | All Azure services | E2E, performance, HITL dashboard, notification events |
| **Production** | Live Azure OpenAI | `TableStorageRepository` | All Azure services | Final validation per `validation.md`; smoke tests only |

---

## Coverage Targets

| Scope | Target | Tool | Enforced By |
|---|---|---|---|
| Line coverage — `src/` | ≥ 80% | pytest-cov | Gate 4 (constitution §3.4) |
| Severity classification accuracy | ≥ 85% | `eval/run_eval.py` | CI gate (FR-050, AC-016) |
| Root cause diagnosis accuracy | ≥ 70% | `eval/run_eval.py` | CI gate (FR-051, AC-017) |
| Schema compliance — evaluation pipeline | 100% | `eval/run_eval.py` | CI gate (FR-052, AC-018) |
| Regression threshold per-agent | ≤ 5% drop vs baseline | `eval/run_eval.py` | CI gate (FR-053, AC-019) |
| HITL dashboard accessibility | 0 critical/serious violations | axe-core | PR gate (NFR-015, AC-022) |
| State machine state coverage | All 7 states (INGEST, CLASSIFY, DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE, COMPLETE) | Integration tests | Phase 4 exit |

---

## Entry and Exit Criteria Per Phase Gate

### Gate 3 — RED Phase (Test-First, Before Implementation)

**Entry criteria:**
- `design.md` status = `completed` (confirmed)
- `functional-spec.md` status = `completed` (confirmed)
- CDR-002 TRACE comments defined on all function stubs

**Exit criteria (BLOCK if any fail):**
- All unit test files exist in `tests/` mirroring `src/` structure
- Every test function is a failing RED test (implementation code does not yet exist or stubs only)
- Test files carry TRACE comments referencing FR-XXX, TC-XXX
- No test imports an Azure SDK package (enforces CDR-002 testability)

### Gate 4 — GREEN/REFACTOR Phase (After Implementation)

**Entry criteria:**
- Gate 3 exit criteria met
- Implementation code written by Axel (RED tests now pass)

**Exit criteria (BLOCK if any fail):**
- `pytest --cov=src --cov-report=term-missing` reports ≥ 80% line coverage
- Zero pylint errors (score 10.0/10.0)
- Zero flake8 violations
- `eval/run_eval.py --mock` exits with code 0 (all CI gates pass)
- No test uses hardcoded Azure connection strings or credentials
- Static analysis: zero grep hits for `from azure.data.tables import` outside `src/repository/table_storage.py` (CDR-001 enforcement)
- Static analysis: zero grep hits for hardcoded timeout values in application code (AC-030)
- Static analysis: zero grep hits for agent-to-agent direct calls (AC-029)

### Deployment Gate — Staging E2E

**Entry criteria:**
- Gate 4 exit criteria met and `validation.md` signed by Maia
- Infrastructure provisioned by Lina via Bicep templates

**Exit criteria (BLOCK if any fail):**
- All E2E test cases pass against staging environment
- p95 end-to-end latency < 2000ms measured over 100 evaluation incidents (NFR-001)
- Per-agent p95 latency within targets (NFR-002)
- axe-core scan on HITL dashboard: zero critical or serious violations
- Notification events confirmed delivered to Event Hub `notification-events` topic

---

## Risk-Based Test Prioritisation

| Priority | Risk | Test Cases | Rationale |
|---|---|---|---|
| CRITICAL | Schema validation chain — any raw LLM output propagating to caller | TC-001–TC-005, TC-060–TC-065 | BR-011; constitution Rule 1; CDR-002 item (4) |
| CRITICAL | State machine execution order violated | TC-081–TC-090 | FR-033, FR-034; orchestrator authority is non-negotiable |
| CRITICAL | P1 HITL bypass — any P1 incident completing without HITL | TC-110–TC-115 | FR-032, BR-007; safety gate failure |
| CRITICAL | Security routing override failure | TC-120–TC-125 | FR-028, FR-062, BR-008; security incidents hard gate |
| CRITICAL | CDR-001 violation — Azure SDK outside repository | TC-200–TC-202 | CDR-001; architecture constraint |
| HIGH | Priority matrix correctness — all 16 cells | TC-070–TC-075 | FR-030; drives all HITL and routing decisions |
| HIGH | Non-production severity cap | TC-040–TC-042 | FR-012, AC-003 |
| HIGH | Evaluation CI gates — severity accuracy, root cause accuracy, schema compliance | TC-170–TC-180 | FR-050–FR-053; deployment gate |
| HIGH | HITL timeout escalation | TC-130–TC-135 | FR-046; must not auto-complete incident |
| HIGH | Fallback paths — all four agents | TC-091–TC-100 | FR-038, FR-039; safe failure design |
| MEDIUM | Low-confidence HITL trigger | TC-116–TC-119 | FR-011, FR-040 |
| MEDIUM | Degraded mode pass-through | TC-140–TC-148 | FR-067, FS-012 |
| MEDIUM | Human override cascade (severity/urgency → priority recompute) | TC-150–TC-157 | FR-043, FR-044 |
| MEDIUM | Notification events — all 5 types | TC-160–TC-168 | FR-066 |
| MEDIUM | CDR-002 agent conventions | TC-203–TC-210 | CDR-002; 6 enforcement items |
| LOW | Long description summarisation | TC-050–TC-055 | FR-064, AC-025 |
| LOW | HITL dashboard accessibility | TC-190–TC-199 | NFR-015, AC-022 |
| LOW | Observability — per-agent logging | TC-182–TC-187 | FR-055, AC-015 |

---

## Section 1: Schema and Ingestion Tests

### TC-001: Valid Incident Payload — Schema Acceptance

**Type:** Unit
**Traces To:** FR-001, FR-002, FR-003, FR-004, FR-005 → FS-001 → AC-001, AC-002
**Priority:** CRITICAL
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct a valid incident payload with all required fields: `incident_id`, `timestamp` (ISO-8601), `source = "alerts"`, `service = "payments-api"`, `environment = "production"`, `description = "Service unavailable"`, `signals = []`.

**Act:** Call ingestion function with the payload.

**Assert:**
- Returns HTTP 200 / normalised `IncidentRecord` conforming to `incident.schema.json`
- `incident_id` matches the submitted value
- `source` is recorded as `alerts`
- `signals` array is empty but record is accepted

---

### TC-002: Rejection of Payload Missing Required Fields

**Type:** Unit
**Traces To:** FR-001, FS-001 → AC-001
**Priority:** CRITICAL
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Create six test payloads, each missing one of the required fields: `incident_id`, `timestamp`, `source`, `service`, `environment`, `description`.

**Act:** Submit each malformed payload to the ingestion function.

**Assert:**
- Each submission is rejected before entering the triage pipeline
- Response body contains structured `validation_errors` array naming the missing field
- No CLASSIFY state is entered for any rejected payload
- Raw payload and errors are logged to audit trail

---

### TC-003: Rejection of Unsupported Source Value

**Type:** Unit
**Traces To:** FR-002, FS-001 → BR-002
**Priority:** HIGH
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct a valid payload with `source = "webhook"` (not in accepted enum).

**Act:** Submit to ingestion function.

**Assert:**
- Payload is rejected with structured validation error citing `source` field
- Pipeline is not entered

---

### TC-004: Environment Tag Normalisation — Non-Production Detection

**Type:** Unit
**Traces To:** FR-003, FS-001
**Priority:** HIGH
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct four payloads with `environment` values: `staging`, `development`, `qa`, `loadtest`.

**Act:** Ingest each payload.

**Assert:**
- Each normalised `IncidentRecord` carries the environment value unchanged
- Each record is tagged as non-production (verified via field or downstream cap in TC-040)

---

### TC-005: Typed Signal Objects Attachment

**Type:** Unit
**Traces To:** FR-004, FS-001
**Priority:** MEDIUM
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct a payload with `signals` array containing: one `log` signal with `message` field, one `metric` signal with `name`, `value`, and `threshold` fields, one `alert` signal.

**Act:** Ingest the payload.

**Assert:**
- Normalised record carries all three signal objects
- Each signal object has a `type` field matching the signal type
- Metric signal carries `name`, `value`, `threshold`
- Log signal carries `message`

---

### TC-006: Correlation ID Propagation Through Full Pipeline

**Type:** Integration
**Traces To:** FR-005, FS-001 → AC-002
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py` (full pipeline)

**Arrange:** Ingest a valid incident with `incident_id = "INC-TEST-001"`. Inject `MockLLMClient` returning valid outputs for all four agents.

**Act:** Run `runtime_handle_incident()` to completion (autonomous mode, P3/P4).

**Assert:**
- `ClassificationResult.incident_id = "INC-TEST-001"`
- `DiagnosisResult.incident_id = "INC-TEST-001"`
- `RecommendationResult.incident_id = "INC-TEST-001"`
- `RoutingResult.incident_id = "INC-TEST-001"`
- `DecisionRecord.incident_id = "INC-TEST-001"`
- All five values are identical and unchanged

---

### TC-007: Valid Source Enum — All Five Accepted Values Accepted

**Type:** Unit
**Traces To:** FR-002, FS-001
**Priority:** HIGH
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct five payloads with `source` set to each accepted enum value: `"alerts"`, `"monitoring"`, `"manual"`, `"pagerduty"`, `"datadog"`.

**Act:** Submit each payload to the ingestion function.

**Assert:**
- All five payloads are accepted (HTTP 200 / normalised IncidentRecord returned)
- `IncidentRecord.source` matches the submitted value in each case
- No validation error raised for any accepted value

---

### TC-008: Environment Tag Case-Insensitivity — Accepted and Normalised

**Type:** Unit
**Traces To:** FR-003, FS-001
**Priority:** HIGH
**Module:** `src/orchestrator/ingest.py`

**Arrange:** Construct four payloads with `environment` values in varying case: `"PRODUCTION"`, `"Staging"`, `"DEVELOPMENT"`, `"QA"`.

**Act:** Ingest each payload.

**Assert:**
- All four payloads accepted without validation error
- Normalised `IncidentRecord.environment` is lowercase (e.g., `"production"`, `"staging"`)
- Non-production tag applied correctly for `"staging"`, `"development"`, `"qa"` (verified downstream in TC-040)

---

### TC-009: IncidentRecord Written to Repository on Successful Ingestion

**Type:** Integration
**Traces To:** FR-001, FR-005, FS-001 → AC-001
**Priority:** HIGH
**Module:** `src/orchestrator/ingest.py` + `src/repository/` (InMemoryRepository)

**Arrange:** Inject `InMemoryRepository`. Construct a valid incident payload.

**Act:** Call ingestion function. Then call `repository.get_incident(incident_id)`.

**Assert:**
- `get_incident()` returns the normalised `IncidentRecord` (not None)
- Stored record matches submitted `incident_id`, `source`, `environment`, `service`, `timestamp`
- Write was performed through `IncidentRepository` protocol (CDR-001)

---

## Section 2: Classification Agent Tests

### TC-010: Severity Assignment — All Four Levels

**Type:** Unit
**Traces To:** FR-006, FS-002
**Priority:** CRITICAL
**Module:** `src/agents/classification.py`

**Arrange:** Construct four incidents with descriptions triggering each severity level. Configure `MockLLMClient` to return Sev0, Sev1, Sev2, Sev3 respectively.

**Act:** Call `ClassificationAgent.run(input, llm_client)` for each.

**Assert:**
- Each `ClassificationResult.severity` matches the expected value
- Output conforms to `classification.schema.json`

---

### TC-011: Urgency Assignment — All Four Levels

**Type:** Unit
**Traces To:** FR-007, FS-002
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Construct four incidents. Configure `MockLLMClient` to return Critical, High, Medium, Low urgency respectively.

**Act:** Call `ClassificationAgent.run()` for each.

**Assert:**
- `ClassificationResult.urgency` matches each expected value
- `urgency` is assessed independently of severity

---

### TC-012: Category Assignment — All Six Values

**Type:** Unit
**Traces To:** FR-008, FS-002
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Construct six incidents. Configure `MockLLMClient` to return infra, app, network, security, data, unknown respectively.

**Act:** Call `ClassificationAgent.run()` for each.

**Assert:**
- `ClassificationResult.category` is one of the six permitted values
- `unknown` is returned when signals are insufficient (not an error state)

---

### TC-013: Confidence Score Range Validation

**Type:** Unit
**Traces To:** FR-009, FS-002 → AC-004
**Priority:** CRITICAL
**Module:** `src/agents/classification.py`

**Arrange:** Configure `MockLLMClient` to return confidence values: 0.0, 0.5, 0.85, 1.0.

**Act:** Call `ClassificationAgent.run()` for each.

**Assert:**
- `ClassificationResult.confidence` is a float in [0.0, 1.0]
- Pydantic validation accepts all four values
- A confidence of -0.1 or 1.1 raises `ValidationError` (schema enforcement)

---

### TC-014: Reasoning Trace Non-Empty and Signal-Referenced

**Type:** Unit
**Traces To:** FR-010, FS-002 → AC-004
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Construct an incident with three signals. Configure `MockLLMClient` to return a classification with a `reasoning` array referencing signal content.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `ClassificationResult.reasoning` is a non-empty array of strings
- Each entry is a non-empty string
- At least one entry references a specific signal from the incident

---

### TC-015: Low Confidence Below 0.7 for Empty Signals

**Type:** Unit
**Traces To:** FR-009, FR-060, FS-004 → AC-005
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Construct an incident with `signals = []`. Configure `MockLLMClient` to return a valid classification with confidence = 0.4, `low_confidence = true`.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `ClassificationResult.confidence < 0.7`
- `ClassificationResult.low_confidence = true`
- No fabricated metric values appear in reasoning trace

---

### TC-016: Ambiguous Signal Context — Non-Production Overrides Keyword (Q-001)

**Type:** Unit
**Traces To:** FR-059, FS-002 → AC-003
**Priority:** HIGH
**Module:** `src/agents/classification.py` (prompt behaviour validated via MockLLMClient scenario)

**Arrange:** Construct an incident with environment = staging, description containing "critical CPU" and "CRITICAL" alert language. Configure `MockLLMClient` to simulate the expected agent behaviour: Sev3, medium confidence, reasoning referencing both high-severity keyword and staging context.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `ClassificationResult.severity = "Sev3"` (or post-cap; verify post-cap test in TC-040)
- Reasoning trace contains both the keyword cue and the staging context cue
- `confidence` indicates medium uncertainty (< 0.8)

---

### TC-017: Security Incident Severity Classified Independently of Routing Override

**Type:** Unit
**Traces To:** FR-006 (security clause), FR-028, FS-002 → BR-022
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Construct a security incident with `category = security` but no confirmed service outage. Configure `MockLLMClient` to return Sev2 (partial impact, not Sev0) with reasoning citing "credential exposure, no confirmed outage".

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `ClassificationResult.severity = "Sev2"` (reflects actual impact, not auto-Sev0)
- Reasoning trace includes service impact assessment
- Security routing override is NOT applied by the Classification Agent (only by Routing Agent)

---

## Section 3: Classification Agent Fallback Tests

### TC-020: Classification Agent Failure After One Retry — Fallback Applied

**Type:** Unit
**Traces To:** FR-036, FR-038, FS-013 → BR-010
**Priority:** CRITICAL
**Module:** `src/agents/classification.py`

**Arrange:** Configure `MockLLMClient` to return two consecutive schema-invalid responses for the classification agent.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- Exactly one retry was attempted (verify `attempt_count = 2` recorded)
- Fallback result applied: `severity = "Sev1"`, `urgency = "High"`, `low_confidence = true`
- No `ValidationError` or exception propagates to the caller
- Result conforms to `classification.schema.json`

---

### TC-021: Schema Validation Failure — Retry Includes Validation Errors in Prompt Context

**Type:** Unit
**Traces To:** FR-036, FR-056, FS-013
**Priority:** HIGH
**Module:** `src/agents/classification.py`

**Arrange:** Configure `MockLLMClient` first call to return a response missing the `confidence` field; second call to return a valid response.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- First attempt fails Pydantic validation
- Validation errors (specifically "field `confidence` required") are appended to the second LLM call's prompt context
- Second call succeeds and returns a valid `ClassificationResult`
- Schema failure is logged before retry (FR-056)

---

### TC-022: Double Failure — Raw LLM Output Never Returned

**Type:** Unit
**Traces To:** FR-063, FS-013 → BR-011, AC-018
**Priority:** CRITICAL
**Module:** `src/agents/classification.py`

**Arrange:** Configure `MockLLMClient` to return two schema-invalid responses.

**Act:** Call `ClassificationAgent.run()` and capture the return value.

**Assert:**
- Return value conforms to `classification.schema.json` (fallback result)
- No raw LLM text string is returned at any point
- `triage_outcome` is not `"validation_failure"` at the classification level (fallback prevents this; orchestrator handles)

---

## Section 4: Non-Production Severity Cap Tests

### TC-040: Non-Production Cap — Sev0 Agent Output Capped to Sev3/Low

**Type:** Unit
**Traces To:** FR-012, FS-003 → BR-003, BR-004, AC-003
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py` (post-CLASSIFY override)

**Arrange:** Construct a staging environment incident. Configure `MockLLMClient` to return `severity = "Sev0"`, `urgency = "Critical"` from the classification agent.

**Act:** Run `runtime_handle_incident()` through the CLASSIFY state and post-CLASSIFY override.

**Assert:**
- Post-override `severity = "Sev3"` (not Sev0)
- Post-override `urgency = "Low"` (not Critical)
- Override is recorded in the reasoning trace
- Escalation mode is set to `autonomous`

---

### TC-041: Non-Production Cap — Urgency Always Overridden to Low Regardless of Agent Output

**Type:** Unit
**Traces To:** FR-012, FS-003 → BR-003
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Construct non-production incidents for each of the four urgency values (Critical, High, Medium, Low). Configure `MockLLMClient` to return the respective urgency values.

**Act:** Apply non-production cap to each.

**Assert:**
- All four result in `urgency = "Low"` after cap
- Override is recorded in reasoning trace for each (including when original was already Low)

---

### TC-042: Non-Production Cap — No HITL Triggered

**Type:** Unit
**Traces To:** FR-012, FR-040, FS-003 → BR-004
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Construct a staging incident. Configure `MockLLMClient` to produce a high-confidence classification.

**Act:** Run full pipeline through HITL_GATE.

**Assert:**
- `hitl_required = false`
- No HITL_GATE blocking or non-blocking path entered
- `escalation_mode = "autonomous"`
- `triage_outcome = "completed"`

---

## Section 5: Long Incident Text Tests

### TC-050: Incident Summary Generated for Description > 2000 Characters

**Type:** Unit
**Traces To:** FR-064, FS-005 → BR-023, AC-025
**Priority:** MEDIUM
**Module:** `src/agents/classification.py`

**Arrange:** Construct an incident with a description of 2001+ characters containing a stack trace and JSON payload. Configure `MockLLMClient` to return an `incident_summary` with the mandatory sections.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `ClassificationResult.incident_summary` is populated
- Summary contains the three mandatory sections in order: `**Error Code:**`, `**Service:**`, `**Primary Signal:**`
- Reasoning trace references extracted signals, not the full raw text

---

### TC-051: Incident Summary Not Triggered for Description ≤ 2000 Characters

**Type:** Unit
**Traces To:** FR-064, FS-005
**Priority:** LOW
**Module:** `src/agents/classification.py`

**Arrange:** Construct an incident with description of exactly 2000 characters.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- Summarisation is not triggered (threshold is strictly > 2000)
- `incident_summary` may be absent or null

---

### TC-052: Incident Summary — Error Code "N/A" When Not Present

**Type:** Unit
**Traces To:** FR-064, FS-005 → BR-023
**Priority:** LOW
**Module:** `src/agents/classification.py`

**Arrange:** Construct a long-description incident with no error code in the payload. Configure `MockLLMClient` to return `**Error Code:** N/A`.

**Act:** Call `ClassificationAgent.run()`.

**Assert:**
- `incident_summary` contains `**Error Code:** N/A`
- Section is not omitted when no error code is found

---

### TC-053: Plain Prose Incident Summary Is Invalid

**Type:** Unit
**Traces To:** FR-064, FS-005 → BR-023
**Priority:** LOW
**Module:** `src/agents/classification.py`

**Arrange:** Configure `MockLLMClient` to return a plain prose `incident_summary` without the mandatory section headers.

**Act:** Call `ClassificationAgent.run()` and validate the output schema.

**Assert:**
- If schema validation enforces the format, a `ValidationError` is raised
- If format is validated by code logic, the test asserts the format is rejected or flagged as invalid

---

## Section 6: Diagnosis Agent Tests

### TC-060: Root Cause Hypotheses — Ranked by Confidence

**Type:** Unit
**Traces To:** FR-013, FS-007 → AC-024
**Priority:** CRITICAL
**Module:** `src/agents/diagnosis.py`

**Arrange:** Construct a classification result with two signals. Configure `MockLLMClient` to return three hypotheses with confidence 0.9, 0.6, 0.3 in that order.

**Act:** Call `DiagnosisAgent.run(input, classification, llm_client)`.

**Assert:**
- `DiagnosisResult.hypotheses` contains three entries
- Entries are ordered highest to lowest confidence
- `most_likely_cause` equals the `cause` field of the first hypothesis

---

### TC-061: Every Hypothesis Has Non-Empty Evidence Array

**Type:** Unit
**Traces To:** FR-014, FS-004, FS-007 → AC-024 → BR-017
**Priority:** CRITICAL
**Module:** `src/agents/diagnosis.py`

**Arrange:** Configure `MockLLMClient` to return a diagnosis with three hypotheses each having `evidence = ["<signal ref>"]`.

**Act:** Call `DiagnosisAgent.run()`.

**Assert:**
- Each hypothesis entry has `evidence` array with at least one item
- No hypothesis has `evidence = []`

---

### TC-062: Unknowns Field Always Present

**Type:** Unit
**Traces To:** FR-015, FS-007
**Priority:** HIGH
**Module:** `src/agents/diagnosis.py`

**Arrange:** Configure two scenarios: one with populated `unknowns`, one with `unknowns = []` (no ambiguity).

**Act:** Call `DiagnosisAgent.run()` for each.

**Assert:**
- `DiagnosisResult.unknowns` is present in both cases (not absent/null)
- Empty array is valid when no unknowns exist

---

### TC-063: Sparse Signal Handling — Best-Effort Diagnosis Without Fabrication

**Type:** Unit
**Traces To:** FR-016, FR-060, FS-004 → BR-018, AC-005
**Priority:** CRITICAL
**Module:** `src/agents/diagnosis.py`

**Arrange:** Construct an incident with `signals = []`. Configure `MockLLMClient` to return a best-effort diagnosis with `low_confidence = true`, `unknowns` populated, and no fabricated metric values in evidence.

**Act:** Call `DiagnosisAgent.run()`.

**Assert:**
- Output conforms to `diagnosis.schema.json`
- `low_confidence = true`
- `unknowns` array is non-empty and describes missing signal types
- No evidence entry contains fabricated metric values or log messages

---

### TC-064: Affected Layer Uses Controlled Vocabulary

**Type:** Unit
**Traces To:** FR-017, FS-007
**Priority:** HIGH
**Module:** `src/agents/diagnosis.py`

**Arrange:** Configure `MockLLMClient` to return `affected_layer = "infrastructure"`.

**Act:** Call `DiagnosisAgent.run()`.

**Assert:**
- `DiagnosisResult.affected_layer` is one of: infrastructure, application, network, security, data, unknown
- Pydantic validation rejects any value outside this set

---

### TC-065: Cascading Failure — Root Trigger Identified, Not Cascade

**Type:** Unit
**Traces To:** FR-018, FR-061, FS-007 → AC-024
**Priority:** HIGH
**Module:** `src/agents/diagnosis.py`

**Arrange:** Construct an incident with description referencing three downstream service failures (Service A, B, C cascade). Configure `MockLLMClient` to identify Service A as root trigger with Services B and C in `unknowns`.

**Act:** Call `DiagnosisAgent.run()`.

**Assert:**
- `most_likely_cause` references Service A (root trigger), not B or C
- Services B and C appear in `unknowns` or as lower-confidence hypotheses
- Reasoning trace explicitly labels root trigger vs. cascade

---

### TC-066: Diagnosis Failure Fallback — Diagnosis Unavailable

**Type:** Unit
**Traces To:** FR-039, FS-013 → BR-010
**Priority:** HIGH
**Module:** `src/agents/diagnosis.py`

**Arrange:** Configure `MockLLMClient` to return two consecutive schema-invalid responses.

**Act:** Call `DiagnosisAgent.run()`.

**Assert:**
- `diagnosis_unavailable = true` is flagged
- No exception propagates to caller
- Return value allows orchestrator to proceed with null diagnosis to Recommendation Agent

---

## Section 7: Recommendation Agent Tests

### TC-070: Actionable Steps — At Least One High-Priority Action

**Type:** Unit
**Traces To:** FR-019, FR-020, FS-008
**Priority:** HIGH
**Module:** `src/agents/recommendation.py`

**Arrange:** Configure `MockLLMClient` to return three actions with priorities: high, medium, low in that order.

**Act:** Call `RecommendationAgent.run(input, classification, diagnosis, runbook_registry, llm_client)`.

**Assert:**
- `RecommendationResult.recommended_actions` has at least one entry with `priority = "high"`
- Actions are ordered high → medium → low
- Each action has a non-null, non-empty description

---

### TC-071: Rollback Option Present When Deployment Regression Identified

**Type:** Unit
**Traces To:** FR-021, FS-008
**Priority:** MEDIUM
**Module:** `src/agents/recommendation.py`

**Arrange:** Configure diagnosis result where top hypothesis is `deployment regression`. Configure `MockLLMClient` to return `rollback_option = "Rollback service X to version 2.1.0"`.

**Act:** Call `RecommendationAgent.run()`.

**Assert:**
- `RecommendationResult.rollback_option` is non-null and describes the specific rollback action

---

### TC-072: Rollback Option Null When No Deployment Change Implicated

**Type:** Unit
**Traces To:** FR-021, FS-008
**Priority:** MEDIUM
**Module:** `src/agents/recommendation.py`

**Arrange:** Configure diagnosis without deployment regression in top hypothesis.

**Act:** Call `RecommendationAgent.run()`.

**Assert:**
- `RecommendationResult.rollback_option = null`

---

### TC-073: Runbook Reference Always Populated — Default When No Match

**Type:** Unit
**Traces To:** FR-022, FS-008
**Priority:** HIGH
**Module:** `src/agents/recommendation.py`

**Arrange:** Configure two scenarios: one where runbook_registry matches the category/layer, one where no match exists (unmapped combination).

**Act:** Call `RecommendationAgent.run()` for each.

**Assert:**
- Both return non-null `runbook_ref`
- Unmatched scenario returns `"RB-DEFAULT-ONCALL-001"` (the default)

---

### TC-074: Recommendation Confidence Score in [0.0, 1.0]

**Type:** Unit
**Traces To:** FR-023, FS-008
**Priority:** MEDIUM
**Module:** `src/agents/recommendation.py`

**Arrange:** Configure `MockLLMClient` to return confidence = 0.75.

**Act:** Call `RecommendationAgent.run()`.

**Assert:**
- `RecommendationResult.confidence` is a float in [0.0, 1.0]
- Pydantic validation rejects values outside this range

---

### TC-075: Recommendation With Null Diagnosis — Graceful Handling

**Type:** Unit
**Traces To:** FR-039, FS-008
**Priority:** HIGH
**Module:** `src/agents/recommendation.py`

**Arrange:** Pass `diagnosis = None` (diagnosis unavailable fallback path) with a valid classification result.

**Act:** Call `RecommendationAgent.run()`.

**Assert:**
- Returns a valid `RecommendationResult` without raising an exception
- `runbook_ref` is populated with default
- `recommendations_unvalidated = true`

---

## Section 8: Priority Computation Tests

### TC-080: Priority Matrix — All 16 Cells Produce Exactly One P-Value

**Type:** Unit
**Traces To:** FR-030, FS-006 → BR-005, BR-006, AC-006
**Priority:** CRITICAL
**Module:** `src/orchestrator/priority.py`

**Arrange:** Enumerate all 16 combinations: Sev0/Sev1/Sev2/Sev3 × Critical/High/Medium/Low.

**Act:** Call `compute_priority(severity, urgency)` for each combination.

**Assert:**
- Each combination returns exactly one value from {P1, P2, P3, P4}
- Matrix matches the spec:
  - Sev0 × any → P1
  - Sev1 × Critical → P1; Sev1 × High → P1; Sev1 × Medium → P2; Sev1 × Low → P2
  - Sev2 × Critical → P2; Sev2 × High → P2; Sev2 × Medium → P3; Sev2 × Low → P3
  - Sev3 × Critical → P3; Sev3 × High → P4; Sev3 × Medium → P4; Sev3 × Low → P4
- No range expressions appear in any return value

---

### TC-081: No Agent Output Contains Priority Field

**Type:** Static Analysis
**Traces To:** FR-030, FS-006 → BR-006, AC-029
**Priority:** HIGH
**Module:** `src/agents/` (all agent modules)

**Act:** `grep -r "priority" src/agents/` on output model definitions.

**Assert:**
- `ClassificationResult`, `DiagnosisResult`, `RecommendationResult`, `RoutingResult` Pydantic models do not define a `priority` field
- Only `DecisionRecord` (`src/schemas/decision.py`) contains `priority`

---

### TC-082: Priority Computed by Orchestrator — Not Passed Through Agents

**Type:** Integration
**Traces To:** FR-030, FR-033, FS-006, FS-013 → BR-006
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Ingest a valid incident. Inject `MockLLMClient`.

**Act:** Run `runtime_handle_incident()`. Inspect each agent call's input parameters.

**Assert:**
- `ClassificationAgent.run()` does not receive `priority` as input
- `DiagnosisAgent.run()` does not receive `priority` as input
- `RecommendationAgent.run()` does not receive `priority` as input
- `RoutingAgent.run()` receives `priority` as input (computed by orchestrator before ROUTE)
- `DecisionRecord.priority` equals the deterministic matrix result from CLASSIFY output

---

### TC-083: Priority Computation — Non-Production Uses Capped Values (Sev3 × Low = P4)

**Type:** Unit
**Traces To:** FR-012, FR-030, FS-003, FS-006
**Priority:** HIGH
**Module:** `src/orchestrator/priority.py` + `src/orchestrator/runtime.py`

**Arrange:** Construct a staging incident. Configure `MockLLMClient` to return Sev0/Critical.

**Act:** Apply non-production cap then compute priority.

**Assert:**
- Priority computed from capped values: Sev3 × Low = P4
- Not from agent's Sev0 × Critical (which would be P1)

---

### TC-084: Priority Computation — Classification Fallback Uses Sev1+High = P1

**Type:** Unit
**Traces To:** FR-038, FR-030, FS-013 → FS-006
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to return two schema-invalid responses (double failure → fallback applies).

**Act:** Run through CLASSIFY state including priority computation.

**Assert:**
- Priority computed from fallback values: Sev1 × High = P1
- PRIORITY_COMPUTE step runs on fallback values (same code path as normal)
- P1 → HITL triggered (TC-110 validates this)

---

## Section 9: State Machine and Orchestration Tests

### TC-090: State Machine — Fixed Execution Order INGEST→CLASSIFY→PRIORITY_COMPUTE→DIAGNOSE→RECOMMEND→ROUTE→HITL_GATE→COMPLETE

**Type:** Integration
**Traces To:** FR-033, FS-013 → BR-005
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Instrument `runtime_handle_incident()` to record each state entered in order. Inject `MockLLMClient` configured for a P3 autonomous incident (full pipeline, no HITL).

**Act:** Run full pipeline.

**Assert:**
- States entered in order: INGEST, CLASSIFY, PRIORITY_COMPUTE, DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE, COMPLETE
- No state is skipped
- HITL_GATE is entered even for autonomous/degraded incidents (evaluates to no-HITL)

---

### TC-091: Schema Validated at Every State Transition

**Type:** Integration
**Traces To:** FR-035, FS-013
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to return valid outputs. Intercept each schema validation call.

**Act:** Run full pipeline.

**Assert:**
- `classification.schema.json` validated before DIAGNOSE is called
- `diagnosis.schema.json` validated before RECOMMEND is called
- `recommendation.schema.json` validated before ROUTE is called
- `routing.schema.json` validated before HITL_GATE is entered
- Each validation produces no errors for valid MockLLMClient outputs

---

### TC-092: Schema Validation Failure Prevents Next State Entry

**Type:** Integration
**Traces To:** FR-035, FS-013
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to return an invalid `ClassificationResult` on both attempts.

**Act:** Run pipeline through CLASSIFY fallback.

**Assert:**
- DIAGNOSE is not called with the invalid classification output
- Fallback result is used instead
- Schema validation prevented propagation of invalid data

---

### TC-093: Single Retry per Agent Failure — No More Than One

**Type:** Unit
**Traces To:** FR-036, FS-013 → BR-010
**Priority:** CRITICAL
**Module:** `src/agents/classification.py` (and all agent modules)

**Arrange:** Track call count on `MockLLMClient`. Configure first and second calls to return schema-invalid responses.

**Act:** Call agent `run()`.

**Assert:**
- LLM client was called exactly twice (one initial + one retry)
- No third call is made regardless of second failure
- Fallback path fires after second failure

---

### TC-094: No Agent Calls Another Agent Directly

**Type:** Static Analysis + Unit
**Traces To:** FR-034, FS-013 → AC-029 → BR-011
**Priority:** CRITICAL
**Module:** `src/agents/` (all)

**Act (static):** Search `src/agents/classification.py`, `src/agents/diagnosis.py`, `src/agents/recommendation.py`, `src/agents/routing.py` for imports of other agent modules.

**Assert (static):**
- No cross-agent imports found
- No direct function calls to other agents within any agent module

**Act (unit):** Run each agent `run()` function in isolation with only `MockLLMClient` and required input schemas.

**Assert (unit):**
- Each agent executes completely without instantiating or calling any other agent

---

### TC-095: All State Transitions Logged

**Type:** Integration
**Traces To:** FR-037, FR-057, FS-015
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py` + `src/repository/` (InMemoryRepository)

**Arrange:** Configure `InMemoryRepository`. Run full P3 pipeline.

**Act:** After pipeline completes, query all logged state transitions.

**Assert:**
- At least 8 log entries exist (one per state: INGEST, CLASSIFY, DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE, COMPLETE, plus PRIORITY_COMPUTE)
- Each entry contains: `incident_id`, `source_state`, `target_state`, `timestamp`, `agent_name`
- All timestamps are UTC ISO-8601 strings

---

### TC-096: Classification Agent Failure Fallback — Full Orchestrator Path

**Type:** Integration
**Traces To:** FR-038, FS-013
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to fail classification twice. Other agents succeed.

**Act:** Run `runtime_handle_incident()`.

**Assert:**
- `DecisionRecord.classification.severity = "Sev1"`, `urgency = "High"`, `low_confidence = true`
- Priority computed from fallback: P1
- HITL is triggered (P1 rule; verified in TC-110)
- Pipeline continues through DIAGNOSE, RECOMMEND, ROUTE with the fallback classification
- No exception propagates to caller

---

### TC-097: Diagnosis Failure Fallback — Recommendation Receives Null Diagnosis

**Type:** Integration
**Traces To:** FR-039, FS-013
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to fail diagnosis twice (two schema-invalid responses). Recommendation agent configured to handle null diagnosis.

**Act:** Run pipeline.

**Assert:**
- `diagnosis_unavailable = true` in decision record
- `RecommendationAgent.run()` is called with `diagnosis = None`
- Recommendation returns valid output with `recommendations_unvalidated = true`
- Pipeline continues to ROUTE and COMPLETE

---

### TC-098: Routing Failure Fallback — Default On-Call Team Assigned

**Type:** Integration
**Traces To:** FR-027, FR-039, FS-009 → BR-009
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to fail routing twice.

**Act:** Run pipeline.

**Assert:**
- `RoutingResult.target_team` is the default on-call team (non-null)
- `routing_fallback = true`
- `routing_confidence = "low"`
- `Triage_Decision_Completed` event payload includes `routing_fallback = true`

---

### TC-099: Recommendation Failure Fallback — Default Runbook Returned

**Type:** Integration
**Traces To:** FR-039, FS-013
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to fail recommendation twice.

**Act:** Run pipeline.

**Assert:**
- `RecommendationResult.runbook_ref = "RB-DEFAULT-ONCALL-001"`
- `recommendations_unvalidated = true`
- Routing Agent still called after recommendation fallback

---

## Section 10: HITL Gate Tests

### TC-110: P1 Incident — HITL Always Triggered

**Type:** Integration
**Traces To:** FR-032, FR-040, FS-010 → BR-007, AC-007
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py` + `src/orchestrator/runtime.py`

**Arrange:** Configure `MockLLMClient` to return Sev0/Critical classification (P1). All other agents succeed.

**Act:** Run pipeline through HITL_GATE.

**Assert:**
- `evaluate_hitl_gate()` returns `hitl_required = true`
- `HITL_Review_Required` event is emitted
- No `COMPLETE` state reached without human action
- `DecisionRecord.hitl_required = true`

---

### TC-111: P1 Sev0 — Blocking HITL Mode

**Type:** Integration
**Traces To:** FR-041, FS-011 → AC-011
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev0/Critical classification (P1). Configure pipeline to pause at HITL_GATE.

**Act:** Verify blocking behaviour: no final decision returned until approval event.

**Assert:**
- Orchestrator pauses at HITL_GATE external event wait
- No `DecisionRecord` is written to repository before approval
- After approval event: final decision assembled, `triage_outcome = "completed"`

---

### TC-112: P1 Sev1 — Non-Blocking HITL Mode

**Type:** Integration
**Traces To:** FR-042, FS-011
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev1/Critical classification (P1). Configure non-blocking mode.

**Act:** Verify non-blocking: preliminary decision returned immediately.

**Assert:**
- Preliminary decision returned with `triage_outcome = "pending_human_review"` before human action
- Human review proceeds in parallel
- After approval: final decision with `triage_outcome = "completed"`

---

### TC-113: P3/P4 Non-Security — HITL Bypassed

**Type:** Integration
**Traces To:** FR-040, FS-010 → AC-007
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/Medium classification (P3), category = infra, confidence = 0.8.

**Act:** Run through HITL_GATE.

**Assert:**
- `evaluate_hitl_gate()` returns `hitl_required = false`
- No `HITL_Review_Required` event emitted
- Pipeline advances directly to COMPLETE
- `triage_outcome = "completed"`

---

### TC-114: Sev3+Critical (P3) — Bypasses HITL (Intentional)

**Type:** Unit
**Traces To:** FR-030, FR-040, FS-006, FS-010 → FR-030 design intent note
**Priority:** MEDIUM
**Module:** `src/orchestrator/hitl_gate.py` + `src/orchestrator/priority.py`

**Arrange:** Sev3/Critical classification (computes P3), category = infra, confidence = 0.9.

**Act:** Compute priority then evaluate HITL gate.

**Assert:**
- Priority = P3 (not P1)
- `hitl_required = false`
- Comment in test documents this is intentional per FR-030 design note

---

### TC-115: P2 Incident — HITL Not Triggered When Confidence >= 0.5 and Not Security

**Type:** Unit
**Traces To:** FR-031, FR-040, FS-010
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/Critical classification (P2), category = infra, confidence = 0.75.

**Act:** Evaluate HITL gate.

**Assert:**
- `hitl_required = false`
- P2 without low-confidence and without security category → no HITL

---

### TC-116: Low Confidence HITL Trigger — P2 Incident with Confidence < 0.5

**Type:** Unit
**Traces To:** FR-011, FR-040, FS-010 → AC-009
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/Critical classification (P2), category = app, confidence = 0.42.

**Act:** Evaluate HITL gate.

**Assert:**
- `hitl_required = true` (low-confidence P2 rule fires)
- HITL mode = `non_blocking` (low-confidence sole trigger, not Sev0)
- `low_confidence` flag present in HITL notification

---

### TC-117: Low Confidence HITL — P3 or P4 Incident Still Triggers HITL

**Type:** Unit
**Traces To:** FR-011, FR-040, FS-010 → AC-009
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev3/Low classification (P4), category = app, confidence = 0.30.

**Act:** Evaluate HITL gate.

**Assert:**
- `hitl_required = true` (low-confidence rule fires unconditionally per FR-011)
- HITL mode = `non_blocking` (low-confidence sole trigger)

---

### TC-118: Low Confidence for Sev0 (P1) — P1 Rule Governs Mode, Not Low-Confidence Rule

**Type:** Unit
**Traces To:** FR-011, FR-040, FR-041, FS-010, FS-011
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev0/High classification (P1), confidence = 0.3.

**Act:** Evaluate HITL gate.

**Assert:**
- `hitl_required = true` (both P1 rule and low-confidence rule fire)
- HITL mode = `blocking` (P1/Sev0 governs mode per FR-041, not low-confidence rule)
- Low-confidence acts as additional trigger, does not change mode

---

### TC-119: Low Confidence HITL — Notification Includes low_confidence Flag

**Type:** Integration
**Traces To:** FR-011, FS-010 → AC-009
**Priority:** MEDIUM
**Module:** `src/orchestrator/runtime.py` + `src/notifications/publisher.py`

**Arrange:** Confidence < 0.5 incident (P3, non-security). Inject `MockLLMClient`.

**Act:** Run pipeline through HITL_GATE. Capture notification event.

**Assert:**
- `HITL_Review_Required` event payload includes `low_confidence: true`

---

## Section 11: Security Routing Override Tests

### TC-120: Security Incident Routes to security-ops Unconditionally

**Type:** Integration
**Traces To:** FR-028, FR-062, FS-009 → BR-008, AC-008
**Priority:** CRITICAL
**Module:** `src/agents/routing.py` + `src/orchestrator/runtime.py`

**Arrange:** Construct incident with category = security (any severity). Configure routing-config.yaml with security-ops team.

**Act:** Run through ROUTE state.

**Assert:**
- `RoutingResult.target_team = "security-ops"`
- `infrastructure-ops` is NOT assigned as primary team
- Security override recorded in routing reasoning trace

---

### TC-121: Security Incident — HITL Triggered Regardless of Priority

**Type:** Integration
**Traces To:** FR-028, FR-040, FR-062, FS-010 → BR-008, AC-008
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Four test cases: security incidents at Sev0, Sev1, Sev2, Sev3 (P1, P1, P2, P3/P4 respectively).

**Act:** Evaluate HITL gate for each.

**Assert:**
- All four: `hitl_required = true`
- Security rule fires regardless of computed priority or confidence level

---

### TC-122: Security Incident Sev2 — Escalation Mode Updated from degraded to non_blocking

**Type:** Unit
**Traces To:** FR-026, FR-028, FS-009 → BR-026, AC-008
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/High security incident (FR-026 table → mode = degraded initially). Security override fires.

**Act:** Evaluate HITL gate with security override active.

**Assert:**
- `escalation_mode` updated to `non_blocking` in decision record (Sev2 HITL override → non_blocking per BR-026)
- `degraded_mode_activated` event is NOT emitted
- HITL_GATE is not pass-through; HITL is triggered

---

### TC-123: Security Incident — Infrastructure Signals Do Not Override Routing to infra-ops

**Type:** Unit
**Traces To:** FR-062, FS-009 → AC-008
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Security incident with `affected_layer = "infrastructure"` in diagnosis. Configure `MockLLMClient` routing to return security-ops.

**Act:** Call `RoutingAgent.run()`.

**Assert:**
- `target_team = "security-ops"` (security override fires)
- `infrastructure-ops` is not assigned even though affected_layer = infrastructure

---

### TC-124: Security Incident Sev3 (P4) — Hard Gate Still Triggers HITL

**Type:** Unit
**Traces To:** FR-062, FS-010 → AC-008
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev3/Low security incident → P4. Without security override, P4 would bypass HITL.

**Act:** Evaluate HITL gate.

**Assert:**
- Security rule fires: `hitl_required = true`
- `target_team = "security-ops"`
- P4 rule does not prevent HITL for security category

---

### TC-125: Security Override Recorded in Audit Trail and Routing Reasoning Trace

**Type:** Integration
**Traces To:** FR-028, FR-044, FS-009
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py` + `InMemoryRepository`

**Arrange:** Run a security incident through the full pipeline.

**Act:** Query routing reasoning trace and audit log after COMPLETE.

**Assert:**
- Routing reasoning trace contains an entry referencing the security routing override
- Audit trail records the security override with `incident_id` and `target_team = "security-ops"`

---

## Section 12: HITL Workflow Tests

### TC-130: Blocking HITL — 15-Minute Timeout Escalates and Re-Enters PENDING_APPROVAL

**Type:** Integration
**Traces To:** FR-046, FS-011 → BR-015, AC-011
**Priority:** CRITICAL
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Sev0 blocking HITL. Configure timeout to 1 second for testing. Set initial escalation level to L2.

**Act:** Wait for timeout without submitting approval action.

**Assert:**
- After timeout: escalation level increases (L2 → SEV_ESCALATION)
- `HITL_Timeout_Escalation` event emitted with `incident_id`, `timeout_elapsed_seconds`, `new_escalation_level`
- Incident re-enters PENDING_APPROVAL (does NOT advance to COMPLETE)
- Incident is still in PENDING_APPROVAL after timeout, waiting for human action

---

### TC-131: Non-Blocking HITL — 30-Minute Timeout Behaviour

**Type:** Integration
**Traces To:** FR-046, FS-011 → BR-015
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Sev1 non-blocking HITL. Configure timeout to 1 second. Current level = L2.

**Act:** Wait for timeout.

**Assert:**
- `HITL_Timeout_Escalation` event emitted
- Escalation level increases
- Incident does NOT auto-advance to COMPLETE

---

### TC-132: HITL Timeout Values Read From Environment Variables

**Type:** Unit + Static Analysis
**Traces To:** FR-046, FS-011 → AC-030
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py` + `src/orchestrator/hitl_gate.py`

**Act (static):** `grep -r "15\|30\|900\|1800" src/` to find hardcoded timeout values.

**Assert (static):** No hardcoded timeout minutes/seconds in application code.

**Act (unit):** Set `HITL_TIMEOUT_SEV0_MINUTES = 5` in environment. Run Sev0 HITL.

**Assert (unit):** Timeout fires after 5 minutes (not hardcoded 15).

---

### TC-133: Human Approve Action — triage_outcome = "completed"

**Type:** Integration
**Traces To:** FR-043, FR-045, FS-011
**Priority:** HIGH
**Module:** `src/api/hitl.py` + `src/orchestrator/runtime.py`

**Arrange:** P1 incident in PENDING_APPROVAL state. Submit `HumanApproval` event with `action = "approve"` and valid `approver_id`.

**Act:** Submit approval.

**Assert:**
- Orchestrator resumes
- `DecisionRecord.triage_outcome = "completed"`
- Final decision written to `decision_traces`
- Audit trail entry created with `action = "approve"`, `overridden_by = approver_id`

---

### TC-134: Human Override — Bounded Fields Only; Immutable Fields Rejected

**Type:** Unit
**Traces To:** FR-043, FS-011 → BR-012, AC-010
**Priority:** HIGH
**Module:** `src/api/hitl.py` + `src/schemas/hitl.py`

**Arrange:** Submit `HumanApproval` event with `override_fields` containing: valid field `severity = "Sev0"` and invalid field `incident_id = "TAMPERED"`.

**Act:** Validate `HITLActionEvent` Pydantic model.

**Assert:**
- Override for `incident_id` is rejected by Pydantic validation (immutable field)
- Override for `severity` is accepted
- HTTP 422 returned for payload containing immutable field override

---

### TC-135: Override — Severity/Urgency Change Triggers Priority Recomputation

**Type:** Integration
**Traces To:** FR-043, FR-044, FS-011 → BR-013, AC-010
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** P2 incident in PENDING_APPROVAL. Submit override: `severity = "Sev0"`, `urgency = "Critical"`.

**Act:** Process override.

**Assert:**
- New priority = P1 (Sev0 × Critical)
- `hitl_required` re-evaluated: P1 forces HITL (HITL_GATE re-evaluated)
- Audit trail entry includes `recomputed_priority = "P1"`, `previous_priority = "P2"`, `hitl_requirement_changed = true`

---

### TC-136: Sev1 Preliminary Decision Superseded by Override — Correction Event Emitted

**Type:** Integration
**Traces To:** FR-042, FS-011 → AC-012
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py` + `src/notifications/publisher.py`

**Arrange:** P1 Sev1 non-blocking incident. Preliminary decision returned. Then submit override action.

**Act:** Submit override after preliminary returned.

**Assert:**
- Preliminary decision record marked as `superseded`
- Final decision record reflects override values
- Correction event emitted on `notification-events` topic with: `incident_id`, changed fields, `superseded_at`
- `supersedes_preliminary = true` in correction event

---

### TC-137: Escalate Action — Re-Enters ROUTE State

**Type:** Integration
**Traces To:** FR-043, FS-011
**Priority:** MEDIUM
**Module:** `src/orchestrator/runtime.py`

**Arrange:** P1 incident in PENDING_APPROVAL. Submit `action = "escalate"`.

**Act:** Process escalation.

**Assert:**
- Orchestrator re-enters ROUTE state
- Escalation level increases
- Updated routing result recorded in decision

---

### TC-138: Override Audit Trail — All Required Fields Captured

**Type:** Integration
**Traces To:** FR-044, FS-011 → AC-010
**Priority:** HIGH
**Module:** `src/repository/` (audit log)

**Arrange:** Submit override with `target_team` change from `app-ops` to `platform-ops`.

**Act:** Retrieve audit trail entry.

**Assert:**
- Entry contains: `incident_id`, `field_overridden = "target_team"`, `original_value = "app-ops"`, `new_value = "platform-ops"`, `overridden_by`, `overridden_at` (ISO-8601)

---

### TC-139: P1 Confirmation Dialog Inaccessible Without Authentication

**Type:** Integration
**Traces To:** NFR-009, FS-017
**Priority:** HIGH
**Module:** `src/api/hitl.py`

**Arrange:** Submit HITL action (approve) without Azure AD token.

**Act:** Call `POST /incidents/{id}/actions` without `Authorization` header.

**Assert:**
- HTTP 401 returned
- No HITL action is processed
- No audit trail entry created for unauthenticated attempt

---

## Section 13: Degraded Mode Tests

### TC-140: Sev2 Production Incident — Degraded Mode, HITL_GATE Pass-Through

**Type:** Integration
**Traces To:** FR-067, FS-012 → AC-013, AC-014
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/High production incident, category = app, confidence = 0.82 (no HITL override rules fire).

**Act:** Run full pipeline.

**Assert:**
- HITL_GATE entered (no skip per FR-033)
- HITL_GATE evaluates to no-HITL (degraded mode pass-through)
- No `HITL_Review_Required` event emitted
- `triage_outcome = "degraded_result"`
- `degraded_mode_activated` event emitted to `notification-events`

---

### TC-141: Sev2 Security Incident — Security Override Supersedes Degraded Mode

**Type:** Unit
**Traces To:** FR-028, FR-067, FS-012 → AC-008
**Priority:** CRITICAL
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2 production incident with category = security. Initial `escalation_mode = degraded` from routing table.

**Act:** Evaluate HITL gate.

**Assert:**
- Security rule fires: `hitl_required = true`
- `escalation_mode` updated to `non_blocking` (Sev2 security override)
- `degraded_mode_activated` event NOT emitted
- HITL proceeds normally

---

### TC-142: Sev2 Low-Confidence Incident — Low-Confidence Override Supersedes Degraded Mode

**Type:** Unit
**Traces To:** FR-011, FR-067, FS-012
**Priority:** HIGH
**Module:** `src/orchestrator/hitl_gate.py`

**Arrange:** Sev2/Medium production incident, confidence = 0.40. `escalation_mode = degraded` from routing.

**Act:** Evaluate HITL gate.

**Assert:**
- Low-confidence rule fires: `hitl_required = true`
- `degraded_mode_activated` event NOT emitted
- HITL mode = `non_blocking`

---

### TC-143: Degraded Mode — triage_outcome = "degraded_result"

**Type:** Unit
**Traces To:** FR-067, FS-012 → AC-013
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Sev2 non-security, high-confidence incident.

**Act:** Run to COMPLETE.

**Assert:**
- `DecisionRecord.triage_outcome = "degraded_result"`
- Not `"completed"` (that value is for human-approved or autonomous P3/P4)

---

### TC-144: Degraded Mode — Both Events Emitted

**Type:** Integration
**Traces To:** FR-066, FR-067, FS-016
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev2 degraded mode incident.

**Act:** Run to COMPLETE. Capture all events emitted.

**Assert:**
- `Triage_Decision_Completed` event emitted
- `degraded_mode_activated` event emitted
- Both events contain `incident_id`
- `degraded_mode_activated` payload includes: `incident_id`, `priority`, `severity`, `urgency`, `target_team`, `escalation_level`, `timestamp`

---

### TC-145: Escalation Mode Table — Sev3 Production Always autonomous

**Type:** Unit
**Traces To:** FR-026, FS-009 → AC-014
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Four test cases: Sev3 × Critical/High/Medium/Low (production environment).

**Act:** Determine escalation mode for each.

**Assert:**
- All four return `escalation_mode = "autonomous"`

---

### TC-146: Escalation Mode Table — Sev0 Production Always blocking

**Type:** Unit
**Traces To:** FR-026, FS-009 → AC-014
**Priority:** CRITICAL
**Module:** `src/agents/routing.py`

**Arrange:** Four test cases: Sev0 × Critical/High/Medium/Low (production environment).

**Act:** Determine escalation mode for each.

**Assert:**
- All four return `escalation_mode = "blocking"`

---

### TC-147: Escalation Mode Table — Sev1+Medium and Sev1+Low Map to degraded

**Type:** Unit
**Traces To:** FR-026, FS-009 → FR-026 Sev1+Medium/Low rationale
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Two test cases: Sev1/Medium and Sev1/Low (production).

**Act:** Determine escalation mode for each.

**Assert:**
- Both return `escalation_mode = "degraded"` (not `non_blocking`)
- Rationale: these map to P2, which does not trigger HITL unless security or low-confidence

---

### TC-148: Escalation Mode Table — Sev2 All Urgency Levels Are degraded

**Type:** Unit
**Traces To:** FR-026, FS-009 → AC-014
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Four test cases: Sev2 × Critical/High/Medium/Low (production).

**Act:** Determine escalation mode for each.

**Assert:**
- All four return `escalation_mode = "degraded"`

---

## Section 14: Human Override Cascade Tests

### TC-150: Override severity → Priority Recomputed → HITL Re-Evaluated

**Type:** Integration
**Traces To:** FR-043, FR-044, FS-011 → BR-013, AC-010
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** P2 incident (Sev2/High) in PENDING_APPROVAL. Submit override: `severity = "Sev0"`.

**Act:** Process override.

**Assert:**
- Priority recomputed: Sev0 × High = P1
- `hitl_required` re-evaluated: P1 forces HITL
- Decision advances with blocking mode for Sev0
- Audit trail: `recomputed_priority = "P1"`, `previous_priority = "P2"`, `hitl_requirement_changed = true`

---

### TC-151: Override urgency → Priority Recomputed

**Type:** Integration
**Traces To:** FR-043, FR-044, FS-011 → BR-013
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Sev1/Low (P2) incident. Override `urgency = "Critical"`.

**Act:** Process override.

**Assert:**
- New priority: Sev1 × Critical = P1
- HITL re-evaluated with P1
- Audit trail includes recomputed priority fields

---

### TC-152: Override Non-Priority Field — No Priority Recompute

**Type:** Unit
**Traces To:** FR-043, FS-011
**Priority:** MEDIUM
**Module:** `src/orchestrator/runtime.py`

**Arrange:** P2 incident. Override `target_team = "platform-ops"` (no severity/urgency change).

**Act:** Process override.

**Assert:**
- Priority remains P2 (no recomputation)
- `hitl_requirement_changed = false` (or field absent in audit trail)
- Only `target_team` change recorded in audit

---

### TC-153: Override Supersedes Preliminary — Correction Event Contains Only Changed Fields

**Type:** Integration
**Traces To:** FR-042, FS-011 → AC-012
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev1 non-blocking preliminary returned. Override `target_team` and `escalation_level`.

**Act:** Submit override. Capture correction event.

**Assert:**
- Correction event payload contains only `target_team` and `escalation_level` as changed fields
- Unchanged fields are not included in correction payload
- `superseded_at` timestamp is present

---

## Section 15: Notification Event Tests

### TC-160: Triage_Decision_Completed Event — Required Fields

**Type:** Integration
**Traces To:** FR-066, FS-016 → AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Run a P3/P4 autonomous incident to COMPLETE.

**Act:** Capture `Triage_Decision_Completed` event.

**Assert:**
- Event payload contains: `incident_id`, `priority`, `target_team`, `escalation_level`, `triage_outcome`, `timestamp`
- All fields are non-null
- `routing_fallback` is NOT present (unless fallback routing was applied)

---

### TC-161: Triage_Decision_Completed — routing_fallback Included When Fallback Applied

**Type:** Integration
**Traces To:** FR-039, FR-066, FS-016 → BR-024
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Run incident where Routing Agent fails twice (fallback routing applied).

**Act:** Capture event.

**Assert:**
- `Triage_Decision_Completed` event includes `routing_fallback = true`

---

### TC-162: HITL_Review_Required Event — Required Fields and dashboard_url Construction

**Type:** Integration
**Traces To:** FR-066, FS-016 → AC-026, AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Set `DASHBOARD_BASE_URL = "https://hitl.example.com"`. Run P1 incident to HITL_GATE.

**Act:** Capture `HITL_Review_Required` event.

**Assert:**
- Event payload contains: `incident_id`, `priority`, `escalation_level`, `hitl_mode`, `dashboard_url`
- `dashboard_url = "https://hitl.example.com/incidents/{incident_id}"`
- `dashboard_url` is constructed from env var, not hardcoded

---

### TC-163: HITL_Review_Required — dashboard_url Uses DASHBOARD_BASE_URL From Environment

**Type:** Unit
**Traces To:** FR-066, FS-016 → AC-026
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Set `DASHBOARD_BASE_URL = "https://different-env.example.com"`. P1 incident.

**Act:** Capture event.

**Assert:**
- `dashboard_url` uses the new env var value

**Act (negative):** Remove `DASHBOARD_BASE_URL` env var.

**Assert:** Runtime raises a configuration error or logs a clear missing-env-var error (env var is required, not optional).

---

### TC-164: HITL_Timeout_Escalation Event Emitted on Timeout

**Type:** Integration
**Traces To:** FR-046, FR-066, FS-011 → AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev0 blocking incident. Configure timeout = 1 second.

**Act:** Wait for timeout. Capture events.

**Assert:**
- `HITL_Timeout_Escalation` event emitted
- Payload includes: `incident_id`, `timeout_elapsed_seconds`, `new_escalation_level`

---

### TC-165: Correction Event Emitted When Preliminary Superseded

**Type:** Integration
**Traces To:** FR-042, FR-066, FS-016 → AC-012, AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev1 non-blocking preliminary returned. Submit override.

**Act:** Capture events on notification bus.

**Assert:**
- Correction event emitted on `notification-events` topic
- Payload includes: `incident_id`, changed fields only, `superseded_at`

---

### TC-166: degraded_mode_activated Event — Required Fields

**Type:** Integration
**Traces To:** FR-067, FR-066, FS-016 → AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev2 non-security, high-confidence incident.

**Act:** Run to COMPLETE. Capture `degraded_mode_activated` event.

**Assert:**
- Payload contains: `incident_id`, `priority`, `severity`, `urgency`, `target_team`, `escalation_level`, `timestamp`
- Event is published to `notification-events` topic

---

### TC-167: degraded_mode_activated NOT Emitted When HITL Override Fires

**Type:** Unit
**Traces To:** FR-067, FS-012
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Sev2 security incident (HITL override fires via security rule).

**Act:** Run pipeline.

**Assert:**
- `degraded_mode_activated` event is NOT emitted
- `HITL_Review_Required` event is emitted (security HITL)

---

### TC-168: All Five Event Types Emitted Over Five Separate Scenario Runs

**Type:** Integration
**Traces To:** FR-066, FS-016 → AC-027
**Priority:** HIGH
**Module:** `src/notifications/publisher.py`

**Arrange:** Five separate incident scenarios each triggering one of: Triage_Decision_Completed, HITL_Review_Required, HITL_Timeout_Escalation, correction event, degraded_mode_activated.

**Act:** Run all five scenarios. Collect all events from mock event bus.

**Assert:**
- All five event types are observed
- Each event has non-null `incident_id`
- All events are queryable by `incident_id` in audit trail

---

## Section 16: Evaluation Pipeline Tests

### TC-170: Evaluation Pipeline — Processes All Incidents Without Unhandled Exceptions

**Type:** Integration (eval pipeline)
**Traces To:** FR-048, FS-014
**Priority:** HIGH
**Module:** `eval/run_eval.py`

**Arrange:** Synthetic dataset of ≥ 100 labelled incidents. Run with `--mock` flag.

**Act:** Execute `python eval/run_eval.py --mock`.

**Assert:**
- Pipeline completes without raising an unhandled exception
- Agent outputs written to `eval/reports/`
- One result per incident in evaluation report

---

### TC-171: CI Gate — Severity Classification Accuracy ≥ 85%

**Type:** Evaluation
**Traces To:** FR-050, NFR-003, FS-014 → AC-016
**Priority:** CRITICAL
**Module:** `eval/run_eval.py`

**Arrange:** Synthetic dataset with ground truth `expected_severity` per incident. `MockLLMClient` configured to match ground truth for ≥ 85% of incidents.

**Act:** Run evaluation pipeline. Read classification accuracy from report.

**Assert:**
- Classification accuracy >= 0.85
- Pipeline exits with code 0

**Negative case:** Configure MockLLMClient to produce < 85% accuracy.

**Assert:** Pipeline exits with non-zero status code; failing incident IDs listed in output.

---

### TC-172: CI Gate — Root Cause Diagnosis Accuracy ≥ 70%

**Type:** Evaluation
**Traces To:** FR-051, NFR-004, FS-014 → AC-017
**Priority:** CRITICAL
**Module:** `eval/run_eval.py`

**Arrange:** Ground truth `expected_root_cause` per incident. Configure MockLLMClient for ≥ 70% correctness.

**Act:** Run evaluation pipeline. Read diagnosis accuracy.

**Assert:**
- Diagnosis accuracy >= 0.70
- Pipeline exits with code 0

**Negative case:** Arrange < 70% accuracy.

**Assert:** Pipeline exits non-zero; failing incidents listed.

---

### TC-173: CI Gate — Zero Schema Validation Failures

**Type:** Evaluation
**Traces To:** FR-052, NFR-005, FS-014 → AC-018 → BR-021
**Priority:** CRITICAL
**Module:** `eval/run_eval.py`

**Arrange:** MockLLMClient configured to return schema-valid outputs for all 100+ incidents.

**Act:** Run evaluation pipeline.

**Assert:**
- Schema compliance counter = 0 failures
- Pipeline exits with code 0

**Negative case:** Configure one agent to return an invalid output for one incident.

**Assert:** Pipeline exits non-zero; failing incident ID and validation errors listed.

---

### TC-174: Regression Detection — Score Drop > 5% Blocks Deployment

**Type:** Evaluation
**Traces To:** FR-053, FS-014 → AC-019
**Priority:** HIGH
**Module:** `eval/run_eval.py`

**Arrange:** Create `eval/reports/baseline.json` with classification accuracy = 0.90. Configure current run to produce 0.83 (7% drop, exceeds 5% threshold).

**Act:** Run with `--baseline eval/reports/baseline.json`.

**Assert:**
- Pipeline reports regression on classification accuracy
- Pipeline exits non-zero
- Delta output shows -0.07 for classification

---

### TC-175: Regression Threshold Configurable via EVAL_REGRESSION_THRESHOLD

**Type:** Unit
**Traces To:** FR-053, FS-014 → AC-019
**Priority:** MEDIUM
**Module:** `eval/run_eval.py`

**Arrange:** Baseline accuracy = 0.90. Current = 0.87 (3% drop). Set `EVAL_REGRESSION_THRESHOLD = 0.02`.

**Act:** Run evaluation.

**Assert:**
- 3% drop exceeds 2% threshold → pipeline exits non-zero

**Arrange variant:** Set `EVAL_REGRESSION_THRESHOLD = 0.05` (default).

**Assert:** 3% drop does not exceed 5% → no regression reported.

---

### TC-176: Per-Agent Scoring Rules Applied Correctly

**Type:** Unit
**Traces To:** FR-049, FS-014
**Priority:** MEDIUM
**Module:** `eval/run_eval.py` (scoring logic)

**Arrange:** Ground truth `expected_severity = "Sev1"`. Configure four test cases: exact match (Sev1), partial (Sev0 or Sev2), incorrect (Sev3).

**Act:** Compute classification score for each.

**Assert:**
- Exact match = 1.0
- Adjacent severity = 0.5
- Incorrect = 0.0

---

### TC-177: Evaluation Dataset Covers All Severity Levels and Edge Cases

**Type:** Data Validation
**Traces To:** FR-047, FS-014
**Priority:** HIGH
**Module:** `synthetic_data/` (dataset validation)

**Arrange:** Load synthetic dataset.

**Act:** Count incidents per severity level and category.

**Assert:**
- Dataset contains ≥ 100 incidents
- At least one incident per severity level: Sev0, Sev1, Sev2, Sev3
- At least one incident per category: infra, app, network, security, data, unknown
- At least one incident with empty signals (Q-002 edge case)
- At least one cascading failure incident (Q-004 edge case)
- Each incident has `ground_truth.schema.json` record

---

### TC-178: Evaluation Pipeline Runs Locally Without Azure Services

**Type:** Integration
**Traces To:** NFR-014, FS-014
**Priority:** HIGH
**Module:** `eval/run_eval.py`

**Arrange:** Ensure no Azure environment variables set. Run with `--mock` flag.

**Act:** Execute evaluation pipeline.

**Assert:**
- Pipeline completes without attempting any Azure SDK call
- All agents execute with MockLLMClient
- No `azure.data.tables`, `azure.eventhub`, `azure.ai.openai` imports are triggered

---

### TC-179: Semantic Equivalence Scoring for Diagnosis

**Type:** Unit
**Traces To:** FR-049, NFR-004, FS-014
**Priority:** MEDIUM
**Module:** `eval/run_eval.py` (diagnosis scoring)

**Arrange:** Ground truth root cause: "database connection pool exhaustion". Agent output: "connection pool depletion causing DB unavailability" (semantically equivalent).

**Act:** Compute diagnosis score.

**Assert:**
- Score = 0.7 (semantically equivalent, not exact match)
- Not scored as 0.0 (incorrect)

---

### TC-180: Evaluation Report Written to eval/reports/

**Type:** Integration
**Traces To:** FR-048, FS-014
**Priority:** MEDIUM
**Module:** `eval/run_eval.py`

**Arrange:** Clean `eval/reports/` directory.

**Act:** Run evaluation pipeline.

**Assert:**
- At least one report JSON file created in `eval/reports/`
- File contains per-agent accuracy scores and per-incident results

---

## Section 17: Observability and Logging Tests

### TC-182: Per-Agent Log Entry — All Five Required Fields

**Type:** Integration
**Traces To:** FR-055, FS-015 → AC-015
**Priority:** HIGH
**Module:** `src/observability/logger.py`

**Arrange:** Run full pipeline. Intercept `ObservabilityLogger` calls.

**Act:** Capture log entries for each agent.

**Assert:**
- For each of the four agents: `ClassificationAgent`, `DiagnosisAgent`, `RecommendationAgent`, `RoutingAgent`
- Each log entry contains: `incident_id`, `agent_name`, `confidence`, `latency_ms`, `token_usage`
- No field is null or missing

---

### TC-183: Schema Validation Failure Logged Before Retry

**Type:** Unit
**Traces To:** FR-056, FS-015
**Priority:** HIGH
**Module:** `src/agents/classification.py` + `src/observability/logger.py`

**Arrange:** Configure `MockLLMClient` first call to return schema-invalid response.

**Act:** Call agent `run()`. Capture log calls.

**Assert:**
- Log entry emitted before retry containing: `incident_id`, `agent_name`, `validation_errors`, raw LLM output
- Log entry created before second LLM call
- Raw LLM output truncated if > 10KB

---

### TC-184: Full Decision Trace — All Seven States Captured

**Type:** Integration
**Traces To:** FR-054, FS-015
**Priority:** HIGH
**Module:** `src/repository/` + `src/orchestrator/runtime.py`

**Arrange:** Run full P3 autonomous pipeline.

**Act:** Query `decision_traces` in `InMemoryRepository` by `incident_id`.

**Assert:**
- Entries present for: INGEST, CLASSIFY, DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE, COMPLETE
- Each entry contains full agent input and output JSON
- All entries linked by same `incident_id`

---

### TC-185: Confidence Evolution Tracked Across All Four Agents

**Type:** Integration
**Traces To:** FR-058, FS-015
**Priority:** MEDIUM
**Module:** `src/orchestrator/runtime.py` + `InMemoryRepository`

**Arrange:** Configure `MockLLMClient` to return different confidence values per agent: classification=0.85, diagnosis=0.72, recommendation=0.68, routing=0.90.

**Act:** Run pipeline to COMPLETE. Query decision trace.

**Assert:**
- Decision record contains all four confidence values in pipeline order
- Values are accessible as: `classification_confidence`, `diagnosis_confidence`, `recommendation_confidence`, `routing_confidence`

---

### TC-186: State Transition Log — Every Transition Including Fallbacks

**Type:** Integration
**Traces To:** FR-037, FR-057, FS-015
**Priority:** HIGH
**Module:** `src/orchestrator/runtime.py`

**Arrange:** Run a pipeline where Classification Agent fails once (retry succeeds). Capture all log entries.

**Act:** Query transition logs.

**Assert:**
- Log entry for retry attempt contains: retry context, `validation_errors`
- Even fallback transitions are logged
- All timestamps are UTC

---

### TC-187: HITL Decision Trace — Approval and Override Captured

**Type:** Integration
**Traces To:** FR-054, FS-015
**Priority:** HIGH
**Module:** `src/repository/` + `src/orchestrator/runtime.py`

**Arrange:** P1 blocking incident. Submit approval with override.

**Act:** Query `decision_traces` after COMPLETE.

**Assert:**
- HITL_GATE entry present in trace
- Override details present in trace: field changed, original value, new value, approver identity
- `override_applied = true` in decision record

---

## Section 18: Routing Agent Tests

### TC-190: Escalation Level Mapping — All Priority Values

**Type:** Unit
**Traces To:** FR-025, FS-009 → BR-020, AC-028
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Four test cases: priority P1, P2, P3, P4.

**Act:** Determine escalation level for each.

**Assert:**
- P1 → `SEV_ESCALATION`
- P2 → `L2`
- P3 → `L1`
- P4 → `L1`
- No range expressions in output

---

### TC-191: Fallback Routing — Unknown Service Maps to Default On-Call Team

**Type:** Unit
**Traces To:** FR-027, FS-009 → BR-009, AC-028
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** Incident with `service = "unknown-service-xyz"` not present in `routing-config.yaml`.

**Act:** Call `RoutingAgent.run()`.

**Assert:**
- `target_team` = default on-call team (non-null, non-empty)
- `routing_fallback = true`
- `routing_confidence = "low"`

---

### TC-192: Routing Confidence — Low When Fallback Applied

**Type:** Unit
**Traces To:** FR-029, FR-027, FS-009
**Priority:** MEDIUM
**Module:** `src/agents/routing.py`

**Arrange:** Unknown service → fallback routing triggered.

**Act:** Call `RoutingAgent.run()`.

**Assert:**
- `routing_confidence = "low"`

---

## Section 19: CDR Enforcement Tests

### TC-200: CDR-001 — No Azure SDK Imports Outside src/repository/

**Type:** Static Analysis
**Traces To:** CDR-001 (strict decision record)
**Priority:** CRITICAL
**Module:** All `src/` files except `src/repository/table_storage.py`

**Act:**
```
grep -r "from azure.data.tables" src/ --include="*.py" | grep -v "src/repository/"
grep -r "import azure.data.tables" src/ --include="*.py" | grep -v "src/repository/"
```

**Assert:**
- Zero matches found outside `src/repository/`
- All Azure Table Storage SDK usage is contained to `src/repository/table_storage.py`

---

### TC-201: CDR-001 — IncidentRepository Protocol Used for All Persistence Calls

**Type:** Unit + Static Analysis
**Traces To:** CDR-001
**Priority:** CRITICAL
**Module:** `src/repository/protocol.py` + all orchestrator/agent modules

**Act (static):** Scan `src/orchestrator/` and `src/agents/` for direct Azure SDK calls.

**Assert (static):** No Azure SDK calls found; all persistence goes through `IncidentRepository` method calls.

**Act (unit):** Inject `InMemoryRepository` as the `IncidentRepository` implementation. Run full pipeline.

**Assert (unit):** Pipeline completes successfully using only `InMemoryRepository` — proving no Azure SDK is called directly.

---

### TC-202: CDR-001 — eval/run_eval.py Accesses evaluation_results via IncidentRepository

**Type:** Integration
**Traces To:** CDR-001, design.md §3.1 (IncidentRepository eval extension)
**Priority:** HIGH
**Module:** `eval/run_eval.py` + `src/repository/protocol.py`

**Arrange:** Run evaluation pipeline with `InMemoryRepository` injection.

**Act:** Capture all repository calls during eval run.

**Assert:**
- Evaluation results written via `IncidentRepository.write_evaluation_result(run_id, result)`
- Results read via `IncidentRepository.get_evaluation_results_by_run(run_id)`
- No direct Azure SDK calls in `eval/run_eval.py`

---

### TC-203: CDR-002 Item 1 — Typed run() Signature on All Agents

**Type:** Static Analysis + Unit
**Traces To:** CDR-002 item (1)
**Priority:** CRITICAL
**Module:** `src/agents/classification.py`, `diagnosis.py`, `recommendation.py`, `routing.py`

**Act (static):** Inspect function signatures.

**Assert:**
- `ClassificationAgent.run(input: IncidentRecord, llm_client: LLMClientProtocol) -> ClassificationResult`
- `DiagnosisAgent.run(input: IncidentRecord, classification: ClassificationResult, llm_client: LLMClientProtocol) -> DiagnosisResult`
- `RecommendationAgent.run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult | None, runbook_registry: RunbookRegistry, llm_client: LLMClientProtocol) -> RecommendationResult`
- `RoutingAgent.run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult | None, priority: Priority, routing_config: RoutingConfig, llm_client: LLMClientProtocol) -> RoutingResult`
- All parameters are type-annotated; return types match expected schemas

---

### TC-204: CDR-002 Item 2 — LLM Client Injected, Never Instantiated Inside Agent

**Type:** Static Analysis
**Traces To:** CDR-002 item (2)
**Priority:** CRITICAL
**Module:** `src/agents/`

**Act:** Search for `AzureOpenAIClient()` or `OpenAI()` constructor calls inside agent files.

```
grep -r "AzureOpenAIClient()" src/agents/ 
grep -r "openai.AzureOpenAI(" src/agents/
```

**Assert:**
- Zero matches found in `src/agents/`
- LLM client is only instantiated in `src/llm/client.py`

---

### TC-205: CDR-002 Item 3 — No Azure Storage SDK Imports in Agent Files

**Type:** Static Analysis
**Traces To:** CDR-002 item (3)
**Priority:** CRITICAL
**Module:** `src/agents/`

**Act:**
```
grep -r "azure" src/agents/ --include="*.py"
```

**Assert:**
- Zero Azure SDK imports in any file under `src/agents/`

---

### TC-206: CDR-002 Item 4 — Pydantic Output Validation Before Return in All Agents

**Type:** Unit
**Traces To:** CDR-002 item (4), FR-035
**Priority:** CRITICAL
**Module:** `src/agents/` (all four agents)

**Arrange:** Configure `MockLLMClient` to return a response missing a required field.

**Act:** Call each agent's `run()` function.

**Assert:**
- Pydantic `ValidationError` is caught before the invalid output reaches the return statement
- Either retry fires or fallback result is returned
- No raw unvalidated output is returned to caller

---

### TC-207: CDR-002 Item 5 — TRACE Comments on Every File and Public Function

**Type:** Static Analysis
**Traces To:** CDR-002 item (5), design.md §7 (Gate 3 TRACE)
**Priority:** HIGH
**Module:** All `src/` files

**Act:** Verify presence of `# TRACE:` comment in each file and above each public function (`def run(`, `def compute_priority(`, etc.) in `src/`.

**Assert:**
- Every `.py` file in `src/` contains at least one `# TRACE: FR-XXX` comment
- Every public function has a `# TRACE:` comment
- TRACE references at minimum one FR-XXX identifier

---

### TC-208: CDR-002 Item 6 — Functions ≤ 50 Lines, Cyclomatic Complexity ≤ 10

**Type:** Static Analysis
**Traces To:** CDR-002 item (6)
**Priority:** HIGH
**Module:** All `src/` files

**Act:** Run `radon cc src/ -n B --average` (radon cyclomatic complexity). Run `wc -l` or code inspection on each function.

**Assert:**
- No function exceeds 50 lines
- Cyclomatic complexity grade is B or better for all functions (complexity ≤ 10)
- CI pylint configuration enforces maximum function length

---

### TC-209: No Hardcoded Credentials or API Keys in Source Code

**Type:** Static Analysis
**Traces To:** NFR-007
**Priority:** CRITICAL
**Module:** All `src/`, `eval/`, `tests/` files

**Act:**
```
grep -rE "(api_key|connection_string|account_key|client_secret|password)\s*=\s*['\"][^$]" src/ eval/ tests/
grep -rE "https://[a-z0-9]+\.openai\.azure\.com" src/ eval/ tests/
```

**Assert:**
- Zero matches found (no hardcoded credentials or endpoint URLs)

---

### TC-210: No Agent-to-Agent Direct Invocations (Duplicate Static Check)

**Type:** Static Analysis
**Traces To:** FR-034, CDR-002, AC-029
**Priority:** CRITICAL
**Module:** `src/agents/`

**Act:**
```
grep -r "ClassificationAgent" src/agents/diagnosis.py src/agents/recommendation.py src/agents/routing.py
grep -r "DiagnosisAgent" src/agents/classification.py src/agents/recommendation.py src/agents/routing.py
grep -r "RecommendationAgent" src/agents/classification.py src/agents/diagnosis.py src/agents/routing.py
grep -r "RoutingAgent" src/agents/classification.py src/agents/diagnosis.py src/agents/recommendation.py
```

**Assert:**
- Zero matches in any file (no cross-agent imports or calls)

---

## Section 20: HITL Dashboard Tests

### TC-190-D: Dashboard Load — All Mandatory Fields Within 3 Seconds

**Type:** Performance (E2E, staging)
**Traces To:** FR-065, FS-017 → BR-027, AC-020
**Priority:** HIGH
**Module:** `frontend/` + `src/api/hitl.py`

**Arrange:** P1 incident in PENDING_APPROVAL state in staging environment.

**Act:** Load HITL dashboard for the incident. Measure time from HITL_GATE entry to all mandatory fields rendered and interactive.

**Assert:**
- All mandatory fields rendered within 3 seconds
- Action buttons (approve/override/escalate) are interactive within 3 seconds
- Applies to both blocking (Sev0) and non-blocking (Sev1) modes

---

### TC-191-D: Dashboard — Unavailable Fields Shown With "Unavailable" Indicator

**Type:** E2E (staging)
**Traces To:** FR-065, FS-017
**Priority:** MEDIUM
**Module:** `frontend/`

**Arrange:** P1 incident where Diagnosis Agent failed (diagnosis_unavailable = true).

**Act:** Load dashboard.

**Assert:**
- Diagnosis section shows "Unavailable" indicator (not hidden, not blank)
- Other sections (classification, recommendation, routing) still render
- Action buttons still render once all sections (available or unavailable) are present

---

### TC-192-D: Dashboard — Confidence Score Display with Category Labels

**Type:** E2E (UI)
**Traces To:** FR-065, FS-017 → AC-021
**Priority:** MEDIUM
**Module:** `frontend/`

**Arrange:** Render dashboard with three confidence values: 0.42 (Low), 0.62 (Medium + amber), 0.85 (High).

**Act:** Inspect rendered confidence score elements.

**Assert:**
- 0.42 displays "0.42 — Low"
- 0.62 displays "0.62 — Medium" with amber warning icon (⚠)
- 0.85 displays "0.85 — High"
- Amber indicator present for scores in [0.5, 0.7)

---

### TC-193-D: P1 Confirmation Dialog Accessibility

**Type:** Accessibility (E2E)
**Traces To:** FR-043, NFR-015, FS-017 → AC-023
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** P1 incident on HITL dashboard. Click "Approve" button.

**Act:** Verify confirmation dialog renders.

**Assert:**
- Dialog element has `role="dialog"`
- Dialog element has `aria-modal="true"`
- Focus is trapped within dialog (Tab and Shift+Tab do not leave dialog)
- On confirm or cancel: focus returns to the triggering "Approve" button

---

### TC-194-D: axe-core Accessibility Scan — Zero Critical or Serious Violations

**Type:** Accessibility (CI per PR)
**Traces To:** NFR-015, FS-017 → AC-022
**Priority:** HIGH
**Module:** `frontend/` (automated CI step)

**Arrange:** Run axe-core against HITL dashboard HTML output (rendered with test data) on every PR modifying `frontend/`.

**Act:** `axe-core` scan with full rules set.

**Assert:**
- Zero critical violations
- Zero serious violations
- Any violation blocks PR merge

---

### TC-195-D: Collapsible Reasoning Trace — aria-expanded and aria-controls

**Type:** Accessibility (E2E)
**Traces To:** FR-065, NFR-015, FS-017
**Priority:** MEDIUM
**Module:** `frontend/`

**Arrange:** Load HITL dashboard with classification, diagnosis, and recommendation reasoning traces.

**Act:** Inspect collapsible section elements.

**Assert:**
- Each collapsible reasoning section has `aria-expanded` attribute (true/false)
- Each collapsible section has `aria-controls` pointing to the expanded content element
- Screen reader announces expanded/collapsed state change when toggled

---

### TC-196-D: Keyboard Navigation — All Actions Operable Without Mouse

**Type:** Accessibility (E2E)
**Traces To:** NFR-015, FS-017
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** Load HITL dashboard. Do not use mouse.

**Act:** Navigate to "Approve", "Override", and "Escalate" buttons using Tab key only. Activate each using Enter/Space.

**Assert:**
- All three action buttons reachable via keyboard
- Each button activatable via keyboard
- Focus order follows logical incident review flow (metadata → classification → diagnosis → recommendation → routing → actions)

---

### TC-197-D: WCAG 1.1.1 — Text Alternatives for Severity and Status Icons

**Type:** Accessibility (Component)
**Traces To:** NFR-015, WCAG 2.1 SC 1.1.1
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** Render HITL dashboard with a Sev0/P1 incident in PENDING_APPROVAL state. Dashboard displays severity icons, status badges, and confidence gauge visualisations.

**Act:** Inspect all non-text visual elements (icons, colour-coded badges, progress bars) using axe-core and screen reader assertion.

**Assert:**
- All severity icons have a non-empty `alt` attribute or `aria-label` (e.g. `aria-label="Severity: Sev0 — Critical"`)
- Status badges (e.g. `PENDING_APPROVAL`) have programmatic text, not icon-only
- Confidence gauge has a `role="meter"` with `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, and `aria-label`
- No decorative-only images lack `alt=""`

---

### TC-198-D: WCAG 1.3.1 — Info and Relationships Conveyed Programmatically

**Type:** Accessibility (Component)
**Traces To:** NFR-015, WCAG 2.1 SC 1.3.1
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** Render HITL dashboard with classification, diagnosis, recommendation, and routing sections populated.

**Act:** Inspect DOM structure using axe-core and accessibility tree assertions (Playwright `getByRole`).

**Assert:**
- Each section (Classification, Diagnosis, Recommendation, Routing) uses `<section>` or `role="region"` with an `aria-labelledby` pointing to its heading
- Data tables (routing config, agent outputs) use `<table>` with `<th scope="col">` headers
- Error/warning messages have `role="alert"` or are associated with their fields via `aria-describedby`
- Visual indentation/grouping is mirrored in ARIA landmark or group structure

---

### TC-199-D: WCAG 4.1.2 — Name, Role, Value for Interactive Controls

**Type:** Accessibility (Component)
**Traces To:** NFR-015, WCAG 2.1 SC 4.1.2
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** Render the HITL approval dialog with Approve, Override, and Escalate controls. Override form includes severity, urgency, category, target_team dropdowns.

**Act:** Inspect all interactive controls (buttons, dropdowns, checkboxes, text inputs) using axe-core and Playwright `getByRole` assertions.

**Assert:**
- All buttons have an accessible name via visible label or `aria-label` (e.g. `Approve`, `Override — severity`)
- All `<select>` dropdowns have an associated `<label>` via `for`/`id` pairing or `aria-labelledby`
- Disabled state conveyed via `aria-disabled="true"` or native `disabled` attribute (not CSS alone)
- When override dropdown value changes, the updated selection is announced to screen readers (via `aria-live` or focus management)

---

## Section 21: Performance Tests

### TC-220: End-to-End Latency — p95 < 2000ms Over 100+ Incidents

**Type:** Performance (staging, live LLM)
**Traces To:** NFR-001, FS-013
**Priority:** HIGH
**Module:** Full pipeline

**Arrange:** 100+ synthetic incidents submitted to staging. Latency measured from Event Hub message receipt to HTTP response dispatch.

**Act:** Run load test.

**Assert:**
- p95 latency < 2000ms across all incidents
- Latency measured excluding HITL wait time
- Metrics tracked in Azure Application Insights

---

### TC-221: Per-Agent Latency — Classification/Diagnosis/Recommendation < 500ms p95

**Type:** Performance (staging)
**Traces To:** NFR-002
**Priority:** HIGH
**Module:** `src/agents/` (each agent)

**Arrange:** Run 100+ incidents through each agent individually using live LLM.

**Act:** Measure `latency_ms` per agent from Application Insights logs.

**Assert:**
- `ClassificationAgent` p95 latency < 500ms
- `DiagnosisAgent` p95 latency < 500ms
- `RecommendationAgent` p95 latency < 500ms
- `RoutingAgent` p95 latency < 200ms

---

### TC-222: Routing Agent Latency < 200ms

**Type:** Performance (staging)
**Traces To:** NFR-002
**Priority:** HIGH
**Module:** `src/agents/routing.py`

**Arrange:** RoutingAgent is primarily rule-based (config lookup + LLM for reasoning trace). Run 100+ routing calls.

**Act:** Measure `latency_ms` from Application Insights.

**Assert:**
- p95 latency < 200ms
- 99th percentile < 300ms

---

### TC-223: Fallback Path E2E Latency — p95 < 2000ms When Classification Retry Fires

**Type:** Performance (staging, live LLM)
**Traces To:** NFR-001, FR-036, FR-038
**Priority:** HIGH
**Module:** Full pipeline (`src/orchestrator/runtime.py`)

**Arrange:** 50+ synthetic incidents submitted to staging. Azure OpenAI configured to return a schema-invalid response on the first classification attempt for each incident (forcing one retry per incident). Latency measured from Event Hub receipt to HTTP response.

**Act:** Run load test with retry-triggering configuration.

**Assert:**
- p95 E2E latency < 2000ms despite retry overhead on every incident
- Retry latency overhead is accounted for within the NFR-001 SLA budget
- Metrics captured in Azure Application Insights alongside TC-220 baseline

---

### TC-224: Concurrent HITL Review Load — Status Endpoint p95 < 1000ms Under 10 Sessions

**Type:** Performance (staging)
**Traces To:** NFR-001, ADR-003 (SignalR upgrade threshold)
**Priority:** MEDIUM
**Module:** `src/api/hitl.py` (GET `/incidents/{id}/status`)

**Arrange:** 10 P1 incidents in PENDING_APPROVAL state in staging. 10 concurrent polling clients each calling `GET /incidents/{id}/status` every 3 seconds (ADR-003 polling interval), simulating 10 simultaneous HITL reviewers.

**Act:** Run concurrent polling for 60 seconds. Measure status endpoint latency.

**Assert:**
- Status endpoint p95 latency < 1000ms under 10 concurrent polling sessions (allows 3-second dashboard render to complete within budget)
- If this assertion fails: ADR-003 SignalR upgrade is mandatory, not elective

---

## Section 22: Security and Access Control Tests

### TC-230: Audit Log Immutability — Override Records Cannot Be Deleted Via Application Code

**Type:** Integration (staging)
**Traces To:** NFR-008, FS-011 → BR-025
**Priority:** HIGH
**Module:** `src/repository/table_storage.py` + Azure Blob Storage

**Arrange:** Run an incident with human override. Audit record written to immutable Blob Storage.

**Act:** Attempt to delete or modify the audit blob via application code paths.

**Assert:**
- Delete operation returns error (Azure immutability policy blocks it)
- Overwrite/PUT operation also returns error (Azure WORM policy blocks modification, not only deletion)
- Audit record is readable but neither deletable nor modifiable

---

### TC-231: Role-Based HITL Access — Unauthenticated Request Rejected

**Type:** Security (staging)
**Traces To:** NFR-009, FS-017 → TC-139
**Priority:** CRITICAL
**Module:** `src/api/hitl.py`

**Arrange:** Submit HITL action without Azure AD token.

**Act:** `POST /incidents/{id}/actions` without Authorization header.

**Assert:**
- HTTP 401 returned
- No HITL action processed

---

### TC-232: No Credentials in Source Code or Configuration

**Type:** Static Analysis
**Traces To:** NFR-007 → TC-209 (duplicate reference for completeness)
**Priority:** CRITICAL
**Module:** Entire codebase

**Act:** Run `bandit -r src/ eval/ tests/` (Python security linter).

**Assert:**
- No high or medium severity bandit findings related to hardcoded credentials
- No `bandit` finding B105, B106, B107 (hardcoded password/credentials)

---

### TC-232-S: Authenticated-But-Insufficient-Privilege HITL Action — HTTP 403 Returned

**Type:** Security (staging)
**Traces To:** NFR-009, FS-017
**Priority:** CRITICAL
**Module:** `src/api/hitl.py`

**Arrange:** Obtain a valid Azure AD token for a user who is authenticated in the tenant but has NOT been assigned the `IncidentResponder` application role on the Function App's App Registration. P1 incident in PENDING_APPROVAL state.

**Act:** Call `POST /incidents/{id}/actions` with the token in the `Authorization: Bearer <token>` header.

**Assert:**
- HTTP 403 returned (not 401 — token is valid, but role is absent)
- No HITL action is processed
- No audit trail entry created for the unauthorised attempt
- Response body includes a structured error indicating insufficient role

---

### TC-232-XSS: HITL Dashboard Renders HTML-Escaped Incident Description — No Script Execution

**Type:** Security (E2E, staging)
**Traces To:** NFR-009, FS-017
**Priority:** HIGH
**Module:** `frontend/`

**Arrange:** Ingest an incident with `description = "<script>alert('xss')</script> Service unavailable"` and `service = "<img src=x onerror=alert(1)>"`. Place the incident in PENDING_APPROVAL state so it appears on the HITL dashboard.

**Act:** Load the HITL dashboard for the incident using Playwright. Listen for any JavaScript `dialog` events (alert, confirm, prompt).

**Assert:**
- No `dialog` event fires during page load or interaction
- Incident description is rendered as escaped text (`&lt;script&gt;...&lt;/script&gt;`) in the DOM, not as executable HTML
- `service` field is rendered as escaped text, not as a live `<img>` element
- Verified via Playwright `page.locator` that no `<script>` or `<img>` tags with event handlers exist inside the incident content section

---

## Section 23: Repository Integration Tests

### TC-240: IncidentRepository Protocol — InMemoryRepository Implements All Methods

**Type:** Unit
**Traces To:** CDR-001, NFR-014
**Module:** `src/repository/protocol.py` + `InMemoryRepository` (test implementation)

**Arrange:** Instantiate `InMemoryRepository`.

**Act:** Call each method defined on `IncidentRepository` protocol.

**Assert:**
- `write_incident()`, `get_incident()`, `write_agent_output()`, `get_agent_output()`, `write_decision_trace()`, `write_evaluation_result()`, `get_evaluation_results_by_run()` all execute without error
- Return types match protocol definition

---

### TC-241: Idempotent Writes — Duplicate (incident_id, agent_name) Does Not Corrupt Data

**Type:** Unit
**Traces To:** design.md §2.1 COMPLETE (write strategy), ADR-002
**Module:** `src/repository/`

**Arrange:** Write an agent output for `(incident_id = "INC-001", agent_name = "classification")`. Write the same `(incident_id, agent_name)` again with updated values.

**Act:** Read back the record.

**Assert:**
- Read returns the most recent write (no duplication)
- No exception on duplicate write
- Safe to retry failed writes without data corruption

---

## Test Coverage Summary

| Test Type | Test Cases | Coverage Target | Phase |
|---|---|---|---|
| Unit (agents, schemas, priority, hitl_gate) | TC-001–TC-009, TC-010–TC-075, TC-080–TC-084, TC-110–TC-119, TC-140–TC-148, TC-190–TC-192, TC-200–TC-210 | ≥ 80% line (Gate 4) | Gate 3/4 |
| Integration (orchestrator, full pipeline, notifications) | TC-006, TC-009, TC-082–TC-099, TC-120–TC-139, TC-150–TC-168, TC-180, TC-182–TC-187, TC-240–TC-241 | All state paths | Gate 4 |
| Evaluation Pipeline (CI gates) | TC-170–TC-180 | ≥ 85% severity, ≥ 70% root cause, 100% schema | CI gate |
| E2E (staging, live Azure) | TC-111, TC-112, TC-130, TC-131, TC-190-D–TC-192-D, TC-193-D–TC-196-D, TC-220–TC-224, TC-232-XSS | Major journeys | Deployment gate |
| Static Analysis (CDR enforcement) | TC-081, TC-094, TC-200–TC-210, TC-232 | Zero violations | Gate 3/4 |
| Performance | TC-220–TC-224 | NFR-001, NFR-002 | NFR sprint |
| Accessibility | TC-193-D–TC-196-D | Zero axe-core critical/serious | HITL dashboard PRs |
| Security | TC-230–TC-232, TC-232-S, TC-232-XSS | NFR-007, NFR-008, NFR-009 | Gate 4 + staging |

---

## Traceability Matrix

| Requirement | Test Cases |
|---|---|
| FR-001 | TC-001, TC-002, TC-006, TC-009 |
| FR-002 | TC-003, TC-007 |
| FR-003 | TC-004, TC-008, TC-040 |
| FR-004 | TC-005 |
| FR-005 | TC-006, TC-009 |
| FR-006 | TC-010, TC-017 |
| FR-007 | TC-011 |
| FR-008 | TC-012 |
| FR-009 | TC-013, TC-015 |
| FR-010 | TC-014 |
| FR-011 | TC-116, TC-117, TC-118, TC-119 |
| FR-012 | TC-040, TC-041, TC-042, TC-083 |
| FR-013 | TC-060 |
| FR-014 | TC-061 |
| FR-015 | TC-062 |
| FR-016 | TC-063 |
| FR-017 | TC-064 |
| FR-018 | TC-065 |
| FR-019 | TC-070 |
| FR-020 | TC-070 |
| FR-021 | TC-071, TC-072 |
| FR-022 | TC-073 |
| FR-023 | TC-074 |
| FR-024 | TC-120 |
| FR-025 | TC-190, TC-191-D |
| FR-026 | TC-122, TC-143, TC-145, TC-146, TC-147, TC-148 |
| FR-027 | TC-098, TC-191-D |
| FR-028 | TC-120, TC-121, TC-122, TC-123, TC-124, TC-125 |
| FR-029 | TC-192 |
| FR-030 | TC-080, TC-081, TC-082, TC-083, TC-084, TC-114 |
| FR-031 | TC-115 |
| FR-032 | TC-110, TC-111 |
| FR-033 | TC-090, TC-082 |
| FR-034 | TC-094, TC-210 |
| FR-035 | TC-091, TC-092, TC-206 |
| FR-036 | TC-020, TC-021, TC-093 |
| FR-037 | TC-095 |
| FR-038 | TC-020, TC-084, TC-096 |
| FR-039 | TC-066, TC-075, TC-097, TC-098, TC-099 |
| FR-040 | TC-042, TC-110, TC-113, TC-114, TC-115, TC-116, TC-117, TC-118, TC-121, TC-124 |
| FR-041 | TC-111, TC-146 |
| FR-042 | TC-112, TC-136, TC-153, TC-165 |
| FR-043 | TC-133, TC-134, TC-135, TC-137, TC-193-D |
| FR-044 | TC-138, TC-135, TC-151, TC-152 |
| FR-045 | TC-133 |
| FR-046 | TC-130, TC-131, TC-132, TC-164 |
| FR-047 | TC-177 |
| FR-048 | TC-170, TC-180 |
| FR-049 | TC-176, TC-179 |
| FR-050 | TC-171 |
| FR-051 | TC-172 |
| FR-052 | TC-173 |
| FR-053 | TC-174, TC-175 |
| FR-054 | TC-184, TC-187 |
| FR-055 | TC-182 |
| FR-056 | TC-021, TC-183 |
| FR-057 | TC-095, TC-186 |
| FR-058 | TC-185 |
| FR-059 | TC-016 |
| FR-060 | TC-015, TC-063 |
| FR-061 | TC-065 |
| FR-062 | TC-120, TC-121, TC-123, TC-124, TC-125 |
| FR-063 | TC-022 |
| FR-064 | TC-050, TC-051, TC-052, TC-053 |
| FR-065 | TC-190-D, TC-191-D, TC-192-D, TC-195-D |
| FR-066 | TC-160, TC-161, TC-162, TC-163, TC-164, TC-165, TC-166, TC-168 |
| FR-067 | TC-140, TC-141, TC-142, TC-143, TC-144, TC-167 |
| NFR-001 | TC-220, TC-223, TC-224 |
| NFR-002 | TC-221, TC-222 |
| NFR-003 | TC-171 |
| NFR-004 | TC-172, TC-179 |
| NFR-005 | TC-022, TC-173 |
| NFR-006 | TC-020, TC-066, TC-096, TC-097, TC-098, TC-099 |
| NFR-007 | TC-209, TC-232 |
| NFR-008 | TC-230 |
| NFR-009 | TC-139, TC-231, TC-232-S, TC-232-XSS |
| NFR-011 | TC-094, TC-201 |
| NFR-014 | TC-178, TC-240 |
| NFR-015 | TC-193-D, TC-194-D, TC-195-D, TC-196-D |
| CDR-001 | TC-200, TC-201, TC-202 |
| CDR-002 | TC-203, TC-204, TC-205, TC-206, TC-207, TC-208, TC-210 |

### Acceptance Criteria Coverage

| AC-ID | Test Cases |
|---|---|
| AC-001 | TC-002 |
| AC-002 | TC-006 |
| AC-003 | TC-040, TC-016 |
| AC-004 | TC-013, TC-014 |
| AC-005 | TC-015, TC-063 |
| AC-006 | TC-080 |
| AC-007 | TC-110, TC-113 |
| AC-008 | TC-120, TC-121, TC-122, TC-123, TC-124 |
| AC-009 | TC-116, TC-117, TC-119 |
| AC-010 | TC-135, TC-138, TC-150, TC-151 |
| AC-011 | TC-111, TC-130 |
| AC-012 | TC-136, TC-153, TC-165 |
| AC-013 | TC-140, TC-143 |
| AC-014 | TC-140, TC-145, TC-146, TC-148 |
| AC-015 | TC-182 |
| AC-016 | TC-171 |
| AC-017 | TC-172 |
| AC-018 | TC-173 |
| AC-019 | TC-174, TC-175 |
| AC-020 | TC-190-D |
| AC-021 | TC-192-D |
| AC-022 | TC-194-D |
| AC-023 | TC-193-D |
| AC-024 | TC-061, TC-065 |
| AC-025 | TC-050, TC-052, TC-053 |
| AC-026 | TC-162, TC-163 |
| AC-027 | TC-160, TC-162, TC-164, TC-165, TC-166, TC-168 |
| AC-028 | TC-190, TC-191-D |
| AC-029 | TC-094, TC-210 |
| AC-030 | TC-132 |

---

## Test Execution Schedule

| Phase | Tests | Timing | Owner |
|---|---|---|---|
| Gate 3 — RED (test stubs) | All TC-XXX stubs created with failing assertions | Before implementation code | Maia |
| Gate 4 — GREEN (after implementation) | All unit + integration + static analysis + evaluation pipeline | After Axel completes each task | Maia |
| Staging E2E | E2E, performance, HITL dashboard, notification events | After Lina deploys infrastructure | Maia + Lina |
| Accessibility (each HITL dashboard PR) | TC-193-D–TC-196-D, TC-194-D (axe-core) | Every PR modifying `frontend/` | CI (automated) |

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Schema validation gaps — raw LLM output propagates | Medium | Critical | TC-022, TC-206; all agent outputs mandatory Pydantic validation; CDR-002 item (4) |
| HITL blocking mode deadlock — P1 incident stuck without timeout | Low | Critical | TC-130; timeout env vars tested; timeout must be configured in all environments |
| Security override bypassed on routing config change | Low | Critical | TC-120–TC-124; security override must be tested after any routing-config.yaml change |
| Non-production cap missing — staging incident escalates to SEV_ESCALATION | Medium | High | TC-040–TC-042; environment tag tested at ingestion and post-CLASSIFY |
| Evaluation dataset bias — insufficient edge case coverage | Medium | High | TC-177; dataset governance (PDR-005) ensures coverage before each eval run |
| Performance regression from LLM latency increase | Medium | High | TC-220–TC-222; p95 measured in staging; NFR-001/002 re-tested after each Azure OpenAI config change |
| Accessibility violations in HITL dashboard under deadline pressure | High | Medium | TC-194-D; axe-core runs on every PR automatically — not deferred to release |
| CDR-001 violation — developer inadvertently imports Azure SDK in agent | Medium | Medium | TC-200; CI static analysis gate blocks merge |
| HITL dashboard not loading within 3 seconds under concurrent load | Medium | Medium | TC-190-D; load tested in staging before deployment |

---

## Notes

- All test files must reside in `tests/` mirroring the `src/` structure: `tests/agents/`, `tests/orchestrator/`, `tests/schemas/`, `tests/repository/`, `tests/evaluation/`
- Every test file carries `# TRACE: TC-XXX, FR-XXX` comments per CDR-002 item (5)
- Static analysis tests (TC-081, TC-094, TC-200–TC-210) run as part of the CI `pytest` session using `subprocess` to execute grep/bandit commands or as dedicated linting steps
- Dashboard tests (TC-190-D–TC-196-D) require a React test environment and Playwright or Cypress; axe-core integration is via `@axe-core/playwright` or `jest-axe`
- Performance tests (TC-220–TC-222) require staging Azure environment with Elastic Premium EP1 Function App (design.md §3.1); they are not run in CI against MockLLMClient
- Evaluation pipeline tests (TC-170–TC-180) run in CI with `--mock` flag; live LLM accuracy validation occurs in staging
- `baseline.json` must be committed to `eval/reports/` after each approved release; CI always compares against the committed baseline (design.md §8)

---

## Critique Log

### 2026-06-24 — test-plan — Party Mode
**Perspectives:** QA Lead, Security Tester, Performance Engineer

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | QA Lead | TC-190 ID collision — Section 18 (Routing Agent Tests, line ~2285) and Section 20 (HITL Dashboard Tests, line ~2540) both define `TC-190`. Section 18 is `TC-190: Escalation Level Mapping` for `src/agents/routing.py`; Section 20 is `TC-190: Dashboard Load` for `frontend/`. Sibling dashboard tests TC-191-D through TC-196-D carry the `-D` suffix correctly but TC-190 in Section 20 does not. This causes traceability ambiguity in FR-025, AC-028, and the Coverage Summary. **Fix:** Rename Section 20's dashboard load test to `TC-190-D`, update traceability matrix row FR-025 → TC-190 (Routing), TC-190-D (Dashboard), update AC-028 similarly, and remove TC-190 from the E2E coverage row (replace with TC-190-D). | high |
| 2 | Security Tester | No test for authenticated-but-insufficient-privilege HITL action — TC-139 and TC-231 both test absence of an Azure AD token (HTTP 401 path). Neither tests the case where a valid token is present but the user lacks the required application role (e.g., `IncidentResponder`). Run 4 design critique flagged this RBAC gap as medium. Without a test that requires role enforcement, Easy Auth token-presence validation could pass Gate 4 while role authorization is never wired. **Fix:** Add `TC-232-S` (Security Section 22): Arrange — authenticated user with valid Azure AD token but no `IncidentResponder` role. Act — POST `/incidents/{id}/actions`. Assert — HTTP 403, no HITL action processed, no audit entry created for unauthorized attempt. | high |
| 3 | QA Lead | TC-007 through TC-009 undefined — Section 1 defines TC-001 to TC-006 then jumps to TC-010 at Section 2. TC-007–TC-009 are absent from the plan, the traceability matrix, and all coverage tables. These missing IDs may be intentional gaps or accidental omissions but will cause confusion during Gate 3 stub creation. FR-002 (source enum validation) has only a negative test (TC-003); positive coverage of all valid source values is missing. **Fix:** Define TC-007 (positive source enum coverage for all 5 valid sources), TC-008 (environment tag case-insensitivity e.g. `STAGING` vs `staging`), TC-009 (full IncidentRecord round-trip through ingestion → repository write), or explicitly mark these IDs as reserved with a comment. | medium |
| 4 | Security Tester | No XSS or injection test for incident description rendering in HITL dashboard — the `description` field is free-form text from external alerting systems. The dashboard accessibility tests (TC-190-D–TC-196-D) cover ARIA and keyboard navigation but none verify HTML escaping of incident content. A malicious alert containing `<script>alert(1)</script>` could execute in the HITL UI if rendered via `dangerouslySetInnerHTML`. **Fix:** Add `TC-232-XSS` (or extend Section 22): Arrange — incident with `description = "<script>alert(1)</script> Service unavailable"`. Act — load HITL dashboard. Assert — description rendered as escaped text, not as executable HTML; verified via Playwright assertion that no alert dialog fires. | medium |
| 5 | Performance Engineer | Retry/fallback latency impact on NFR-001 SLA untested — TC-220 tests E2E p95 < 2000ms on the happy path only. TC-093 validates single retry count but not latency overhead. For P1 incidents where classification fails once before succeeding on retry, the retry adds latency to the SLA-critical path. ADR-001 specifies retry wiring but does not specify retry delay; if a synchronous sleep is introduced, fallback paths could breach NFR-001. **Fix:** Add TC-223: "Fallback path E2E latency — p95 < 2000ms when classification retry fires." Arrange — staging with 50+ incidents configured for one classification failure each. Assert — p95 latency still < 2000ms. | medium |
| 6 | QA Lead | MockLLMClient fixture data management strategy not specified — the plan states MockLLMClient "returns deterministic responses" but defines no fixture directory, conftest.py structure, or schema-coupling protocol. When agent output schemas change, there is no documented process for updating all mock responses. **Fix:** Add a subsection to "LLM Client Strategy": all MockLLMClient responses are defined as typed Pydantic model instances in `tests/fixtures/mock_responses.py`, validated against the current schema at import time, so schema evolution breaks fixtures loudly at import rather than silently at assertion. | low |
| 7 | Performance Engineer | No concurrent HITL review load test against ADR-003 SignalR upgrade threshold — TC-190-D tests single-user dashboard load. ADR-003 specifies SignalR upgrade when concurrent HITL reviews > 10. With 10 reviewers each polling every 3 seconds, the status endpoint receives ~3 requests/second; under this load, 3-second render SLA may fail before the upgrade threshold is triggered. **Fix:** Add TC-224 (staging): 10 concurrent HITL dashboard polling clients against 10 P1 incidents in PENDING_APPROVAL. Assert — status endpoint p95 < 1000ms under concurrent load. If this test fails, ADR-003 SignalR upgrade becomes mandatory. | low |

**Resolution:** resolved — all 7 findings addressed 2026-06-24

### 2026-06-24 — test-plan — Party Mode (Run 2)
**Perspectives:** QA Lead, Security Tester, Performance Engineer

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | QA Lead | TC-004 vs TC-008 contradictory environment case assertions — TC-004 asserts `IncidentRecord.environment` is "unchanged" (case preserved); TC-008 (newly added) asserts it is lowercase (e.g. `"Staging"` → `"staging"`). Both cannot be true. Downstream non-production cap (TC-040) and escalation mode table (TC-147) both depend on `environment` comparison; if comparisons are case-sensitive and case is preserved, `"STAGING"` will not be recognised as non-production. **Fix:** Decide canonical behaviour (lowercase-normalise on ingest is recommended); update TC-004 Assert to say "environment stored lowercase" and ensure TC-008 is consistent. | medium |
| 2 | Security Tester | TC-232-XSS only tests inbound payload injection — does not test LLM-generated content rendering — the HITL dashboard renders `ClassificationResult.reasoning`, `DiagnosisResult.hypotheses[].evidence`, and `RecommendationResult.recommended_actions[].description` which are LLM-generated and could contain HTML-like content via prompt injection. TC-232-XSS covers the `description` and `service` payload fields only. **Fix:** Add TC-232-XSS-B: configure `MockLLMClient` to return reasoning trace containing `<script>alert(1)</script>`. Load HITL dashboard. Assert reasoning trace sections render as escaped text and no JavaScript dialog fires. | medium |
| 3 | Performance Engineer | TC-223 test setup is infeasible in staging with live LLM — TC-223 is typed "Performance (staging, live LLM)" but its Arrange requires "Azure OpenAI configured to return a schema-invalid response on the first classification attempt." A live Azure OpenAI deployment cannot be controlled to return invalid responses. **Fix:** Retype TC-223 as `Unit/Integration (MockLLMClient)`; scope assertion to "retry orchestration overhead per incident < 50ms" (proves the retry loop itself is non-blocking); add a note that overall 2000ms SLA budget with live LLM is covered by TC-220. | medium |
| 4 | QA Lead | FR-036 and FR-038 not updated in traceability matrix — TC-223 `Traces To` includes `FR-036, FR-038` but those rows in the traceability matrix do not include TC-223, creating a one-way trace. **Fix:** Add TC-223 to FR-036 and FR-038 rows in the traceability matrix. | low |
| 5 | Security Tester | TC-232-S requires a low-privilege test persona not specified anywhere — staging execution requires an Azure AD user without the `IncidentResponder` role; this test infrastructure dependency is not listed in the Test Environments table, Gate criteria, or Notes. **Fix:** Add a note to the Notes section: staging requires two Azure AD test users — one with `IncidentResponder` role (positive HITL tests) and one without (TC-232-S). | low |

**Resolution:** pending

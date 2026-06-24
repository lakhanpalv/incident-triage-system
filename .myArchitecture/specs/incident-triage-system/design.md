# Architectural Design — Incident Triage System

**Date:** 2026-06-23
**Author:** Paulo (Solutions Architect)
**Status:** draft
**Spec:** `.myArchitecture/specs/incident-triage-system/`
**Requirements:** `requirements.md` (approved), `functional-spec.md` (approved)
**Decision Records:** ADR-001, ADR-002, ADR-003, ADR-004, ADR-005, ADR-006, CDR-001, CDR-002, PDR-001, PDR-002, PDR-003, PDR-004, PDR-005

---

## Section 1: Conceptual View

### 1.1 System Context

The Incident Triage System is an AI-assisted decision intelligence layer that eliminates slow, inconsistent manual first-pass triage by ingesting heterogeneous incident signals and producing structured, confidence-scored, fully auditable triage decisions in under 2 seconds. It is not a remediation engine, not a chatbot, and not an autonomous agent — it is a decision support system with mandatory human-in-the-loop oversight for high-risk incidents.

The system sits between external signal producers (monitoring platforms, alerting tools, ticketing systems, log pipelines) and the existing incident management workflow. It processes each incident through a fixed, schema-validated pipeline and either completes autonomously (low-risk incidents) or holds state waiting for a human responder (high-risk incidents).

### 1.2 Actor and Component Boundaries

**External Signal Producers (inbound)**

| Actor | Source Type | Protocol |
|---|---|---|
| Monitoring platforms (Prometheus, Azure Monitor) | `monitoring` | Azure Event Hub or HTTP |
| Alerting tools (PagerDuty alerts, Opsgenie) | `alerts` | Azure Event Hub or HTTP |
| Ticketing systems (ServiceNow, Jira) | `ticket` | Azure Event Hub or HTTP |
| Log pipelines (Azure Log Analytics, Splunk) | `logs` | Azure Event Hub or HTTP |

**Internal Components**

| Component | Role |
|---|---|
| Ingestion Function (HTTP Trigger) | Validates payload, normalises incident record, writes to Table Storage `incidents` |
| Orchestrator (`runtime_handle_incident()`) | Durable Functions orchestrator — owns all state transitions, invokes agents as Activities |
| Classification Agent | Assigns severity, urgency, category; produces ClassificationResult |
| Diagnosis Agent | Produces ranked root cause hypotheses; produces DiagnosisResult |
| Recommendation Agent | Produces remediation actions, rollback option, runbook reference; produces RecommendationResult |
| Routing Agent | Assigns target team, escalation level, escalation mode; produces RoutingResult |
| HITL Gateway (HTTP Trigger) | Exposes HITL dashboard API — serves incident status, accepts approve/override/escalate actions |
| Notification Publisher | Publishes structured events to Event Hub `notification-events` topic |
| Observability Logger | Logs per-agent telemetry to Azure Application Insights |
| Evaluation Pipeline (`eval/run_eval.py`) | Executes full agent chain against synthetic dataset; computes accuracy scores; enforces CI gates |

**Human Actors**

| Actor | Role |
|---|---|
| Incident Commander | Reviews and approves/overrides/escalates P1 decisions via HITL dashboard |
| SRE / On-Call Engineer | Receives triage output, acts on routing assignment and recommendations |
| Security Responder | Reviews all security incidents via HITL dashboard regardless of priority |
| Support Operations | Receives routing assignments for L1/L2 incidents |

**External Azure Services**

| Service | Role |
|---|---|
| Azure OpenAI GPT-4 (private endpoint) | LLM inference for all 4 agents |
| Azure Table Storage | Interim persistence (incidents, agent_outputs, decision_traces, evaluation_results) — ADR-002 |
| Azure Event Hub (`incident-signals`) | Incident ingestion bus — decouples signal producers from pipeline |
| Azure Event Hub (`notification-events`) | Outbound notification bus — 5 event types per FR-066 |
| Azure Application Insights | Agent telemetry, latency, token usage, schema failure logs |
| Azure Blob Storage (immutable) | Audit logs, override records, schema failure logs — retention lock enabled |
| Azure API Management | Single external entry point — authentication, throttling, routing |

### 1.3 Data Flow Summary

```
External Signal Producer
        │
        ▼ (HTTPS via APIM)
[Ingestion HTTP Trigger]
        │ validate + normalise
        ▼
[Azure Table Storage — incidents]
        │
        ▼
[Durable Functions Orchestrator — runtime_handle_incident()]
        │
        ├─► ClassificationAgent ──► [Table Storage — agent_outputs]
        │
        ├─► DiagnosisAgent ──────► [Table Storage — agent_outputs]
        │
        ├─► RecommendationAgent ─► [Table Storage — agent_outputs]
        │
        ├─► RoutingAgent ────────► [Table Storage — agent_outputs]
        │
        ├─► [HITL_GATE — Durable external event wait (if hitl_required)]
        │         │
        │    [HITL Dashboard ◄──── React polls GET /incidents/{id}/status every 3s]
        │         │ approve/override/escalate
        │         ▼
        └─► COMPLETE ──► [Table Storage — decision_traces]
                    │
                    ├──► [Event Hub — notification-events]
                    └──► [Azure Blob Storage — audit log (immutable)]
```

---

## Section 2: Logical View

### 2.1 State Machine

The orchestrator executes the following fixed state sequence. No state may be skipped. All state transitions are logged. (FR-033, FR-037, constitution §2 Orchestrator Authority)

#### INGEST

- **Actor:** Ingestion HTTP Trigger Function
- **Input:** Raw HTTP payload from signal producer
- **Operation:** Validate payload against `incident.schema.json` via Pydantic. Assign unique `incident_id`. Normalise environment tag. Attach typed signal objects. Write normalised record to Table Storage `incidents` table via `IncidentRepository.write_incident()`.
- **Schema validated:** `incident.schema.json`
- **Transition — success:** CLASSIFY
- **Transition — schema failure:** Return structured error response with `validation_errors` array. Log raw payload + errors to immutable audit Blob. Do NOT enter pipeline.

#### CLASSIFY

- **Actor:** ClassificationAgent (Durable Activity)
- **Input:** Normalised `IncidentRecord`
- **Operation:** Invoke ClassificationAgent with incident record. Agent calls Azure OpenAI GPT-4 with `classification_prompt.yaml` system prompt. Returns `ClassificationResult` conforming to `classification.schema.json`. Pydantic validation applied to output before state transition.
- **Non-production cap (orchestrator-applied after CLASSIFY):** If `environment` in {staging, development, qa, loadtest}, orchestrator overrides severity → Sev3, urgency → Low, escalation_mode → autonomous. Override recorded in reasoning trace. (FR-012, FS-003)
- **Schema validated:** `classification.schema.json`
- **Retry (in-Activity):** On schema validation failure, the agent function itself catches the Pydantic `ValidationError`, appends the error details to the prompt context, and calls Azure OpenAI a second time within the same Durable Activity invocation. Durable's built-in `RetryOptions` are NOT used for this retry — in-Activity retry is required so the first attempt's validation errors are accessible for prompt augmentation. (FR-036)
- **Fallback (double failure):** Apply default Sev1 + High urgency, `low_confidence: true`, log failure, continue to PRIORITY_COMPUTE. (FR-038)
- **Transition:** PRIORITY_COMPUTE

#### PRIORITY_COMPUTE

- **Actor:** Orchestrator (no agent invoked — deterministic lookup)
- **Input:** Severity + Urgency from ClassificationResult (post non-production cap)
- **Operation:** `compute_priority()` applies the 16-cell matrix. Result is a single P1–P4 value. No ranges permitted.
- **Priority Matrix:**

| Severity \ Urgency | Critical | High | Medium | Low |
|--------------------|----------|------|--------|-----|
| **Sev0** | P1 | P1 | P1 | P1 |
| **Sev1** | P1 | P1 | P2 | P2 |
| **Sev2** | P2 | P2 | P3 | P3 |
| **Sev3** | P3 | P4 | P4 | P4 |

- **Transition:** DIAGNOSE

#### DIAGNOSE

- **Actor:** DiagnosisAgent (Durable Activity)
- **Input:** `IncidentRecord` + `ClassificationResult`
- **Operation:** Invoke DiagnosisAgent. Returns `DiagnosisResult` conforming to `diagnosis.schema.json`. All hypotheses require at least one evidence item from actual signals. No fabricated metric values.
- **Schema validated:** `diagnosis.schema.json`
- **Retry (in-Activity):** On schema validation failure, the agent function itself catches the Pydantic `ValidationError`, appends the error details to the prompt context, and calls Azure OpenAI a second time within the same Durable Activity invocation. Durable's built-in `RetryOptions` are NOT used for this retry — in-Activity retry is required so the first attempt's validation errors are accessible for prompt augmentation.
- **Fallback:** Set `diagnosis_unavailable: true`, pass null diagnosis to next state. (FR-039)
- **Transition:** RECOMMEND

#### RECOMMEND

- **Actor:** RecommendationAgent (Durable Activity)
- **Input:** `ClassificationResult` + `DiagnosisResult` (may be null) + `runbook_registry` (from `runbook-registry.yaml`)
- **Operation:** Invoke RecommendationAgent. Returns `RecommendationResult` conforming to `recommendation.schema.json`. `runbook_ref` always populated (default: `RB-DEFAULT-ONCALL-001`). Actions priority-ordered high → medium → low.
- **Schema validated:** `recommendation.schema.json`
- **Retry (in-Activity):** On schema validation failure, the agent function itself catches the Pydantic `ValidationError`, appends the error details to the prompt context, and calls Azure OpenAI a second time within the same Durable Activity invocation. Durable's built-in `RetryOptions` are NOT used for this retry — in-Activity retry is required so the first attempt's validation errors are accessible for prompt augmentation.
- **Fallback:** Return default runbook ref, set `recommendations_unvalidated: true`. (FR-039)
- **Transition:** ROUTE

#### ROUTE

- **Actor:** RoutingAgent (Durable Activity)
- **Input:** `ClassificationResult` + `DiagnosisResult` + computed priority (P1–P4) + `routing_config` (from `routing-config.yaml`)
- **Operation:** Invoke RoutingAgent. Assigns `target_team`, `escalation_level`, `escalation_mode`. Security override fires if category = `security` — forces target_team = security-ops, HITL triggered unconditionally. Fallback routing to default on-call team if service not found in routing table.
- **Escalation Level Mapping (deterministic):**

| Priority | Escalation Level |
|----------|-----------------|
| P1 | SEV_ESCALATION |
| P2 | L2 |
| P3 | L1 |
| P4 | L1 |

- **Escalation Mode Table:**

| Severity \ Urgency | Critical | High | Medium | Low |
|--------------------|----------|------|--------|-----|
| **Sev0** | blocking | blocking | blocking | blocking |
| **Sev1** | non_blocking | non_blocking | degraded | degraded |
| **Sev2** | degraded | degraded | degraded | degraded |
| **Sev3** | autonomous | autonomous | autonomous | autonomous |

Non-production incidents: always `autonomous` (overrides table).

- **Schema validated:** `routing.schema.json`
- **Retry (in-Activity):** On schema validation failure, the agent function itself catches the Pydantic `ValidationError`, appends the error details to the prompt context, and calls Azure OpenAI a second time within the same Durable Activity invocation. Durable's built-in `RetryOptions` are NOT used for this retry — in-Activity retry is required so the first attempt's validation errors are accessible for prompt augmentation.
- **Fallback:** Default on-call team, `routing_fallback: true`, `routing_confidence: low`. (FR-027, FR-039)
- **Transition:** HITL_GATE

#### HITL_GATE

- **Actor:** Orchestrator (rule evaluation — no agent)
- **Input:** Priority, confidence, category, escalation_mode from assembled partial decision
- **HITL Trigger Rules (evaluated in order — any match sets `hitl_required: true`):**

| Rule | Condition | HITL Mode |
|---|---|---|
| P1 unconditional | priority = P1 | blocking (Sev0) / non_blocking (Sev1) |
| Low-confidence P2 | priority = P2 AND confidence < 0.5 | non_blocking |
| Security unconditional | category = security | non_blocking (Sev1/Sev2), blocking (Sev0) |

- **Blocking mode (Sev0):** Durable Function pauses using external event pattern. No final decision returned until human acts. Timeout: 15 min (`HITL_TIMEOUT_SEV0_MINUTES`). On timeout: escalate level, re-enter PENDING_APPROVAL, emit `HITL_Timeout_Escalation` event.
- **Non-blocking mode (Sev1, Sev2 security-override):** Preliminary decision returned immediately with `triage_outcome: "pending_human_review"`. Human review proceeds in parallel. Timeout: 30 min.
- **Degraded mode pass-through:** `escalation_mode = degraded` → HITL_GATE evaluates to no-HITL, passes through immediately. `triage_outcome: "degraded_result"`.
- **Autonomous / bypass:** P3/P4 non-security with confidence >= 0.5 → HITL_GATE evaluates to no-HITL. `triage_outcome: "completed"`.
- **Emits:** `HITL_Review_Required` event when hitl_required = true.
- **Transition — hitl_required:** PENDING_APPROVAL (Durable await)
- **Transition — no HITL:** COMPLETE

**HumanApproval Event Contract**

The HITL dashboard API (`src/api/hitl.py`) raises the Durable Functions external event using the `DurableOrchestrationClient` binding (not raw HTTP to the management API). The function is bound as a Durable client via `@app.route(methods=["POST"])` + `DurableOrchestrationClient` input binding. It calls:

```python
await client.raise_event(instance_id, "HumanApproval", payload)
```

Using the binding avoids management API key management entirely — the Durable extension handles the internal event delivery. The `instance_id` is retrieved from `IncidentRepository.get_incident(incident_id).orchestration_instance_id`. For reference (external callers or testing only), the equivalent raw HTTP endpoint is:

```
POST {durable_management_base_url}/instances/{instance_id}/raiseEvent/HumanApproval
```

Event payload schema (JSON):
```json
{
  "action": "approve" | "override" | "escalate",
  "approver_id": "<Azure AD user object ID>",
  "approver_email": "<email from token claims>",
  "timestamp": "<ISO 8601 UTC>",
  "override_fields": {
    "severity": "<Sev0-Sev3 | null>",
    "urgency": "<Critical|High|Medium|Low | null>",
    "target_team": "<team_id | null>",
    "notes": "<free text, max 500 chars | null>"
  }
}
```

The `instance_id` is stored in the `incidents` Table Storage record at INGEST time (written by the orchestrator starter function). The HITL API retrieves it from `IncidentRepository.get_incident(incident_id).orchestration_instance_id`.

The orchestrator validates the event payload (Pydantic `HITLActionEvent` model) before transitioning to COMPLETE. Invalid payloads are rejected with HTTP 422 by the HITL API before the event is raised.

**Identity claim extraction:** The HITL API (`src/api/hitl.py`) extracts `approver_id` and `approver_email` from the Easy Auth-injected `X-MS-CLIENT-PRINCIPAL` header (base64-encoded JSON containing `claims` array). The API does NOT perform manual JWT decoding — it reads the pre-validated claims populated by Easy Auth before the request reaches function code. Relevant claims: `http://schemas.microsoft.com/identity/claims/objectidentifier` → `approver_id`; `http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress` → `approver_email`. These are populated by Azure Functions Easy Auth from the validated Entra ID token.

#### COMPLETE

- **Actor:** Orchestrator
- **Operation:** Assemble final `DecisionRecord` conforming to `decision.schema.json`. Write to Table Storage `decision_traces`. Write full decision trace (all agent inputs/outputs/confidence/latency). Emit `Triage_Decision_Completed` event (and `degraded_mode_activated` if applicable) to Event Hub `notification-events`. Log all five required fields per agent to Application Insights.
- **Write order and idempotency:** `agent_outputs` records are written per-agent during pipeline execution (at the end of each Activity invocation), not at COMPLETE. `decision_traces` is written last. Both writes are idempotent by (`incident_id`, `agent_name`) key — safe to retry on partial failure without data corruption. Azure Table Storage does not support cross-partition atomic transactions; idempotent writes are the consistency strategy.

### 2.2 Agent Contracts

All agents conform to CDR-002. No agent calls another agent. No agent reads from or writes to storage directly.

#### ClassificationAgent

| Property | Value |
|---|---|
| Module | `src/agents/classification.py` |
| Function signature | `run(input: IncidentRecord, llm_client: LLMClientProtocol) -> ClassificationResult` |
| Prompt file | `src/agents/prompts/classification_prompt.yaml` |
| Input schema | `incident.schema.json` (as Pydantic `IncidentRecord`) |
| Output schema | `classification.schema.json` (as Pydantic `ClassificationResult`) |
| Retry behaviour | One retry; validation errors appended to prompt on schema failure |
| Fallback output | Sev1 / High urgency / `low_confidence: true` / HITL triggered |
| Key domain rules encoded in prompt | Severity definitions (Sev0–Sev3), urgency definitions, category enum, 2000-char summarisation trigger, non-production context signals |

#### DiagnosisAgent

| Property | Value |
|---|---|
| Module | `src/agents/diagnosis.py` |
| Function signature | `run(input: IncidentRecord, classification: ClassificationResult, llm_client: LLMClientProtocol) -> DiagnosisResult` |
| Prompt file | `src/agents/prompts/diagnosis_prompt.yaml` |
| Input schema | `incident.schema.json` + `classification.schema.json` |
| Output schema | `diagnosis.schema.json` (as Pydantic `DiagnosisResult`) |
| Retry behaviour | One retry with validation errors |
| Fallback output | `diagnosis_unavailable: true`; null diagnosis passed downstream |
| Key domain rules encoded in prompt | Evidence requirement per hypothesis, no fabricated values, root-trigger vs cascade distinction, unknowns pattern |

#### RecommendationAgent

| Property | Value |
|---|---|
| Module | `src/agents/recommendation.py` |
| Function signature | `run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult \| None, runbook_registry: RunbookRegistry, llm_client: LLMClientProtocol) -> RecommendationResult` |
| Prompt file | `src/agents/prompts/recommendation_prompt.yaml` |
| Output schema | `recommendation.schema.json` (as Pydantic `RecommendationResult`) |
| Retry behaviour | One retry |
| Fallback output | Default runbook ref `RB-DEFAULT-ONCALL-001`, `recommendations_unvalidated: true` |
| Key domain rules encoded in prompt | Priority ordering, rollback trigger condition, runbook matching logic |

#### RoutingAgent

| Property | Value |
|---|---|
| Module | `src/agents/routing.py` |
| Function signature | `run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult \| None, priority: Priority, routing_config: RoutingConfig, llm_client: LLMClientProtocol) -> RoutingResult` |
| Prompt file | `src/agents/prompts/routing_prompt.yaml` |
| Output schema | `routing.schema.json` (as Pydantic `RoutingResult`) |
| Retry behaviour | One retry |
| Fallback output | Default on-call team, `routing_fallback: true`, `routing_confidence: low` |
| Key domain rules encoded in prompt | Security override (unconditional security-ops routing), escalation level mapping, fallback routing |

**LLM Client Lifecycle:** `AzureOpenAIClient` is instantiated once at Function App startup as a module-level singleton in `src/llm/client.py`. The singleton is passed as `llm_client` argument by the orchestrator when invoking each agent Activity. Agents never instantiate LLM clients (CDR-002 enforcement). For local evaluation, `MockLLMClient` implementing the same `LLMClientProtocol` is injected instead (ADR-005).

### 2.3 Schema Validation Chain

```
INGEST        → incident.schema.json       (Pydantic IncidentRecord)
CLASSIFY      → classification.schema.json (Pydantic ClassificationResult)
DIAGNOSE      → diagnosis.schema.json      (Pydantic DiagnosisResult)
RECOMMEND     → recommendation.schema.json (Pydantic RecommendationResult)
ROUTE         → routing.schema.json        (Pydantic RoutingResult)
COMPLETE      → decision.schema.json       (Pydantic DecisionRecord)
```

Each output is validated before the next state is entered. Raw LLM text is never returned to any caller at any point (BR-011, constitution Rule 1).

**`orchestration_instance_id` — system-assigned field (not in `incident.schema.json`):** The `incidents` Table Storage entity carries one additional column beyond what `incident.schema.json` governs: `orchestration_instance_id`, written by the Durable Functions starter function immediately after `runtime_handle_incident()` is started. This field is not part of the inbound payload schema (which `incident.schema.json` fully governs) — it is a system-assigned correlation identifier generated by the Durable Functions runtime. The `IncidentRepository` protocol exposes it via `get_incident(incident_id).orchestration_instance_id` for use by the HITL API. Axel must add `orchestration_instance_id: Optional[str] = None` to the `IncidentRecord` Pydantic model as a non-required system field.

---

## Section 3: Physical View — Azure Deployment Topology

### 3.1 Services and Roles

| Azure Service | Configuration | Role |
|---|---|---|
| Azure API Management | Single external ingress, OAuth 2.0 / Managed Identity caller auth, throttling policy | Entry point for incident ingestion (external callers); rate limiting; request routing to Ingestion Function. APIM uses its System-Assigned Managed Identity to acquire an Azure AD token scoped to the Function App's App Registration, and passes it as `Authorization: Bearer` on calls to the Ingestion Function — required because Easy Auth is enabled App-wide (not endpoint-scoped). The HITL API (`GET /incidents/{id}/status`, `POST /incidents/{id}/actions`) is accessed directly by the HITL dashboard React app using MSAL tokens; it is not routed through APIM. |
| Azure Event Hub — `incident-signals` | Standard tier, 1 partition group (Phase 1), consumer group: `triage-pipeline` | Incident ingestion bus; decouples signal producers; absorbs traffic spikes (NFR-012) |
| Azure Event Hub — `notification-events` | Standard tier, 5 event types | Outbound bus for `Triage_Decision_Completed`, `HITL_Review_Required`, `HITL_Timeout_Escalation`, correction event, `degraded_mode_activated` |
| Azure Functions — HTTP Trigger | **Elastic Premium EP1 (Phase 1)**; Python 3.10 runtime. Elastic Premium eliminates cold-start latency (pre-warmed instances) at approximately $0.40/hour (~$288/month) — chosen over Consumption plan specifically because NFR-001 requires <2s p95 end-to-end and Python cold starts on Consumption plan routinely exceed 2s. Scale-to-zero is disabled via `minimumInstanceCount: 1`. **Cost note (personal learning project):** Local development uses Azure Functions Core Tools (`func start`) — zero cloud cost, no cold starts. Consumption plan is acceptable for early integration testing phases where NFR-001 is not being measured. EP1 is required only when validating end-to-end latency against NFR-001 targets. | Ingestion endpoint, HITL dashboard API (`GET /incidents/{id}/status`, `POST /incidents/{id}/actions`) |
| Azure Functions — Durable Functions | Same Function App; Durable Extension | `runtime_handle_incident()` orchestrator + 4 agent Activity functions |
| Azure Table Storage | Bundled in Functions Storage Account; 4 tables. Write strategy: idempotent by (incident_id, agent_name) — safe retry on partial failure. No cross-partition transactions used. Data retention: incidents and decision_traces 1 year → archive to Blob; agent_outputs 30 days; evaluation_results 90 days.

**Table entity schemas:**

`incidents` table: PartitionKey = `incident_id`, RowKey = `"record"`, fields: `incident_id`, `source_type`, `environment`, `raw_payload_json`, `normalized_at`, `orchestration_instance_id`, `triage_outcome`, `status`.

`agent_outputs` table: PartitionKey = `incident_id`, RowKey = `agent_name` (one of: `classification`, `diagnosis`, `recommendation`, `routing`), fields: `output_json` (serialised agent result), `confidence` (float), `latency_ms` (int), `schema_valid` (bool), `token_usage` (int), `attempt_count` (int: 1 or 2).

`decision_traces` table: PartitionKey = `incident_id`, RowKey = `"final"`, fields: summary `DecisionRecord` as JSON (see below), `written_at`, `triage_outcome`, `hitl_required`, `override_applied`.

**`decision_traces` entity size constraint:** Azure Table Storage has a 1MB entity size limit. `decision_traces` stores a **summary** `DecisionRecord` — it contains metadata fields (incident_id, triage_outcome, priority, target_team, confidence, hitl_required, timestamps) and references to agent outputs by (incident_id, agent_name) key, NOT the full agent output payloads embedded inline. Full agent output payloads are stored separately in the `agent_outputs` table and retrieved via `IncidentRepository.get_agent_output(incident_id, agent_name)`. The summary DecisionRecord is estimated at <50KB for any realistic incident — well within the 1MB limit.

`evaluation_results` table: PartitionKey = `run_id` (ISO 8601 timestamp of eval run), RowKey = `incident_id`, fields: `predicted_severity`, `actual_severity`, `severity_match` (bool), `predicted_root_cause`, `actual_root_cause`, `root_cause_match` (bool), `overall_score` (float 0–1).

**`IncidentRepository` protocol extension for `evaluation_results`:** The `evaluation_results` table uses a run-centric access pattern (PartitionKey = `run_id`) that differs from the incident-centric pattern of the other three tables. CDR-001 requires all persistence through `IncidentRepository`. To maintain this constraint while supporting the eval read path, `IncidentRepository` in `src/repository/protocol.py` MUST include two additional methods: `write_evaluation_result(run_id: str, result: EvaluationResult) -> None` and `get_evaluation_results_by_run(run_id: str) -> list[EvaluationResult]`. These are the only methods on the protocol that take `run_id` as the primary key. The `eval/run_eval.py` pipeline reads via `get_evaluation_results_by_run()` for regression comparison. | `incidents`, `agent_outputs`, `decision_traces`, `evaluation_results` — accessed exclusively via `IncidentRepository` protocol (ADR-002) |
| Azure OpenAI — GPT-4 | Private endpoint; Managed Identity; 4 model deployments (classification, diagnosis, recommendation, routing) | LLM inference; one deployment per agent for quota isolation |
| Azure Application Insights | Connected to Function App | Per-agent latency, token usage, confidence, schema validation failures, state transition logs |
| Azure Blob Storage (immutable) | Immutability policy enabled; retention lock | Audit logs, override records, schema failure raw outputs — write-once, never deletable via application code (NFR-008) |
| Azure Web App | Basic tier (Phase 1); React SPA | HITL dashboard; polls `GET /incidents/{id}/status` every 3 seconds (ADR-003) |
| Azure Managed Identity | System-assigned on Function App and Web App | All service-to-service auth; no credentials in code (NFR-007) |
| Azure Key Vault | Referenced via Managed Identity | `DASHBOARD_BASE_URL`, `HITL_TIMEOUT_*` env vars, non-secret configuration references |

### 3.2 Networking

- Azure OpenAI accessed via **private endpoint** — no public internet traversal for LLM calls
- Azure Table Storage accessed via **private endpoint** or service endpoint within Azure VNet (Phase 1: service endpoint)
- Incident ingestion enters via **Azure API Management** — the Ingestion Function endpoint is not directly exposed to external callers. HITL endpoints (`GET /incidents/{id}/status`, `POST /incidents/{id}/actions`) are directly internet-accessible HTTPS endpoints on the Function App — not routed through APIM — and are protected exclusively by Easy Auth bearer token enforcement (Azure AD required). This is intentional: the HITL dashboard is an internal tool accessed by authenticated responders, not an externally throttled API.
- **Managed Identity** used for all service-to-service auth: Functions → OpenAI, Functions → Table Storage, Functions → Event Hub, Functions → Application Insights, Functions → Blob Storage
- HITL Dashboard (Azure Web App) authenticates via **Azure AD** — unauthenticated users cannot access any HITL API (NFR-009)
- **Easy Auth and APIM integration:** Azure Functions Easy Auth (built-in authentication) is enabled on the Function App and configured to require Azure AD (Entra ID) bearer tokens. Unauthenticated requests are rejected with HTTP 401 before reaching function code. Easy Auth applies to ALL HTTP triggers on the Function App — both the Ingestion Function and the HITL API endpoints. To prevent Easy Auth from breaking the APIM→Ingestion path: APIM is configured to use its **System-Assigned Managed Identity** to acquire an Azure AD access token scoped to the Function App's App Registration, and passes it as the `Authorization: Bearer` header on every call to the Ingestion Function. This means APIM authenticates to the Function App using its identity, not a shared key. The HITL dashboard React app acquires tokens via MSAL and sends them as `Authorization: Bearer` headers — this covers both `GET /incidents/{id}/status` and `POST /incidents/{id}/actions`. Summary: every caller that reaches any HTTP trigger on the Function App must present a valid Azure AD token — APIM uses its MI token for ingestion, React uses MSAL tokens for HITL endpoints.

### 3.3 Durable Functions State Persistence

Azure Durable Functions persists orchestration history to the Azure Storage account (same account as Table Storage). An incident in `PENDING_APPROVAL` (blocking Sev0 HITL wait) survives a Function host restart — the orchestrator resumes from the last committed checkpoint. This satisfies NFR-013 and FR-441 (blocking HITL state durability).

The external event pattern is used for the HITL blocking wait:
```python
# Orchestrator pauses here for blocking HITL
approval_event = yield context.wait_for_external_event("HumanApproval")
```
The HITL dashboard API sends the external event via the Durable Functions HTTP management API when the responder acts.

---

## Section 4: Component Mapping

| FS-ID | Feature | Design Component | Module Path |
|---|---|---|---|
| FS-001 | Incident Ingestion and Schema Validation | HTTP Trigger Function + `IncidentRepository.write_incident()` | `src/orchestrator/ingest.py` + `src/repository/table_storage.py` |
| FS-002 | Severity, Urgency, Category Classification | `ClassificationAgent.run()` | `src/agents/classification.py` |
| FS-003 | Non-Production Severity/Urgency Cap | Orchestrator post-CLASSIFY override in `runtime_handle_incident()` | `src/orchestrator/runtime.py` |
| FS-004 | Sparse and Missing Signal Handling | `ClassificationAgent` + `DiagnosisAgent` sparse-signal branches | `src/agents/classification.py`, `src/agents/diagnosis.py` |
| FS-005 | Long Incident Text Summarisation | `ClassificationAgent` long-text summarisation path | `src/agents/classification.py` |
| FS-006 | Priority Computation | `compute_priority()` deterministic matrix | `src/orchestrator/priority.py` |
| FS-007 | Root Cause Diagnosis | `DiagnosisAgent.run()` | `src/agents/diagnosis.py` |
| FS-008 | Actionable Remediation Recommendations | `RecommendationAgent.run()` | `src/agents/recommendation.py` |
| FS-009 | Incident Routing and Escalation | `RoutingAgent.run()` + `routing-config.yaml` + `runbook-registry.yaml` | `src/agents/routing.py` + `src/config/` |
| FS-010 | HITL Gate Trigger Rules | `evaluate_hitl_gate()` | `src/orchestrator/hitl_gate.py` |
| FS-011 | HITL Blocking/Non-Blocking Modes | Durable external event pattern + HITL API | `src/orchestrator/runtime.py` + `src/api/hitl.py` |
| FS-012 | Degraded Mode Pass-Through | `evaluate_hitl_gate()` degraded branch | `src/orchestrator/hitl_gate.py` |
| FS-013 | State Machine Orchestration | `runtime_handle_incident()` Durable orchestrator | `src/orchestrator/runtime.py` |
| FS-014 | Evaluation Pipeline and CI Gates | `eval/run_eval.py` + `eval/reports/` | `eval/` |
| FS-015 | Full Observability — Decision Traces | `ObservabilityLogger` → Application Insights + `IncidentRepository.write_decision_trace()` | `src/observability/logger.py` + `src/repository/table_storage.py` |
| FS-016 | Notification Event Bus | `NotificationPublisher` → Event Hub `notification-events` | `src/notifications/publisher.py` |
| FS-017 | HITL Dashboard | React SPA (Azure Web App) + `GET /incidents/{id}/status` API | `src/api/hitl.py` (backend) + `frontend/` (React) |

---

## Section 5: STRIDE Threat Model Summary

| Category | Top Threat | Mitigation |
|---|---|---|
| **Spoofing** | Unauthenticated caller impersonating a monitoring platform submits malicious incident payloads | Azure API Management enforces OAuth 2.0 / Managed Identity caller authentication. Incident ingestion endpoint is not directly exposed. |
| **Tampering** | Incident payload modified in transit to alter severity classification | HTTPS-only transport enforced at APIM layer. Pydantic schema validation at ingestion boundary rejects malformed payloads. Immutable audit Blob stores original validated payload. Decision records in Table Storage are append-only via `IncidentRepository`. Prompt injection defense: agent prompts use explicit system/user message separation — incident signal data is always inserted into the `user` message content block, never into the `system` prompt. The confidence score and HITL gate (FR-032) serve as the primary runtime defense — anomalously high-confidence outputs on ambiguous signals trigger human review. |
| **Repudiation** | HITL override action not attributable to a specific responder | Azure AD authenticated responder identity is captured in every HITL action (FR-044). Override records written to immutable Blob Storage with retention lock — cannot be deleted via application code paths (NFR-008). |
| **Information Disclosure** | LLM prompt/response containing sensitive incident data leaks to unauthorised parties | Azure OpenAI accessed via private endpoint — no public internet traversal. Prompts version-controlled in repository (ADR-004) — no dynamic secrets in prompts. Audit log access controlled via Azure RBAC. Schema failure logs truncated at 10KB before storage (FR-056). |
| **Denial of Service** | High-volume incident flood overwhelms triage pipeline during major outage | Azure Event Hub buffers incident signals (NFR-012) — backpressure never causes data loss at ingest. Azure Functions scale-out handles processing spikes. APIM throttling policy caps per-caller request rate. Durable Functions queue-based execution absorbs burst load. |
| **Elevation of Privilege** | Unauthenticated HITL approve/override escalation changes a P1 decision | Azure AD RBAC enforces access to HITL API — unauthenticated requests rejected (NFR-009). Every HITL action requires authenticated responder token. Override field set is bounded (BR-012) — `incident_id`, `timestamp`, and schema-structural fields are immutable. P1 actions require explicit confirmation dialog (FR-043). |

---

## Section 6: Performance Strategy

| NFR | Target | Design Mechanism |
|---|---|---|
| NFR-001 | < 2s end-to-end (p95) | Sequential Durable Activity chain — each agent targets ≤ 500ms. Event Hub notification publish is async, off the critical path. PRIORITY_COMPUTE is an in-process deterministic lookup (~1ms). Elastic Premium plan eliminates cold-start latency; `minimumInstanceCount: 1` ensures at least one pre-warmed instance at all times. |
| NFR-002 | Per-agent < 500ms (p95); Routing < 200ms | Azure OpenAI GPT-4 Turbo with streaming disabled. Prompt constraints cap output token count. RoutingAgent is primarily rule-based (config lookup + LLM for reasoning trace only), targeting 200ms. |
| NFR-003 | ≥ 85% severity classification accuracy | Prompt versioning (ADR-004) ensures prompt changes are deliberate and CI-gated. Evaluation pipeline (ADR-005) runs on every PR. CI gate fails build below 85% (FR-050). |
| NFR-004 | ≥ 70% root cause accuracy | Same evaluation pipeline + regression detection vs stored baseline (FR-053). Semantic equivalence scoring (scoring_methodology.md §3) prevents penalising correct-but-differently-worded answers. |
| NFR-005 | 100% schema compliance | Pydantic validation at every state transition (FR-035). Retry with validation errors appended (FR-036). No raw LLM output ever returned (BR-011). CI gate fails on any schema failure (FR-052). |
| NFR-012 | Event Hub buffering | Event Hub consumer group on ingestion function. Azure Event Hub retention policy (1 day Phase 1). Backpressure from triage pipeline never causes data loss at ingest. |
| NFR-013 | Durable state persistence | Azure Storage-backed Durable Functions orchestration history. HITL blocking state (`PENDING_APPROVAL`) survives Function host restart. State machine resumes from last committed checkpoint. |
| NFR-014 | Local testability without Azure | `eval/run_eval.py` with injectable `MockLLMClient` (`--mock` flag). All agents are plain Python callables — no Azure SDK imports. `IncidentRepository` protocol allows `InMemoryRepository` for unit tests (CDR-001). |
| HITL polling | HITL endpoints not behind APIM — no APIM throttling | Azure Functions `host.json` configuration: `maxOutstandingRequests: 200`, `maxConcurrentOrchestratorFunctions: 10`. During Phase 1 (personal learning project), polling load is low (single-digit concurrent HITL sessions). If concurrent P1 incidents scale, evaluate Azure SignalR upgrade (ADR-003) to replace polling. |

---

## Section 7: Governing Constitution References

| Section | Rule | Application in This Design |
|---|---|---|
| §2.1 TDD by Default | Tests written before implementation code | All agent functions in `src/agents/` have corresponding test files in `tests/agents/` with failing tests before Axel writes implementation |
| §3.3 Gate 3 TRACE | Every source file and public function carries TRACE comments | Every file in `src/` carries `# TRACE: FR-XXX, TASK-XXX, TC-XXX`; enforced by CDR-002 and Axel's Gate 3 checklist |
| §3.4 Gate 4 Validation | Coverage ≥ 80%, linting clean | pytest-cov enforces 80% line coverage; pylint/flake8 enforces 0 errors; `validation.md` created by Maia |
| §4.5 Traceability | requirement → test → implementation chain unbroken | Every TASK in tasks.md references FR-XXX, TC-XXX; TRACE comments link back; design.md → functional-spec.md → requirements.md chain maintained |
| Runtime Rule 1 | Schema Supremacy | Pydantic validation at every agent boundary; no raw LLM output ever propagates |
| Runtime Rule 2 | Orchestrator Authority | `runtime_handle_incident()` is the sole owner of state transitions; CDR-002 prohibits agent-to-agent calls |
| Runtime Rule 9 | No Hidden Logic | All prompts in version-controlled YAML files (ADR-004); all routing and runbook config in version-controlled YAML files (ADR-006) |

---

## Section 8: Project Source Structure

```
src/
├── agents/
│   ├── classification.py          # ClassificationAgent.run()
│   ├── diagnosis.py               # DiagnosisAgent.run()
│   ├── recommendation.py          # RecommendationAgent.run()
│   ├── routing.py                 # RoutingAgent.run()
│   └── prompts/                   # Versioned YAML prompt files (ADR-004)
│       ├── classification_prompt.yaml
│       ├── diagnosis_prompt.yaml
│       ├── recommendation_prompt.yaml
│       └── routing_prompt.yaml
├── orchestrator/
│   ├── runtime.py                 # runtime_handle_incident() — Durable orchestrator
│   ├── ingest.py                  # Ingestion HTTP Trigger — validates payload, writes to incidents table (FS-001)
│   ├── priority.py                # compute_priority() — deterministic 16-cell matrix
│   └── hitl_gate.py               # evaluate_hitl_gate() — HITL trigger rules + mode
├── schemas/
│   ├── incident.py                # Pydantic IncidentRecord (from incident.schema.json)
│   ├── classification.py          # Pydantic ClassificationResult
│   ├── diagnosis.py               # Pydantic DiagnosisResult
│   ├── recommendation.py          # Pydantic RecommendationResult
│   ├── routing.py                 # Pydantic RoutingResult
│   ├── decision.py                # Pydantic DecisionRecord (from decision.schema.json)
│   └── hitl.py                    # Pydantic HITLActionEvent — validates HumanApproval event payload
├── llm/
│   └── client.py                  # AzureOpenAIClient singleton + LLMClientProtocol (injected by orchestrator; MockLLMClient for eval)
├── repository/
│   ├── protocol.py                # IncidentRepository ABC/Protocol (CDR-001, ADR-002)
│   └── table_storage.py           # TableStorageRepository — Azure Table Storage impl
├── config/
│   ├── routing-config.yaml        # Service-to-team mapping + default fallback (ADR-006, PDR-004)
│   └── runbook-registry.yaml      # Category+layer → runbook_ref + default RB-DEFAULT-ONCALL-001 (ADR-006, PDR-003)
├── notifications/
│   └── publisher.py               # NotificationPublisher → Event Hub notification-events
├── observability/
│   └── logger.py                  # ObservabilityLogger → Application Insights
└── api/
    └── hitl.py                    # HITL dashboard API endpoints

eval/
├── run_eval.py                    # Evaluation pipeline entry point (ADR-005)
│                                  # Usage: python eval/run_eval.py [--mock] [--dataset ...]
│                                  #        [--baseline eval/reports/baseline.json] [--threshold 0.05]
└── reports/                       # JSON evaluation reports (gitignored output artifacts — EXCEPT baseline.json)
    └── baseline.json              # baseline.json — committed to git (not gitignored); updated after each approved release
                                   # CI always has access to the committed baseline for FR-053 regression comparison

tests/                             # pytest test suite (mirrors src/ structure)
├── agents/
├── orchestrator/
├── schemas/
├── repository/
└── evaluation/

synthetic_data/                    # Labelled incident dataset (≥ 100 incidents, governed — PDR-005)

docs/99_schemas/                   # Canonical JSON schemas — source of truth
frontend/                          # React HITL dashboard (Azure Web App)
infrastructure/                    # Bicep IaC templates — provisions all 11 Azure services (Function App, APIM,
                                   # Table Storage, Event Hubs, OpenAI, App Insights, Blob Storage, Web App,
                                   # Key Vault, Managed Identity wiring). Reviewed and deployed by Lina (Operations).
                                   # Deferred to Lina's infra-review session — not authored by Paulo.
                                   #
                                   # DEPLOYMENT PREREQUISITE (flag for Lina): Easy Auth + APIM Managed Identity
                                   # wiring MUST be implemented in Bicep — cannot be done manually without risk
                                   # of misconfiguration. Required Bicep resources:
                                   #   1. Function App Easy Auth config (azureActiveDirectory provider, Allowed Audience = App Registration client ID)
                                   #   2. APIM System-Assigned MI role assignment on Function App's App Registration (role: "Azure Functions Contributor" or custom)
                                   #   3. APIM policy fragment: acquire MI token for Function App audience and inject as Authorization header on ingestion calls
```

---

## Section 9: Decision Record Index

| ID | Type | Title | Status |
|---|---|---|---|
| ADR-001 | ADR | Durable Functions Orchestration — Strict Sequential Activity Chain | ready_for_approval |
| ADR-002 | ADR | Persistence Layer — Azure Table Storage with Repository Abstraction for Cosmos DB Migration | ready_for_approval |
| ADR-003 | ADR | HITL Dashboard Real-Time Updates — 3-Second Polling with SignalR Upgrade Path | ready_for_approval |
| ADR-004 | ADR | Agent Prompt Versioning — YAML/JSON Files in Repository | ready_for_approval |
| ADR-005 | ADR | Evaluation Pipeline — Plain Python Script with Mock LLM Injection | ready_for_approval |
| ADR-006 | ADR | Routing Config and Runbook Registry — YAML Config Files Bundled with Deployment | ready_for_approval |
| CDR-001 | CDR | Repository Pattern for All Persistence — Enforced Interface Contract | ready_for_approval |
| CDR-002 | CDR | Agent Function Signature Conventions, TRACE Comments, and Statelessness Enforcement | ready_for_approval |
| PDR-001 | PDR | Confidence Threshold Calibration — 0.5 HITL Trigger vs 0.7 Signal Quality Boundary | ready_for_approval |
| PDR-002 | PDR | Degraded Mode User Communication — `degraded_result` Outcome Visibility | ready_for_approval |
| PDR-003 | PDR | Default Runbook Reference Registry — Ownership, Default Value, and Update Process | ready_for_approval |
| PDR-004 | PDR | Service-to-Team Mapping Governance — Storage, Authority, and Update Process | ready_for_approval |
| PDR-005 | PDR | Evaluation Dataset Governance — Labelling Authority, Ground Truth Updates, and Regression Threshold Policy | ready_for_approval |

---

## Critique Log

### 2026-06-23 — design — Party Mode
**Perspectives:** Security Architect, Senior Developer, DevOps Engineer, Database Administrator

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Security Architect | HITL Function endpoint auth gap — Section 3.2 claims "unauthenticated users cannot access any HITL API" but the HITL API runs on Azure Functions HTTP Triggers (not the Web App). The design does not specify whether APIM covers HITL endpoints, or whether Easy Auth / bearer-token validation is enabled on the Function App. `POST /incidents/{id}/actions` (approve/override/escalate) may be reachable without Azure AD token validation. Corrective action: explicitly specify the auth enforcement path for HITL endpoints (APIM policy, Function-level Easy Auth, or code-level validation in `src/api/hitl.py`). | high |
| 2 | Senior Developer | HumanApproval external event payload contract missing — Section 3.3 shows `yield context.wait_for_external_event("HumanApproval")` but does not specify: (a) the JSON payload schema the event carries (action, approver_id, override_fields, timestamp), (b) how `src/api/hitl.py` raises the event to the correct orchestrator instance (Durable HTTP management API + instance ID lookup), or (c) how the orchestrator validates the payload post-event before transitioning to COMPLETE. Axel cannot implement the HITL API without this contract. Corrective action: add a HumanApproval event schema and delivery mechanism subsection to Section 2.1 HITL_GATE or Section 2.2. | high |
| 3 | DevOps Engineer | Consumption plan cold start contradicts NFR-001 — Section 3.1 specifies Consumption plan for Azure Functions. Python cold starts on Consumption plan are routinely 2–8 seconds; p95 latency includes cold-start invocations. This directly contradicts NFR-001 (<2s p95 end-to-end). Corrective action: either change to Elastic Premium / Always-On plan, or explicitly scope NFR-001 as a warm-path target and add a separate cold-start latency budget. | high |
| 4 | Security Architect | Prompt injection risk not addressed — Agents insert raw incident signal fields (description, title, signals) into LLM prompts. A malicious caller with valid APIM credentials could craft a payload to manipulate severity classification via prompt injection. STRIDE Tampering section only references Pydantic structural validation, which does not defend against content-level injection. Corrective action: add a prompt injection mitigation note to Section 5 (e.g., explicit system/user message separation in prompt construction, or document that HITL gate + confidence scoring is the primary defense). | medium |
| 5 | Senior Developer | LLM client injection lifecycle not specified — CDR-002 requires LLM clients to be injected; agent contracts show `llm_client: LLMClientProtocol` as a parameter. But the design does not state where `AzureOpenAIClient` is instantiated (per-invocation vs. module-level singleton in the Function App). Per-invocation creates overhead; module-level singleton requires thread-safety consideration. Corrective action: add a note to Section 2.2 or Section 8 specifying that `AzureOpenAIClient` is a module-level singleton, created at Function startup and injected into agent calls by the orchestrator. | medium |
| 6 | Senior Developer | Retry mechanism implementation ambiguity — Section 2.1 states "Retry: Once on failure, validation errors appended" but Durable Functions supports two retry patterns: in-Activity (Python catches + retries, preserving validation errors) vs. Durable RetryOptions on `call_activity()` (restarts entire Activity, no error carry-forward). The design implies in-Activity retry but does not state it, leaving Axel to guess. Corrective action: add a clarifying sentence per agent state specifying retry is implemented in-Activity so validation errors from attempt 1 are available for prompt augmentation on attempt 2. | medium |
| 7 | Database Administrator | Table Storage cross-entity transaction limitations not acknowledged — COMPLETE state assembles and writes agent_outputs + decision_traces. Table Storage does not support cross-partition atomic writes. A partial failure leaves the system in an inconsistent state with no rollback mechanism defined. Corrective action: specify write order and idempotency strategy in Section 2.1 COMPLETE (e.g., agent_outputs written per-agent during pipeline, decision_traces written last; both writes are idempotent by incident_id + agent_name to support safe retry). | medium |
| 8 | DevOps Engineer | baseline.json CI persistence mechanism not specified — Section 8 marks `eval/reports/` as gitignored but `baseline.json` must be compared against in CI for FR-053 regression detection. Without specifying how the baseline persists across CI runs (committed file, Azure Blob, release artifact), FR-053 cannot be implemented. Corrective action: specify the baseline persistence mechanism (e.g., baseline.json committed to git after each approved release, or stored in Azure Blob and retrieved by CI via Managed Identity). | medium |
| 9 | Security Architect | HITL polling endpoint rate limiting not specified — APIM throttling is defined for incident ingestion but not for the HITL status polling endpoint (polled every 3s per ADR-003). During a major outage with multiple concurrent P1 incidents, polling load could be significant. Corrective action: add a throttling policy for `GET /incidents/{id}/status` to the Section 3.1 APIM configuration note. | low |
| 10 | DevOps Engineer | CI/CD pipeline structure not defined — the design references CI gates (FR-050–FR-053) and evaluation pipeline integration but does not specify the CI system (Azure DevOps vs GitHub Actions), pipeline stages, or how `eval/run_eval.py` is invoked as a gate. Corrective action: add a CI/CD pipeline overview to Section 3 specifying the chosen system and stage sequence. | low |
| 11 | Database Administrator | No data retention policy for Table Storage tables — `incidents`, `agent_outputs`, `decision_traces`, and `evaluation_results` have no defined retention or purge policy. Blob Storage has a retention lock defined; Table Storage is left open-ended. Corrective action: add a retention note to Section 3.1 Table Storage row (e.g., evaluation_results retained 90 days, agent_outputs retained 30 days, incidents + decision_traces retained 1 year before archival to Blob). | low |

**Resolution:** addressed 2026-06-23 — all 11 findings resolved

### 2026-06-23 — design — Party Mode (Run 2)
**Perspectives:** Security Architect, Senior Developer, DevOps Engineer, Database Administrator

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Security Architect | Easy Auth App-level scope conflicts with APIM→ingestion — Easy Auth enabled on the Function App applies to ALL HTTP triggers on that app. APIM must pass an Azure AD token when calling the Ingestion Function or ingestion returns HTTP 401. Design does not specify that APIM uses Managed Identity to authenticate to the Function App, nor whether the Ingestion Function is exempted via IP restriction. A naive Easy Auth enablement silently breaks the ingestion path. Fix: specify in Section 3.1 APIM row or Section 3.2 that APIM uses its Managed Identity to acquire an Azure AD token for the Function App call, or that the Ingestion Function is IP-restricted to APIM outbound IPs with Easy Auth scoped to HITL endpoints only. | high |
| 2 | Senior Developer | `orchestration_instance_id` not governed by any schema — Section 2.1 HumanApproval contract states HITL API retrieves `orchestration_instance_id` from `IncidentRepository.get_incident(incident_id)`. This field is not in `incident.schema.json` (the canonical schema governing `IncidentRecord`). If Axel generates Pydantic models strictly from `incident.schema.json`, this field will be absent and cannot be persisted or retrieved. Fix: note in Section 2.3 or Section 4 FS-001 mapping that `orchestration_instance_id` is a system-assigned field written by the orchestrator after Durable Functions starts, stored as an additional column in the `incidents` Table Storage entity (not part of the inbound `incident.schema.json` payload schema). | medium |
| 3 | Senior Developer | `src/llm/` directory and `HITLActionEvent` model absent from Section 8 project structure — Fix 5 (Run 1) specified `src/llm/client.py` as the LLM singleton home; the HumanApproval contract specifies a `HITLActionEvent` Pydantic model. Neither appear in the Section 8 source tree. Axel will not know where to create these modules. Fix: add `src/llm/client.py` and `src/schemas/hitl.py` to the Section 8 project structure listing. | low |
| 4 | DevOps Engineer | No IaC reference for the 11-service Azure topology — Section 3.1 defines 11 Azure services including private endpoints, Managed Identity wiring, and APIM policies. The design has no reference to Bicep, Terraform, or ARM templates. Without IaC, provisioning is manual and non-reproducible across environments. Fix: add a note to Section 3 or Section 8 specifying the IaC approach (e.g., Bicep templates in `infrastructure/`), or explicitly defer to a Lina infra-review session. | medium |
| 5 | DevOps Engineer | EP1 Elastic Premium cost (~$288/month) not contextualised for a personal learning project — the constitution explicitly identifies this as a personal learning vehicle. EP1 is justified for NFR-001 compliance but the design does not acknowledge local dev uses Azure Functions Core Tools (zero cost, no cold start) or that Consumption plan is acceptable for early integration testing where NFR-001 is not being measured. Fix: add a note to the EP1 Section 3.1 row clarifying the cost context and when Consumption plan is acceptable. | low |
| 6 | Database Administrator | `agent_outputs` and `evaluation_results` Table Storage entity schemas not defined — Section 2.3 has schemas for all pipeline stages but no JSON schema governs the `agent_outputs` or `evaluation_results` entity structures. Axel cannot implement idempotent writes without knowing which fields to store. Fix: add entity structure specs to Section 3.1 Table Storage row: `agent_outputs` (PartitionKey: incident_id, RowKey: agent_name, fields: output_json, confidence, latency_ms, schema_valid, token_usage); `evaluation_results` (PartitionKey: run_id, RowKey: incident_id, fields: predicted_severity, actual_severity, match, score). | medium |
| 7 | Database Administrator | `incidents` table RowKey not specified — Azure Table Storage requires PartitionKey + RowKey for O(1) reads. The HITL API reads `orchestration_instance_id` via `IncidentRepository.get_incident(incident_id)`. RowKey is unspecified; without it, the lookup is a table scan. Fix: add RowKey definitions to Section 3.1 Table Storage row: `incidents` → RowKey: `"record"`; `agent_outputs` → RowKey: `agent_name`; `decision_traces` → RowKey: `"final"`; `evaluation_results` → RowKey: `incident_id`. | medium |
| 8 | Security Architect | `approver_id`/`approver_email` extraction method not specified — HumanApproval contract specifies these fields from "token claims" but does not state whether HITL API extracts them from the Easy Auth `X-MS-CLIENT-PRINCIPAL` header or from manual JWT decoding. These have different claim structures. Fix: specify in Section 2.1 HumanApproval Event Contract that identity claims are read from the Easy Auth-injected `X-MS-CLIENT-PRINCIPAL` header, not manual JWT parsing. | low |

**Resolution:** addressed 2026-06-23 — all 8 findings resolved

### 2026-06-23 — design — Party Mode (Run 3)
**Perspectives:** Security Architect, Senior Developer, DevOps Engineer, Database Administrator

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Security Architect | Section 3.2 states "All external callers enter via APIM — the Function endpoints are not directly exposed," but HITL endpoints bypass APIM and are reachable directly on the public internet (React browser calls Function App HTTPS endpoint directly). Easy Auth protects them, but the networking claim is factually incorrect and will mislead Axel about the security posture. Fix: correct Section 3.2 bullet to state APIM covers ingestion only; HITL endpoints are directly internet-exposed but protected by Easy Auth bearer token enforcement. | medium |
| 2 | Senior Developer | `evaluation_results` table uses PartitionKey = `run_id` — an eval-run-centric access pattern incompatible with the incident-centric `IncidentRepository` protocol (CDR-001). Querying results by `run_id` requires a method like `get_evaluation_results_by_run(run_id)` that is not on the `IncidentRepository` interface. Axel cannot implement the eval read path via `IncidentRepository` without extending the protocol. Fix: specify that `IncidentRepository` adds `write_evaluation_result()` / `get_evaluation_results_by_run(run_id)` methods, or document a separate `EvaluationRepository` protocol for the `evaluation_results` table. | medium |
| 3 | Database Administrator | `decision_traces` entity stores "full DecisionRecord as JSON." Azure Table Storage has a 1MB entity size limit. A DecisionRecord embedding all 4 agent output payloads inline risks hitting this limit for complex incidents, causing silent write failure with no defined fallback. Fix: clarify that `decision_traces.output_json` stores a summary DecisionRecord with agent output references (pointers to `agent_outputs` table by incident_id + agent_name) rather than full embedded agent outputs, or document that 1MB is not at risk given the actual schema surface. | medium |
| 4 | Security Architect | `src/api/hitl.py` raises the Durable external event via raw HTTP POST to the management API (`POST {durable_management_base_url}/instances/{instance_id}/raiseEvent/HumanApproval`). Within a Python Azure Function, the idiomatic pattern is `DurableOrchestrationClient.raise_event()` via binding — this avoids management API key management entirely. The design does not specify how the management API key is obtained or protected. Fix: update Section 2.1 HumanApproval contract to use `DurableOrchestrationClient.raise_event(instance_id, "HumanApproval", payload)` via Azure Functions binding. | low |
| 5 | Senior Developer | `src/orchestrator/ingest.py` is referenced in Section 4 Component Mapping (FS-001) but is absent from the Section 8 project source structure `src/orchestrator/` block. Axel references both sections when creating modules — they must agree. Fix: add `ingest.py` to the `src/orchestrator/` listing in Section 8. | low |
| 6 | DevOps Engineer | HITL polling endpoints (`GET /incidents/{id}/status`) bypass APIM and have no throttling policy specified. During a major outage with many concurrent P1 incidents, uncontrolled 3-second polling could stress the Function App. No `host.json` concurrency configuration is referenced. Fix: add a note in Section 3 or Section 6 referencing `host.json` throttling config for HITL endpoint concurrency, or document that Azure Functions defaults are acceptable for Phase 1 load. | low |
| 7 | DevOps Engineer | The APIM → Easy Auth → Managed Identity wiring (Fix 1 from Run 2) is architecturally complex: APIM MI must be assigned a role on the Function App's App Registration; Easy Auth must be configured with the correct Allowed Audience. If this is not captured in Bicep (deferred to Lina), a manual deployment will almost certainly misconfigure it. Fix: add a note in Section 3 flagging that Easy Auth + APIM MI wiring MUST appear in `infrastructure/` Bicep and is a deployment prerequisite for Lina's infra-review. | low |

**Resolution:** addressed 2026-06-23 — all 7 findings resolved

### 2026-06-24 — design — Party Mode (Run 4)
**Perspectives:** Security Architect, Senior Developer, DevOps Engineer, Database Administrator

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Security Architect | HITL RBAC role not defined — Section 5 STRIDE states "Azure AD RBAC enforces access to HITL API" but no Azure App Role (e.g., `IncidentResponder`) is defined on the Function App's App Registration. Easy Auth validates token presence only (any tenant user); without a role constraint, any authenticated Azure AD user in the tenant can approve or override P1 decisions. Fix: define an App Role on the Function App's App Registration and specify in Section 3.2 or Section 5 that HITL actions require the caller to hold that role. | medium |
| 2 | Senior Developer | `incident-signals` Event Hub has consumer group `triage-pipeline` but no consuming function defined — Section 3.1 defines consumer group `triage-pipeline` on the Event Hub, implying a consumer exists, but Section 1.2 defines only an HTTP Trigger for ingestion and Section 1.3 data flow shows only the HTTP path. If producers push to Event Hub, events are never consumed and incidents are silently dropped. Fix: add an Event Hub Trigger function to Section 1.2, or explicitly state in Section 3.1 that the consumer group is reserved for Phase 2 and all Phase 1 ingestion is HTTP-only via APIM. | medium |
| 3 | Security Architect | Non-blocking HITL timeout action undefined — blocking mode (Sev0) specifies "escalate level, re-enter PENDING_APPROVAL, emit HITL_Timeout_Escalation on 15-min timeout." Non-blocking mode specifies "timeout: 30 min" but no expiry action. A non-blocking P1 can sit in `pending_human_review` indefinitely with no defined resolution path. Fix: add timeout resolution to Section 2.1 HITL_GATE non-blocking mode (e.g., "On 30-min timeout: incident finalised using preliminary decision; emit HITL_Timeout_Escalation event"). | low |
| 4 | Senior Developer | CORS not specified for React SPA → Function App cross-origin calls — React SPA (Azure Web App domain) calls HITL endpoints on the Function App (different domain) directly. Without `Access-Control-Allow-Origin` headers on the Function App, browsers block these calls. No CORS configuration is mentioned anywhere in the design. Fix: add a CORS note to Section 3.2 or Section 3.1 Azure Functions row (e.g., `host.json` `cors.allowedOrigins` must include the Azure Web App origin). | low |
| 5 | Senior Developer | `override_fields` field requirements not constrained by action type — HumanApproval event contract defines `override_fields` with all fields nullable, but doesn't specify whether any field is required when `action = "override"`. A no-op override (all-null `override_fields`) would produce an audit record with no actual change. Fix: add a validation note specifying field requirements per action (e.g., `override` requires at least one non-null `override_fields` value; `approve`/`escalate` ignore `override_fields`). | low |
| 6 | DevOps Engineer | `maxConcurrentActivityFunctions` not specified — Section 6 specifies `maxOutstandingRequests: 200` and `maxConcurrentOrchestratorFunctions: 10` in `host.json`, but `maxConcurrentActivityFunctions` (governs parallel agent Activity invocations) is absent. Default is 10. For bursts of concurrent incidents, this may cause unexpected activity queuing. Fix: add `maxConcurrentActivityFunctions` to the Section 6 `host.json` note, confirming default 10 is acceptable for Phase 1 or specifying an alternative. | low |
| 7 | DevOps Engineer | React SPA build and deployment not addressed — Section 3.1 lists Azure Web App for the React SPA but specifies neither the build process (npm/webpack) nor the deployment method (GitHub Actions, `az webapp deploy`). Fix: add a one-line note to Section 3.1 Azure Web App row specifying the build and deployment approach. | low |
| 8 | Database Administrator | `agent_outputs` entity size not estimated — Run 3 fix 3 documented `decision_traces` entity size (<50KB). But `agent_outputs` stores the full serialised agent result JSON (e.g., DiagnosisAgent with 3–5 hypotheses and evidence arrays). No size estimate is provided. Fix: add a size estimate note to the `agent_outputs` entity schema description (e.g., "Estimated <100KB per entity — within 1MB limit"), mirroring the `decision_traces` note. | low |

**Resolution:** pending

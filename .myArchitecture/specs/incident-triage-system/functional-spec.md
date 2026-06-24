# Functional Specification: Incident Triage System — AI-Assisted Decision Intelligence Layer

**Date:** 2026-06-23
**Author:** Zoya (Product Manager)
**Status:** Draft
**Spec:** .myArchitecture/specs/incident-triage-system/
**Requirements:** requirements.md (approved)

---

## Overview

The Incident Triage System is an AI-assisted decision intelligence layer that eliminates manual, inconsistent first-pass triage by ingesting heterogeneous incident signals (logs, alerts, tickets, metrics) and automatically classifying severity, computing priority, diagnosing probable root causes, recommending remediation actions, and routing incidents to the correct team — all in under 2 seconds. The system replaces slow, error-prone on-call judgment during high-stress outage scenarios with structured, confidence-scored, fully auditable decisions.

The product delivers two primary surfaces: a real-time triage pipeline (the state machine) consumed programmatically by on-call tooling, and a HITL (Human-in-the-Loop) dashboard used by incident commanders and senior responders to review, approve, or override automated decisions on high-risk incidents. Human oversight is mandatory for P1 incidents, security incidents, and low-confidence decisions — never bypassed.

Every feature in this specification traces directly to an approved EARS requirement. The system does not execute remediation, does not send notifications to engineers (deferred to Phase 9), and does not replace human responders — it is a trustworthy, transparent first-pass decision engine.

---

## Feature Specifications

### FS-001: Incident Ingestion and Schema Validation

**Traces to:** FR-001, FR-002, FR-003, FR-004, FR-005
**Priority:** P0
**User Story:** As an SRE or platform engineer, I want all incoming incident signals to be validated against a canonical schema before processing so that the triage pipeline never operates on malformed or incomplete data.

**Behavior:**
The system accepts incident signals from four source types: log pipelines (`logs`), alerting platforms (`alerts`), ticketing systems (`ticket`), and monitoring tools (`monitoring`). Upon receipt, it immediately validates the payload against `incident.schema.json`. Valid payloads are normalised into a structured incident record and assigned a unique correlation ID (`incident_id`) that propagates unchanged through every downstream agent output and the final decision record. Rejected payloads receive a structured error response and are logged to the audit trail with the raw payload intact. The system also identifies and records the target environment (production, staging, development, QA, loadtest) and attaches all available structured signals (logs, metrics, traces, alerts) as typed signal objects on the incident record.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| incident_id | string | Non-null, unique | Yes |
| timestamp | ISO-8601 string | Valid datetime | Yes |
| source | enum | One of: logs, alerts, ticket, monitoring | Yes |
| service | string | Non-null | Yes |
| environment | enum | One of: production, staging, development, qa, loadtest | Yes |
| description | string | Non-null | Yes |
| signals | array | Each signal carries `type`; may be empty | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Normalised incident record | Payload passes schema validation | `incident.schema.json` conformant object |
| Structured error response | Any required field missing or invalid | Structured JSON with `validation_errors` array |
| Audit log entry | Validation failure | Raw payload + validation errors logged to audit trail |

**Edge Cases:**
- IF `signals` array is empty, the system STILL accepts the payload and proceeds with ingestion; downstream agents handle sparse signals gracefully per FS-004.
- IF `environment` indicates non-production (staging, development, QA, loadtest), the system tags the incident as non-production for downstream severity capping per FS-003.
- IF `description` exceeds 2000 characters or contains structured data (stack traces, JSON payloads), the Classification Agent extracts and summarises key signals per FS-005.

**Error States:**
- IF any required field (`incident_id`, `timestamp`, `source`, `service`, `environment`, `description`) is missing or fails type validation, the system rejects the payload with a structured error response and does NOT enter the triage pipeline.
- IF an unsupported `source` value is provided, the system rejects the payload as a schema validation failure.

---

### FS-002: Automated Severity, Urgency, and Category Classification

**Traces to:** FR-006, FR-007, FR-008, FR-009, FR-010, FR-059
**Priority:** P0
**User Story:** As an on-call engineer, I want the system to automatically assign a severity level, urgency level, and incident category so that I receive a structured first-pass triage decision within seconds rather than spending cognitive effort determining these myself during an outage.

**Behavior:**
The Classification Agent processes the normalised incident record and produces three classification dimensions simultaneously: severity (Sev0–Sev3), urgency (Critical/High/Medium/Low), and category (infra/app/network/security/data/unknown). Severity reflects service impact scope; urgency reflects rate of impact growth and time sensitivity — these are assessed independently. The agent uses environmental and contextual signals to resolve ambiguity rather than surface-level keyword matching (for example, a "critical CPU" alert on a dev cluster during a load test is classified Sev3, not Sev0). When conflicting signals exist, confidence is set to medium and both signals are recorded in the reasoning trace. Every classification output includes a confidence score in [0.0, 1.0] and a non-empty structured reasoning trace.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Normalised incident record | `incident.schema.json` object | Schema-validated | Yes |
| signals array | Typed signal objects | May be empty | No |
| environment tag | enum | Non-null from FS-001 | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Classification result | Successful agent execution | `classification.schema.json` conformant object |
| Severity (Sev0–Sev3) | Always | Enum value |
| Urgency (Critical/High/Medium/Low) | Always | Enum value |
| Category | Always | One of: infra, app, network, security, data, unknown |
| Confidence score | Always | Float in [0.0, 1.0] |
| Reasoning trace | Always | Non-empty array of strings, each referencing a specific signal |

**Edge Cases:**
- IF signal evidence is insufficient to determine category, the system assigns `unknown` — this is a valid, non-error outcome.
- IF the incident description contains both high-severity language AND low-severity contextual cues (e.g. "critical" on a staging environment), contextual signals take precedence and both cues are recorded in the reasoning trace.
- IF `signals` array is empty, the agent returns a best-effort classification with confidence below 0.7 and populates unknowns per FS-004.

**Error States:**
- IF the Classification Agent fails after one retry, the system applies fallback classification of Sev1 + High urgency, sets `low_confidence: true`, and triggers HITL per FS-011.
- IF the classification output fails schema validation after one retry, the system returns `triage_outcome: "validation_failure"` and triggers HITL per FS-011.

---

### FS-003: Non-Production Severity and Urgency Cap

**Traces to:** FR-012
**Priority:** P0
**User Story:** As a platform engineer, I want incidents from non-production environments to be automatically capped at Sev3/Low so that test or staging outages never escalate to HITL review or trigger SEV_ESCALATION unnecessarily.

**Behavior:**
When an incident is identified as originating from a non-production environment (dev, staging, QA, loadtest), the system overrides the Classification Agent's output: severity is capped at Sev3 and urgency is overridden to Low, regardless of signal intensity or the agent's computed values. This override is applied after classification and before priority computation. Escalation mode is set to `autonomous`, meaning no HITL is triggered. The environment override is explicitly recorded in the reasoning trace so that the override rationale is visible in post-incident audit.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| environment tag | enum | One of: staging, development, qa, loadtest | Yes |
| Classification output (pre-override) | `classification.schema.json` object | Schema-validated | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Overridden severity | Non-production incident | Always Sev3 |
| Overridden urgency | Non-production incident | Always Low |
| Escalation mode | Non-production incident | Always autonomous |
| Override reason in reasoning trace | Non-production incident | String entry in reasoning array |

**Edge Cases:**
- IF the Classification Agent computed Sev0 or Sev1 for a non-production incident (e.g. a full service outage in staging), the cap still applies — Sev3/Low/autonomous is always the result.
- IF urgency computed by the agent is already Low, the override is recorded in the reasoning trace but the effective value is unchanged.

**Error States:**
- No error states specific to this feature; the cap is a deterministic override and cannot fail independently.

---

### FS-004: Sparse and Missing Signal Handling

**Traces to:** FR-016, FR-060, FR-014, FR-015
**Priority:** P0
**User Story:** As an on-call engineer, I want the system to produce a structured triage result even when signal data is incomplete or absent so that I always receive actionable output rather than an error or empty response during an outage.

**Behavior:**
When the Classification or Diagnosis Agent receives an incident with an empty or sparse signals array, the system returns a best-effort structured output rather than failing. The `low_confidence` flag is set to true and the `unknowns` field is populated with a description of what information would improve the diagnosis. The agent NEVER fabricates metric values or log messages to fill gaps — unknowns are used instead. Every hypothesis in the diagnosis output must contain at least one piece of evidence drawn from actual signals; hypotheses with no signal-backed evidence are not returned.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Incident record with empty signals | `incident.schema.json` object | Schema-validated | Yes |
| signals | array | May be empty | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Best-effort classification | signals empty | `classification.schema.json` conformant, `low_confidence: true` |
| Best-effort diagnosis | signals empty | `diagnosis.schema.json` conformant, `low_confidence: true` |
| Unknowns | signals empty or sparse | Non-empty array describing missing signals |
| Confidence score | signals empty | Below 0.7 |

**Edge Cases:**
- IF a diagnosis hypothesis cannot be grounded in any actual signal from the incident, that hypothesis is suppressed entirely rather than returned with fabricated evidence.
- IF unknowns describe a cascading failure scope where multiple services are affected but the root trigger is unclear, the unknowns entry explicitly states this ambiguity.

**Error States:**
- IF even a best-effort output cannot be produced (both agent attempts fail), the system follows the agent fallback path per FS-011.

---

### FS-005: Long Incident Text Summarisation

**Traces to:** FR-064
**Priority:** P1
**User Story:** As an on-call engineer under Sev0 pressure, I want the system to extract and present key triage signals from verbose incident descriptions so that I can scan critical information at a glance rather than parsing multi-kilobyte stack traces.

**Behavior:**
When the Classification Agent processes an incident with a raw description exceeding 2000 characters, or containing structured data such as stack traces or JSON payloads, the agent extracts and summarises key triage signals into the `incident_summary` field. The summary uses structured markdown with three mandatory labelled sections in order: **Error Code** (the error code or "N/A"), **Service** (the primary affected service name), and **Primary Signal** (a one-sentence description of the most diagnostic signal). Additional sections such as **Affected Layer** or **Environment** may be appended. The reasoning trace references specific extracted signals rather than the full raw text; accuracy-critical information such as error codes, service names, and metric values is preserved in extraction.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| description | string | Length > 2000 chars or contains structured data | Yes |
| signals | array | Structured signal objects | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| incident_summary | description > 2000 chars or structured data detected | Structured markdown with mandatory sections |
| reasoning trace entries | Always | References extracted signals, not raw text |

**Edge Cases:**
- IF description is exactly 2000 characters, summarisation is not triggered; the threshold is strictly greater than 2000.
- IF extraction cannot identify an error code, the **Error Code** section is populated with "N/A" rather than omitted.
- Plain unstructured prose is never a valid `incident_summary` format regardless of description length.

**Error States:**
- IF summarisation fails, the agent continues classification using the raw description; the `incident_summary` field may be absent in that case but classification is not blocked.

---

### FS-006: Priority Computation from Severity × Urgency Matrix

**Traces to:** FR-030, FR-031, FR-033
**Priority:** P0
**User Story:** As an incident commander, I want priority to be computed deterministically by the system from severity and urgency so that HITL escalation decisions are consistent, predictable, and never left to agent interpretation.

**Behavior:**
Immediately after the CLASSIFY state completes (and before the Routing Agent is invoked), the orchestrator computes a P1–P4 priority value from the complete 16-cell severity × urgency matrix below. Priority is not an agent output — no individual agent produces or returns a priority field. The computed priority is passed to the Routing Agent as input and stored in the final decision record.

**Priority Matrix (deterministic, all 16 cells defined):**

| Severity \ Urgency | Critical | High | Medium | Low |
|--------------------|----------|------|--------|-----|
| **Sev0** | P1 | P1 | P1 | P1 |
| **Sev1** | P1 | P1 | P2 | P2 |
| **Sev2** | P2 | P2 | P3 | P3 |
| **Sev3** | P3 | P4 | P4 | P4 |

Design note: Sev3+Critical computes to P3. P3 non-security incidents with confidence >= 0.5 bypass HITL_GATE. This is intentional — Sev3 indicates minor impact; Critical urgency reflects fast growth rate but not current impact scope. If a Sev3+Critical incident is also security-categorised, FR-028 unconditionally triggers HITL.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| severity | enum | Sev0/Sev1/Sev2/Sev3 (post non-production cap if applicable) | Yes |
| urgency | enum | Critical/High/Medium/Low (post non-production cap if applicable) | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| priority | Always | P1/P2/P3/P4 — exactly one value, no ranges |

**Edge Cases:**
- IF non-production cap has been applied (FS-003), priority is computed from the capped severity (Sev3) and urgency (Low), resulting in P4.
- IF the Classification Agent fallback fires (FS-011), priority is computed from the fallback values (Sev1 + High = P1) before HITL_GATE evaluation.

**Error States:**
- Priority computation is a deterministic lookup; it cannot fail independently. If severity or urgency values are missing due to Classification Agent failure, the fallback path in FS-011 provides valid inputs.

---

### FS-007: Root Cause Diagnosis

**Traces to:** FR-013, FR-014, FR-015, FR-017, FR-018, FR-061
**Priority:** P0
**User Story:** As an on-call engineer, I want the system to identify probable root causes ranked by confidence so that I can immediately focus on the most likely cause rather than debugging blind during an outage.

**Behavior:**
The Diagnosis Agent processes the classification output and incident signals to generate a ranked list of root cause hypotheses. Hypotheses are ordered from highest to lowest confidence. The top-ranked hypothesis populates the `most_likely_cause` field. When an incident description references multiple downstream service failures, the agent classifies based on the originating failure (root trigger), not cascading symptoms. Downstream cascade effects are described in `unknowns` or as lower-confidence hypotheses rather than as the primary cause. The `affected_layer` field identifies the system layer (infrastructure/application/network/security/data/unknown) of the root trigger, supported by evidence from the highest-confidence hypothesis.

Every hypothesis must contain at least one piece of supporting evidence drawn from the incident signals — log messages, metric values, or alert names. The `unknowns` field is always present (may be empty) and describes what information would improve diagnosis confidence. The reasoning trace explicitly distinguishes root trigger signals from cascading-effect signals.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Classification output | `classification.schema.json` object | Schema-validated | Yes |
| incident signals | array | May be empty | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| hypotheses | Always | Array, ordered highest-to-lowest confidence, at least one entry |
| most_likely_cause | Always | Top-ranked hypothesis cause string |
| affected_layer | Always | One of: infrastructure, application, network, security, data, unknown |
| unknowns | Always | Array (may be empty) |
| confidence | Always | Float in [0.0, 1.0] |

**Edge Cases:**
- IF multiple downstream services are described as failing, the root trigger service is the primary cause; cascade effects appear in `unknowns` or as additional lower-confidence hypotheses.
- IF all signals point to cascading effects but no root trigger can be identified with confidence, the scope uncertainty is explicitly recorded in `unknowns`.

**Error States:**
- IF the Diagnosis Agent fails after one retry, the system records diagnosis as unavailable, continues to the Recommendation Agent with null diagnosis, and flags the result per FS-011.

---

### FS-008: Actionable Remediation Recommendations

**Traces to:** FR-019, FR-020, FR-021, FR-022, FR-023
**Priority:** P0
**User Story:** As an on-call engineer, I want the system to provide specific, priority-ordered remediation steps along with a relevant runbook reference so that I can take immediate action without needing to search for guidance during an outage.

**Behavior:**
The Recommendation Agent processes the diagnosis output and produces a list of immediate, actionable remediation steps grounded in the identified root cause. Each action is specific enough for an on-call engineer to execute without additional interpretation. Actions are assigned a priority level (high/medium/low) and the output array is ordered from highest to lowest priority. At least one action in the list is designated high priority. The `runbook_ref` field is always populated — a default runbook reference is used when no specific runbook can be matched to the incident category and affected layer. When a recent deployment or configuration change is identified as a probable root cause, the `rollback_option` field is populated with the specific rollback action.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Diagnosis output | `diagnosis.schema.json` object | Schema-validated | Yes |
| incident category | enum | From classification output | Yes |
| affected_layer | enum | From diagnosis output | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| recommended_actions | Always | Array, at least one action, priority-ordered high→low |
| rollback_option | Deployment regression in top hypothesis | Specific rollback action string |
| rollback_option | No deployment change implicated | null |
| runbook_ref | Always | Runbook identifier string (default if no specific match) |
| confidence | Always | Float in [0.0, 1.0] |

**Edge Cases:**
- IF diagnosis confidence is low or unknowns are high, recommendation confidence is proportionally reduced.
- IF diagnosis is unavailable (agent failure), the Recommendation Agent handles null diagnosis gracefully and returns a default runbook reference with `recommendations_unvalidated: true`.

**Error States:**
- IF the Recommendation Agent fails after one retry, the system returns a default runbook reference and flags recommendations as unvalidated; processing continues to the Routing Agent.

---

### FS-009: Incident Routing and Escalation Level Assignment

**Traces to:** FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, FR-062
**Priority:** P0
**User Story:** As a support operations team member, I want incidents automatically routed to the correct team with a deterministic escalation level so that the right people are engaged at the right severity without manual triage handoffs.

**Behavior:**
The Routing Agent assigns a target team, escalation level, and escalation mode to the incident. Team assignment uses an organisational service-to-team mapping based on the classification category and diagnosis affected layer. The escalation level is derived deterministically from the pre-computed priority:

| Priority | Escalation Level |
|----------|-----------------|
| P1 | SEV_ESCALATION |
| P2 | L2 |
| P3 | L1 |
| P4 | L1 |

No range expressions are permitted — every P-level maps to exactly one escalation level.

The escalation mode is derived from the severity × urgency combination using the following complete mapping:

| Severity \ Urgency | Critical | High | Medium | Low |
|--------------------|----------|------|--------|-----|
| **Sev0** | blocking | blocking | blocking | blocking |
| **Sev1** | non_blocking | non_blocking | degraded | degraded |
| **Sev2** | degraded | degraded | degraded | degraded |
| **Sev3** | autonomous | autonomous | autonomous | autonomous |

Non-production incidents always receive escalation mode `autonomous` regardless of severity or urgency. Security incidents (category = `security`) always route to security-ops team and trigger HITL regardless of severity, confidence, or routing table result. When an override rule fires (low-confidence or security), the orchestrator updates the `escalation_mode` in the decision record: `blocking` for Sev0, `non_blocking` for Sev1 and Sev2.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Pre-computed priority | P1/P2/P3/P4 | From orchestrator | Yes |
| classification output | `classification.schema.json` object | Schema-validated | Yes |
| diagnosis output | `diagnosis.schema.json` object | Schema-validated or null | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| target_team | Always | Team identifier string (never null) |
| escalation_level | Always | One of: SEV_ESCALATION, L2, L1 |
| escalation_mode | Always | One of: blocking, non_blocking, degraded, autonomous |
| routing_confidence | Always | One of: high, medium, low |
| routing_fallback | Fallback used | true |

**Edge Cases:**
- IF the service cannot be matched to a known team, the system routes to the default on-call team, sets `routing_fallback: true`, and sets `routing_confidence` to low.
- IF category = `security`, the routing override fires: target_team is always security-ops; infrastructure-ops is never assigned as primary; HITL is triggered unconditionally.
- IF a `degraded` mode incident is also subject to a HITL override rule (security or low-confidence), the HITL rule takes precedence and `escalation_mode` is updated to reflect actual execution mode.

**Error States:**
- IF the Routing Agent fails after one retry, the system routes to the default on-call team, sets `routing_fallback: true`, and flags routing as fallback. The `Triage_Decision_Completed` notification event is still emitted with `routing_fallback: true`.

---

### FS-010: HITL Gate — Trigger Rules and Escalation Mode Determination

**Traces to:** FR-040, FR-031, FR-032
**Priority:** P0
**User Story:** As an incident commander, I want HITL to trigger automatically for high-risk incidents so that a human always reviews and approves the most consequential triage decisions before they are acted upon.

**Behavior:**
The orchestrator evaluates the HITL_GATE state using three trigger rules applied in order. If any rule fires, `hitl_required: true` is set on the decision record:

1. **P1 rule (unconditional):** All P1 incidents trigger HITL regardless of confidence, category, or other factors.
2. **Low-confidence P2 rule:** P2 incidents with classification confidence < 0.5 trigger HITL.
3. **Security rule (unconditional):** Incidents with category = `security` trigger HITL regardless of priority or confidence.

P3 and P4 non-security incidents with confidence >= 0.5 bypass HITL_GATE entirely and proceed directly to COMPLETE.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| priority | P1/P2/P3/P4 | Computed by orchestrator | Yes |
| confidence | float | In [0.0, 1.0] | Yes |
| category | enum | From classification output | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| hitl_required | Always | Boolean |
| Proceeds to HITL_GATE | hitl_required = true | State machine transition |
| Proceeds to COMPLETE | hitl_required = false | State machine transition |

**Edge Cases:**
- IF a Sev3+Critical incident (P3) is security-categorised, the security rule fires and HITL is triggered despite the P3 priority.
- IF the Classification Agent fallback applied Sev1+High (P1), HITL is triggered via the P1 rule unconditionally.

**Error States:**
- No error states; HITL evaluation is a deterministic rule check on validated decision fields.

---

### FS-011: HITL Blocking and Non-Blocking Modes

**Traces to:** FR-041, FR-042, FR-043, FR-044, FR-045, FR-046
**Priority:** P0
**User Story:** As an incident commander, I want Sev0 decisions to pause and wait for my approval while Sev1 decisions proceed with a preliminary result so that I can maintain full control over the most critical incidents without adding unnecessary delay to lower-severity reviews.

**Behavior:**
HITL operates in two execution modes depending on severity:

**Blocking mode (Sev0):** The Durable Function pauses at HITL_GATE and holds state durably. No final decision is returned to the caller until a human responder takes an action (approve, override, or escalate). If no action is received within 15 minutes (configurable via `HITL_TIMEOUT_SEV0_MINUTES`), the system escalates to the next escalation level, emits a `HITL_Timeout_Escalation` notification event, and re-enters PENDING_APPROVAL with the updated escalation level.

**Non-blocking mode (Sev1, and Sev2/security-override incidents):** A preliminary decision is returned to the caller immediately with `triage_outcome: "pending_human_review"`. Human review proceeds in parallel. If no human action is received within 30 minutes (configurable via `HITL_TIMEOUT_SEV1_MINUTES` or `HITL_TIMEOUT_SECURITY_MINUTES` for security-triggered HITL), the system escalates similarly to blocking timeout behaviour. A human override ALWAYS supersedes any action taken on the preliminary decision — if a downstream consumer acted on the preliminary before the override arrived, the override is recorded with `supersedes_preliminary: true` and the final decision record reflects the human-approved values. The preliminary decision is marked as `superseded` and a correction event is emitted on the notification bus.

**Human actions during PENDING_APPROVAL:**
- **Approve:** Advances the incident to COMPLETE with the system's decision unchanged. `triage_outcome: "completed"`.
- **Override:** Replaces one or more of the bounded overridable fields: `severity`, `urgency`, `category`, `target_team`, `escalation_level`, `escalation_mode`. Fields such as `incident_id`, `timestamp`, and schema-structural fields are immutable. When `severity` or `urgency` is overridden, the orchestrator recomputes priority per the FR-030 matrix using new values and re-evaluates HITL requirements per FR-040; all recomputed fields are applied before advancing.
- **Escalate:** Increases escalation level and re-enters the ROUTE state with updated parameters.

Approve and escalate actions for P1 incidents require explicit confirmation (secondary dialog or typed acknowledgement) before submission to prevent accidental irreversible actions under pressure. The confirmation dialog implements `role="dialog"`, `aria-modal="true"`, and a logical focus trap (WCAG 2.1 SC 4.1.2). When the dialog is dismissed, focus returns to the triggering action button (WCAG 2.4.3).

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| escalation_mode | enum | blocking or non_blocking | Yes |
| Authorised responder identity | JWT / Azure AD token | Authenticated | Yes |
| Human action | enum | approve, override, escalate | Yes (when action taken) |
| Override fields | JSON object | Bounded to overridable set | No |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Preliminary decision | Non-blocking mode | `decision.schema.json` with `triage_outcome: "pending_human_review"` |
| Final decision | Human approves | `decision.schema.json` with `triage_outcome: "completed"` |
| Audit trail entry | Any human action | Includes `incident_id`, `field_overridden`, `original_value`, `new_value`, `overridden_by`, `overridden_at`; for severity/urgency overrides also includes `recomputed_priority`, `previous_priority`, `hitl_requirement_changed` |
| Correction event | Preliminary decision superseded | Notification bus event with `incident_id`, changed fields, `superseded_at` |
| Timeout escalation | Timeout elapses without action | Updated escalation level + `HITL_Timeout_Escalation` notification event |

**Edge Cases:**
- IF a human override changes `severity` or `urgency`, the orchestrator recomputes priority and re-evaluates HITL — the incident may re-enter HITL_GATE at a different mode.
- IF the timeout elapses, the incident does NOT automatically advance to COMPLETE; it remains in PENDING_APPROVAL with the new escalation level until an explicit human action is received.
- IF a `degraded` mode incident is subject to a security or low-confidence HITL override, the override takes precedence and the incident enters HITL_GATE in non_blocking mode (Sev1/Sev2) or blocking mode (Sev0).

**Error States:**
- IF human approval is not received within the configured timeout and the next escalation level is already SEV_ESCALATION, the system logs the timeout event and continues waiting (no further automatic escalation).

---

### FS-012: Degraded Mode — Automatic Result Without HITL

**Traces to:** FR-067, FR-026
**Priority:** P1
**User Story:** As a support operations team member, I want Sev2 incidents to receive a full automated triage result without requiring human review so that routine partial-degradation incidents are routed and actioned quickly without burdening the HITL queue.

**Behavior:**
When the Routing Agent assigns escalation mode `degraded` (all Sev2 production incidents), the incident enters HITL_GATE per the mandatory state sequence but evaluates to no-HITL and immediately passes through. The full triage result — including classification, diagnosis, recommendation, and routing outputs — is assembled and returned to the caller. The decision record sets `triage_outcome: "degraded_result"` to allow downstream callers to distinguish this from a fully reviewed outcome. The system emits a `degraded_mode_activated` structured event to the notification bus (`notification-events` topic on Azure Event Hub) alongside the `Triage_Decision_Completed` event. If a `degraded` incident is also subject to a HITL override rule (security category or low-confidence), the HITL rule takes precedence and the `degraded_mode_activated` event is NOT emitted.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| escalation_mode | enum | degraded | Yes |
| Full triage outputs | All agent outputs | Schema-validated | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Full triage result | Always in degraded mode | `decision.schema.json` with `triage_outcome: "degraded_result"` |
| degraded_mode_activated event | Always in degraded mode (no HITL override) | Contains: `incident_id`, `priority`, `severity`, `urgency`, `target_team`, `escalation_level`, `timestamp` |
| Triage_Decision_Completed event | Always | Per FR-066 payload |

**Edge Cases:**
- IF a Sev2 security incident reaches the Routing Agent, the security routing override fires (FR-028) and escalation mode is updated to `non_blocking` before HITL evaluation; the incident does NOT follow degraded mode.
- IF a Sev2 incident has classification confidence < 0.5, the low-confidence HITL rule fires; degraded mode is overridden; `degraded_mode_activated` is NOT emitted.

**Error States:**
- No error states unique to degraded mode; the passing-through of HITL_GATE is deterministic once escalation_mode = `degraded` and no override rule fires.

---

### FS-013: State Machine Orchestration and Agent Pipeline

**Traces to:** FR-033, FR-034, FR-035, FR-036, FR-037, FR-038, FR-039
**Priority:** P0
**User Story:** As a platform engineer, I want the triage pipeline to execute in a strict, validated sequence with automatic retry on failure so that the system never returns partial or unvalidated results to callers.

**Behavior:**
The orchestrator (`runtime_handle_incident()`) executes the fixed state sequence: INGEST → CLASSIFY → [PRIORITY_COMPUTE] → DIAGNOSE → RECOMMEND → ROUTE → HITL_GATE → COMPLETE. No state is skipped in normal processing flow. Agents are stateless — they accept structured input and return structured output without calling other agents. All state transition logic resides in the orchestrator.

At every state transition, the orchestrator validates the departing state's output against its schema before invoking the next state. If validation fails, exactly one retry is attempted. For schema validation failures, the retry prompt includes the specific validation errors from the first attempt. If the retry also fails, the defined fallback path for that agent is executed. All state transitions are logged with source state, destination state, `incident_id`, agent name, and UTC timestamp to Cosmos DB `decision_traces`.

Specific fallback behaviours:
- Classification failure after retry: Sev1 + High default, `low_confidence: true`, HITL triggered (P1 from fallback).
- Diagnosis failure after retry: Classification result returned only; diagnosis flagged unavailable; Recommendation Agent handles null diagnosis gracefully.
- Recommendation failure after retry: Default runbook reference returned; recommendations flagged unvalidated.
- Routing failure after retry: Default on-call team assigned; `routing_fallback: true`; `Triage_Decision_Completed` event emitted with `routing_fallback: true`.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Incident record | `incident.schema.json` object | Schema-validated | Yes |
| Each agent output | Per-agent schema | Schema-validated before next state | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| State transition log entry | Every transition | `incident_id`, source state, target state, timestamp, agent name |
| Final decision record | COMPLETE state reached | `decision.schema.json` stored in Cosmos DB |

**Edge Cases:**
- IF a retry succeeds, processing continues normally with no record of the initial failure (other than the retry log entry).
- IF all four agents fail after retries simultaneously (pathological case), each fallback path fires independently; the final decision contains best-available partial outputs with appropriate flags.

**Error States:**
- IF any agent returns output failing schema validation after both attempts, the orchestrator executes the defined fallback path for that agent — no raw LLM output is ever returned to any caller.

---

### FS-014: Evaluation Pipeline and CI Quality Gates

**Traces to:** FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053
**Priority:** P1
**User Story:** As an engineering leader, I want an automated evaluation pipeline that gates deployments on accuracy and schema compliance so that regressions in triage quality are caught before they reach production.

**Behavior:**
The system maintains a synthetic incident dataset of at least 100 labelled incidents with ground truth, covering all four severity levels (Sev0–Sev3), all six categories, and the edge cases defined in quirks.md. Each incident has a corresponding `ground_truth.schema.json` record with `expected_severity`, `expected_urgency`, `expected_root_cause`, and `expected_routing_team`. The dataset includes noise: missing signals, conflicting signals, and ambiguous descriptions.

The evaluation pipeline executes the full CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE chain against every incident in the dataset. Per-agent accuracy scores are computed using the defined scoring rules. Three CI gates block deployment if violated:
- Severity classification accuracy < 85% (exits pipeline with non-zero status, lists failing incidents).
- Root cause diagnosis accuracy < 70%.
- Any schema validation failure (count > 0).

After each approved release, a baseline evaluation report is stored. Subsequent pipeline runs compute the delta against baseline; any per-agent score decrease greater than 0.05 (5 percentage points, configurable via `EVAL_REGRESSION_THRESHOLD`) is reported as a regression and blocks deployment when combined with CI gate threshold violations.

**Scoring rules:**

| Agent | Full score | Partial score | No score |
|---|---|---|---|
| Classification | Exact severity match = 1.0 | 0.5 | Incorrect = 0.0 |
| Diagnosis | Exact root cause = 1.0; semantically equivalent = 0.7 | Partial = 0.4 | Incorrect = 0.0 |
| Recommendation | Correct resolution type = 1.0 | Partially useful = 0.5 | Irrelevant = 0.0 |
| Routing | Exact team + level match = 1.0 | Correct team, wrong level = 0.5 | Incorrect = 0.0 |

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Synthetic dataset | >= 100 labelled incidents | Ground truth per incident | Yes |
| Baseline evaluation report | JSON report | Stored after approved release | Yes (for regression check) |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Per-agent accuracy scores | Every pipeline run | Numerical scores in `eval/reports/` |
| CI gate pass/fail | Every pipeline run | Exit code 0 (pass) or non-zero (fail) |
| Regression report | Score delta > 0.05 | Delta against baseline per agent |
| Failing incident list | Gate failure | Listed in CI output |

**Edge Cases:**
- IF `EVAL_REGRESSION_THRESHOLD` is not set in environment, the default of 0.05 applies.
- The evaluation pipeline must run locally against the synthetic dataset without requiring live Azure services (NFR-014).

**Error States:**
- IF the evaluation pipeline encounters an unhandled exception during processing, it exits with non-zero status; the specific incident causing the exception is logged.

---

### FS-015: Full Observability — Decision Traces and Agent Logging

**Traces to:** FR-054, FR-055, FR-056, FR-057, FR-058
**Priority:** P0
**User Story:** As a platform engineer or incident commander, I want every triage decision to be fully traceable from raw input to final decision so that post-incident review and debugging are always possible without gaps.

**Behavior:**
Every time an incident completes the triage pipeline, the system produces a full decision trace log in Cosmos DB `decision_traces`, capturing all agent inputs, outputs, confidence scores, and state transitions. The trace is linked via `incident_id`. Confidence scores from each agent are recorded in pipeline sequence, enabling confidence evolution analysis. Every agent execution also produces a structured log entry with five required fields: `incident_id`, `agent_name`, `confidence`, `latency_ms`, and `token_usage`, ingested to Azure Application Insights.

When a schema validation failure occurs, the failure is logged with the raw LLM output (truncated if > 10KB), validation errors, and `incident_id` before any retry is attempted. Every state transition (including fallback transitions) produces a log entry in Cosmos DB `decision_traces`, queryable by `incident_id` for post-incident review.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| incident_id | string | Non-null | Yes |
| Agent execution results | Per-agent outputs | Schema-validated | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Full decision trace | Every completed incident | Stored in Cosmos DB `decision_traces` |
| Per-agent log entry | Every agent execution | `incident_id`, `agent_name`, `confidence`, `latency_ms`, `token_usage` in Application Insights |
| Schema failure log | Validation failure | Raw LLM output, validation errors, `incident_id` |
| State transition log | Every transition | Source state, destination state, `incident_id`, UTC timestamp |

**Edge Cases:**
- IF an agent execution is retried, both the initial failure log and the retry result are captured separately in the trace.
- Confidence evolution is tracked across all four agents in pipeline order; partial traces (where an agent failed) capture the available confidence scores with null entries for unavailable agents.

**Error States:**
- IF Cosmos DB write fails for a trace entry, the system logs the write failure to Application Insights and continues processing; trace gaps are reported to operators but do not block incident completion.

---

### FS-016: Notification Event Bus

**Traces to:** FR-066, FR-039, FR-042, FR-067
**Priority:** P1
**User Story:** As a platform engineer, I want the system to emit structured notification events to the event bus for all significant triage decisions and HITL lifecycle events so that downstream consumers and operators have a reliable, observable event stream without requiring polling.

**Behavior:**
The system emits five types of structured notification events to Azure Event Hub on the `notification-events` topic. Delivery to on-call engineers (SMS, PagerDuty, email, Teams/Slack) is explicitly out of scope for this phase and deferred to Phase 9+. All events are observable in the audit trail and queryable by `incident_id`.

**Event types:**

1. **Triage_Decision_Completed** — emitted when an incident reaches COMPLETE state. Payload: `incident_id`, `priority`, `target_team`, `escalation_level`, `triage_outcome`, `timestamp`. When fallback routing was applied: also includes `routing_fallback: true`.

2. **HITL_Review_Required** — emitted when HITL_GATE is entered. Payload: `incident_id`, `priority`, `escalation_level`, `hitl_mode` (blocking/non_blocking), `dashboard_url` (constructed as `{DASHBOARD_BASE_URL}/incidents/{incident_id}`; `DASHBOARD_BASE_URL` is environment-configurable).

3. **HITL_Timeout_Escalation** — emitted on HITL timeout. Payload: `incident_id`, `timeout_elapsed_seconds`, `new_escalation_level`.

4. **Correction event (preliminary superseded)** — emitted when a Sev1 preliminary decision is superseded by a human override. Payload: `incident_id`, changed fields (only fields changed by the override), `superseded_at` timestamp. (Defined in FR-042, indexed here as a notification bus event.)

5. **degraded_mode_activated** — emitted when an incident completes via degraded mode (and no HITL override rule fires). Payload: `incident_id`, `priority`, `severity`, `urgency`, `target_team`, `escalation_level`, `timestamp`. (Defined in FR-067, indexed here as a notification bus event.)

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| incident_id | string | Non-null | Yes |
| Event trigger condition | State machine transition | One of the five defined triggers | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Structured event | Each of five trigger conditions | Published to Azure Event Hub `notification-events` topic |
| Audit trail entry | Each event emitted | Queryable by `incident_id` |

**Edge Cases:**
- IF routing fallback was applied (FS-009), `routing_fallback: true` is included in the `Triage_Decision_Completed` event payload.
- IF a `degraded` incident triggers a HITL override (security or low-confidence), the `degraded_mode_activated` event is NOT emitted — only HITL events apply.
- Events 4 and 5 are defined in their primary FRs (FR-042 and FR-067 respectively); FR-066 serves as the complete index of all five notification bus event types.

**Error States:**
- IF Event Hub publish fails, the failure is logged to Application Insights and the audit trail; the triage pipeline is not blocked by notification event failures.

---

### FS-017: HITL Dashboard — Incident Review Interface

**Traces to:** FR-065, NFR-015, FR-043
**Priority:** P0
**User Story:** As an incident commander or senior responder, I want a fully accessible dashboard that presents complete triage context for every pending incident so that I can make informed approve/override/escalate decisions quickly and confidently under pressure.

**Behavior:**
The HITL dashboard displays all mandatory information before any action button is rendered. All mandatory fields must be rendered and interactive within 3 seconds of HITL_GATE entry, for both blocking (Sev0) and non-blocking (Sev1) HITL modes. Fields unavailable due to agent failure are shown with a clearly labelled "Unavailable" indicator — never hidden or left blank.

**Mandatory display content per incident:**
- **Classification output:** severity, urgency, category, classification confidence score
- **Diagnosis output:** most likely root cause, affected layer, top hypotheses (up to 3), diagnosis confidence score
- **Recommendation output:** recommended actions (priority-ordered), rollback option (if applicable), runbook reference, recommendation confidence score
- **Routing assignment:** target team, escalation level, escalation mode, routing confidence
- **Reasoning traces:** classification reasoning, diagnosis reasoning, recommendation reasoning — each in a collapsible/scrollable section with `aria-expanded` and `aria-controls` attributes (WCAG 2.1 SC 4.1.2)
- **Incident metadata:** incident ID, source, service, environment, timestamp

**Confidence score display:** Displayed with a categorical label alongside the raw float value:
- `< 0.5` = **Low**
- `[0.5, 0.79]` = **Medium**
- `>= 0.8` = **High**

Confidence scores in the range `[0.5, 0.7)` are displayed with a distinct visual indicator (amber warning icon or "⚠" suffix) alongside the "Medium" label to signal that the score is below the 0.7 signal-quality threshold (FR-009), even though it exceeds the 0.5 HITL escalation threshold.

**WCAG 2.1 Level AA compliance (NFR-015):**
- All interactive controls operable via keyboard navigation without mouse.
- Minimum colour contrast ratios: 4.5:1 for normal text, 3:1 for large text and UI components.
- All non-text content has screen reader text alternatives.
- Compatible with NVDA, JAWS (Windows), VoiceOver (macOS), TalkBack (Android), VoiceOver (iOS).
- Focus order follows logical incident review flow; mobile screen reader support ensures on-call engineers can take HITL actions from mobile devices.
- Automated axe-core accessibility scan on every pull request modifying the HITL dashboard; zero critical or serious violations is a required pass criterion and blocks PR merge.

**Inputs:**

| Field | Type | Validation | Required |
|---|---|---|---|
| Incident in PENDING_APPROVAL state | Decision record | Schema-validated | Yes |
| All agent outputs | Per-agent schemas | Schema-validated | Yes |
| Responder identity | Azure AD token | Authenticated + authorised | Yes |

**Outputs:**

| Output | Condition | Format |
|---|---|---|
| Rendered incident review page | PENDING_APPROVAL state | All mandatory fields displayed |
| Action buttons (approve/override/escalate) | All mandatory fields loaded | Rendered and interactive |
| P1 confirmation dialog | Approve or escalate action on P1 incident | role="dialog", aria-modal="true", focus trap, focus return on dismiss |

**Edge Cases:**
- IF an agent output is unavailable (agent failure), the corresponding section is shown with "Unavailable" label; action buttons are still rendered once all sections (available or unavailable) are present.
- IF all mandatory fields are not loaded within 3 seconds, the dashboard indicates a loading error state and allows the responder to retry.

**Error States:**
- IF the responder is unauthenticated, the dashboard rejects access; HITL actions require authenticated and authorised identities.

---

## User Journey Flows

### Journey 1: P1 Incident — Full Blocking HITL Flow (Sev0 Production Outage)

**Traces to:** FR-001, FR-006, FR-030, FR-033, FR-040, FR-041, FR-043, FR-044, FR-045, FR-054, FR-065, FR-066
**Persona:** On-Call SRE (Sev0 responder) + Incident Commander (HITL approver)
**Trigger:** A production service goes completely offline; an alert fires and is ingested via the `alerts` source.
**Goal:** Triage the outage, assign it to the right team at SEV_ESCALATION, and obtain human approval before finalising the decision.

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | Monitoring Platform | Sends alert payload to ingestion endpoint | Validates payload against `incident.schema.json`; assigns `incident_id`; normalises record | FR-001, FR-005 |
| 2 | System | Enters CLASSIFY state | Classification Agent produces Sev0, Critical urgency, category = infra, confidence = 0.85, reasoning trace | FR-006, FR-007, FR-009, FR-010 |
| 3 | System | Computes priority | Orchestrator derives P1 from Sev0 × Critical matrix cell | FR-030 |
| 4 | System | Enters DIAGNOSE state | Diagnosis Agent produces ranked hypotheses; most_likely_cause = "primary database replica failure"; affected_layer = infrastructure | FR-013, FR-017 |
| 5 | System | Enters RECOMMEND state | Recommendation Agent produces high-priority action: "Trigger database failover to secondary replica"; rollback_option = null; runbook_ref = "RB-DB-FAILOVER-001" | FR-019, FR-020, FR-022 |
| 6 | System | Enters ROUTE state | Routing Agent assigns target_team = database-ops, escalation_level = SEV_ESCALATION, escalation_mode = blocking | FR-024, FR-025, FR-026 |
| 7 | System | Enters HITL_GATE — P1 rule fires | hitl_required = true; Durable Function pauses; HITL_Review_Required event emitted to notification bus with dashboard_url | FR-032, FR-040, FR-066 |
| 8 | Incident Commander | Opens HITL dashboard via dashboard_url | All mandatory fields rendered within 3 seconds: classification, diagnosis, recommendation, routing, reasoning traces, metadata | FR-065 |
| 9 | Incident Commander | Reviews triage decision, selects "Approve" | P1 confirmation dialog appears (role="dialog", aria-modal, focus trap) | FR-043 |
| 10 | Incident Commander | Confirms approval in dialog; focus returns to Approve button | Orchestrator resumes; final decision assembled; triage_outcome = "completed"; decision persisted to Cosmos DB | FR-043, FR-045 |
| 11 | System | Emits Triage_Decision_Completed event | Event published to notification-events topic with incident_id, P1, database-ops, SEV_ESCALATION, completed, timestamp | FR-066 |
| 12 | System | Writes full decision trace | All agent inputs/outputs, confidence scores, state transitions, HITL outcome stored in Cosmos DB decision_traces | FR-054 |

**Happy Path Outcome:** Sev0 production outage triaged to database-ops at SEV_ESCALATION within 2 seconds of pipeline execution (excluding HITL wait). Full decision trace available for post-mortem.

**Alternative Paths:**
- IF the Incident Commander overrides target_team (e.g. to platform-ops), the orchestrator recomputes no priority change (severity/urgency unchanged), records the override in the immutable audit trail, and advances to COMPLETE. (FR-043, FR-044)
- IF the Incident Commander selects "Escalate", the escalation level is increased and the ROUTE state is re-entered with updated parameters. (FR-043)

**Error Paths:**
- IF the Classification Agent fails twice, the system applies Sev1+High fallback (still P1), triggers HITL with `low_confidence: true`, and the Incident Commander sees the fallback classification on the dashboard with a "Fallback Applied" indicator. (FR-038, FR-065)
- IF the 15-minute blocking timeout elapses, the system escalates to next level and emits `HITL_Timeout_Escalation` event; the incident stays in PENDING_APPROVAL. (FR-046, FR-066)

---

### Journey 2: Security Incident — Override Routing to Security-Ops Regardless of Severity

**Traces to:** FR-008, FR-028, FR-040, FR-062, FR-065, FR-066
**Persona:** On-Call SRE + Security Operations Responder
**Trigger:** A ticket event is ingested describing unauthorised API access with credential exposure indicators.
**Goal:** Ensure the incident routes unconditionally to security-ops and enters HITL regardless of the automated severity classification.

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | Ticketing System | Sends ticket payload via `ticket` source | Validated; `incident_id` assigned; environment = production | FR-001, FR-002 |
| 2 | System | Enters CLASSIFY state | Classification Agent assigns severity = Sev2 (no confirmed service outage), urgency = High, category = security, confidence = 0.78 | FR-006, FR-008 |
| 3 | System | Computes priority | Sev2 × High = P2 | FR-030 |
| 4 | System | Enters DIAGNOSE state | Diagnosis produces: most_likely_cause = "credential exposure via compromised API key"; affected_layer = security | FR-013, FR-017 |
| 5 | System | Enters RECOMMEND state | Actions: "Rotate compromised API key immediately", "Audit access logs for anomalous requests", "Notify security team"; runbook_ref = "RB-SEC-CRED-EXPOSURE-001" | FR-019, FR-022 |
| 6 | System | Enters ROUTE state | Security routing override fires: target_team = security-ops; infrastructure-ops is NOT assigned; escalation_level = L2 (from P2); escalation_mode updated from degraded to non_blocking (Sev2 security override) | FR-028, FR-026, FR-062 |
| 7 | System | Enters HITL_GATE — security rule fires | hitl_required = true; non-blocking mode; preliminary decision returned to caller with triage_outcome = "pending_human_review"; HITL_Review_Required event emitted | FR-040, FR-066 |
| 8 | Security Responder | Opens HITL dashboard | All mandatory fields rendered; routing shows security-ops + security routing override recorded in routing reasoning trace | FR-065 |
| 9 | Security Responder | Reviews; selects "Approve" (P2, no confirmation dialog required) | Orchestrator advances to COMPLETE; triage_outcome = "completed"; full decision trace written | FR-043, FR-045 |

**Happy Path Outcome:** Sev2 security incident routed to security-ops with L2 escalation; HITL completed by security responder; security routing override clearly visible in audit trail and dashboard reasoning trace.

**Alternative Paths:**
- IF the security responder overrides severity to Sev0 (e.g. breach confirmed), the orchestrator recomputes priority to P1, re-evaluates HITL (P1 rule fires), and mode updates to blocking. The audit trail records `recomputed_priority: P1`, `previous_priority: P2`, `hitl_requirement_changed: true`. (FR-043, FR-044)

**Error Paths:**
- IF no security responder approves within 30 minutes (`HITL_TIMEOUT_SECURITY_MINUTES`), the system escalates and emits `HITL_Timeout_Escalation`. (FR-046)

---

### Journey 3: Autonomous P4 Incident — Non-Production Environment, No HITL

**Traces to:** FR-003, FR-012, FR-030, FR-040, FR-066, FR-067
**Persona:** Development Team (automated; no human in loop)
**Trigger:** A monitoring alert fires for a staging environment memory spike during a load test.
**Goal:** Triage the incident autonomously without human review since it is non-production.

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | Monitoring Platform | Sends payload; environment = staging | Validated; tagged as non-production | FR-001, FR-003 |
| 2 | System | Enters CLASSIFY state | Classification Agent computes severity = Sev0 (from signal: "critical memory exhaustion"), urgency = Critical | FR-006, FR-059 |
| 3 | System | Applies non-production cap | Severity overridden to Sev3; urgency overridden to Low; escalation_mode = autonomous; override recorded in reasoning trace | FR-012 |
| 4 | System | Computes priority | Sev3 × Low = P4 | FR-030 |
| 5 | System | Enters DIAGNOSE, RECOMMEND, ROUTE states | Full pipeline executes; target_team = dev-team; escalation_level = L1; escalation_mode = autonomous | FR-033 |
| 6 | System | Enters HITL_GATE | hitl_required = false (P4 non-security, confidence >= 0.5, autonomous mode); passes through immediately | FR-040 |
| 7 | System | Reaches COMPLETE | triage_outcome = "completed"; Triage_Decision_Completed event emitted; full decision trace written | FR-045, FR-066 |

**Happy Path Outcome:** Staging memory spike triaged to L1 autonomously in under 2 seconds; no HITL queue entry created; development team receives routing decision.

---

### Journey 4: Low-Confidence Incident — Sparse Signals Trigger HITL Review

**Traces to:** FR-009, FR-011, FR-016, FR-060, FR-040, FR-065
**Persona:** On-Call Engineer (L2)
**Trigger:** A log-sourced incident arrives with empty signals array and a vague description.
**Goal:** Ensure the system produces a best-effort triage result and escalates to HITL due to low confidence.

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | Log Pipeline | Sends payload with `signals: []` | Validated; normalised; no signals attached | FR-001, FR-004 |
| 2 | System | Enters CLASSIFY state | Classification Agent returns Sev2, Medium urgency, category = unknown, confidence = 0.42, `low_confidence: true`; unknowns populated | FR-009, FR-060 |
| 3 | System | Computes priority | Sev2 × Medium = P3 | FR-030 |
| 4 | System | Enters DIAGNOSE state | Sparse signal diagnosis: best-effort hypothesis with no fabricated metrics; unknowns list specific missing signals | FR-016 |
| 5 | System | Enters RECOMMEND, ROUTE states | Default runbook assigned; target_team = default on-call; L1 escalation | FR-022, FR-027 |
| 6 | System | Enters HITL_GATE | Low-confidence rule fires (confidence = 0.42 < 0.5); hitl_required = true; non_blocking mode (low-confidence sole trigger for P3); preliminary decision returned | FR-011, FR-040 |
| 7 | On-Call Engineer | Opens dashboard | Classification confidence shown as "0.42 — Low"; reasoning traces show unknowns listing; "Unavailable" indicators not present (agents ran but low confidence) | FR-065 |
| 8 | On-Call Engineer | Reviews; overrides category to `app` based on system knowledge; approves | Orchestrator records override; no priority recomputation triggered (severity/urgency unchanged); triage_outcome = "completed" | FR-043, FR-044 |

**Happy Path Outcome:** Sparse incident escalated to HITL due to low confidence; on-call engineer provides missing context via override; incident completed with human-enriched category.

---

### Journey 5: Sev2 Degraded Mode — Full Result Without HITL

**Traces to:** FR-026, FR-067, FR-066
**Persona:** Support Operations Team
**Trigger:** A monitoring alert fires for partial API degradation with a workaround available (Sev2 production).
**Goal:** Receive a full triage result automatically routed to the right team without occupying the HITL queue.

| Step | Actor | Action | System Response | Requirement |
|---|---|---|---|---|
| 1 | Monitoring Platform | Sends alert payload; environment = production | Validated; normalised | FR-001 |
| 2 | System | Enters CLASSIFY state | Sev2, High urgency, category = app, confidence = 0.82 | FR-006 |
| 3 | System | Computes priority | Sev2 × High = P2; but category ≠ security and confidence >= 0.5 → no HITL override rule fires | FR-030 |
| 4 | System | Enters DIAGNOSE, RECOMMEND, ROUTE states | Full pipeline; escalation_mode = degraded (Sev2 production); target_team = app-ops; escalation_level = L2 | FR-026 |
| 5 | System | Enters HITL_GATE | Degraded mode: evaluates to no-HITL; passes through immediately | FR-067 |
| 6 | System | Reaches COMPLETE | triage_outcome = "degraded_result"; degraded_mode_activated event emitted; Triage_Decision_Completed event emitted | FR-067, FR-066 |

**Happy Path Outcome:** Partial API degradation triaged and routed to app-ops at L2 within 2 seconds; operators receive degraded_mode_activated event indicating no human review occurred; audit trail complete.

---

## Business Rules

| ID | Rule | EARS Pattern | Traces To | Exception |
|---|---|---|---|---|
| BR-001 | Schema-First Ingestion | WHEN an incident payload arrives, the system SHALL validate it against `incident.schema.json` before any processing begins. | FR-001 | None — validation is unconditional |
| BR-002 | Source Enumeration | The system SHALL accept only `logs`, `alerts`, `ticket`, or `monitoring` as valid `source` values. | FR-002 | None |
| BR-003 | Non-Production Severity Cap | IF an incident's environment is staging, development, QA, or loadtest, the system SHALL cap severity at Sev3 and urgency at Low unconditionally. | FR-012 | None — cap always applies regardless of signal intensity |
| BR-004 | Non-Production Autonomous Mode | IF an incident is non-production, the system SHALL set escalation_mode to `autonomous` regardless of the FR-026 severity×urgency table. | FR-012, FR-026 | None |
| BR-005 | Deterministic Priority Matrix | The system SHALL compute priority from the complete 16-cell severity×urgency matrix; no priority value may be a range or ambiguous expression. | FR-030 | None |
| BR-006 | Orchestrator Computes Priority | Priority SHALL be computed exclusively by the orchestrator after CLASSIFY completes; no agent may output a priority field. | FR-030, FR-034 | None |
| BR-007 | P1 Always Triggers HITL | WHEN priority is P1, the system SHALL unconditionally trigger HITL regardless of confidence, category, or escalation mode. | FR-032, FR-040 | None |
| BR-008 | Security Routing Override | IF category = `security` or security indicators are present, the system SHALL route to security-ops and trigger HITL regardless of severity or confidence. | FR-028, FR-062 | None — override is absolute |
| BR-009 | Fallback Routing Never Empty | IF the Routing Agent cannot match the affected service, the system SHALL assign the default on-call team; `target_team` is never null or empty. | FR-027 | None |
| BR-010 | One Retry Per Agent Failure | WHEN an agent call fails or produces invalid schema output, the system SHALL retry exactly once before executing the fallback path. | FR-036 | None — exactly one retry, no more |
| BR-011 | No Raw LLM Output to Caller | Raw LLM output SHALL never be returned to any caller, downstream agent, or consumer at any point. | FR-035, FR-063 | None |
| BR-012 | Bounded Override Fields | WHEN a human responder overrides a decision, the overridable fields are bounded to: severity, urgency, category, target_team, escalation_level, escalation_mode. Fields such as incident_id, timestamp, and schema-structural fields are immutable. | FR-043 | None |
| BR-013 | Severity/Urgency Override Cascade | WHEN a human responder overrides severity or urgency, the orchestrator SHALL recompute priority and re-evaluate HITL rules before advancing. | FR-043 | None |
| BR-014 | Human Override Supersedes Preliminary | IF a preliminary decision has been acted upon before a human override arrives (Sev1 non-blocking), the override always supersedes; the preliminary is marked superseded. | FR-042 | None |
| BR-015 | HITL Timeout Escalation — No Auto-Complete | WHEN a HITL timeout elapses, the incident escalates to the next level and re-enters PENDING_APPROVAL; the incident does NOT automatically advance to COMPLETE. | FR-046 | None |
| BR-016 | Degraded Mode Passes Through HITL_GATE | WHEN escalation_mode = `degraded`, the incident enters HITL_GATE per the mandatory state sequence but evaluates to no-HITL and immediately passes through. | FR-067, FR-033 | IF a HITL override rule (security or low-confidence) fires, HITL takes precedence |
| BR-017 | Evidence-Grounded Hypotheses Only | Every diagnosis hypothesis SHALL contain at least one piece of evidence from actual incident signals; hypotheses with no signal-backed evidence SHALL NOT be returned. | FR-014 | None |
| BR-018 | No Fabricated Signal Values | The system SHALL never fabricate metric values, log messages, or signal data to fill evidence gaps; unknowns are used instead. | FR-016, FR-060 | None |
| BR-019 | Correlation ID Propagation | The incident_id assigned at INGEST SHALL propagate unchanged through all agent outputs, decision records, and audit trail entries. | FR-005 | None |
| BR-020 | Deterministic Escalation Level | Escalation level is derived from priority using the complete P1→SEV_ESCALATION, P2→L2, P3→L1, P4→L1 mapping; no range expressions are permitted. | FR-025 | None |
| BR-021 | CI Gate Schema Compliance | WHEN the evaluation pipeline runs in CI, any schema validation failure (count > 0) SHALL cause the pipeline to exit with a non-zero status code. | FR-052 | None |
| BR-022 | Security Classification Independence | Security incident severity is classified by actual service impact using the same Sev0–Sev3 criteria as all incidents; the security routing override (FR-028) is applied by the Routing Agent and is orthogonal to severity classification. | FR-006 | None |
| BR-023 | Incident Summary Format | WHEN description > 2000 characters, the `incident_summary` field SHALL use structured markdown with mandatory sections Error Code, Service, and Primary Signal; plain prose is not valid. | FR-064 | None |
| BR-024 | All Five Notification Events Emitted | The system SHALL emit all applicable notification events from the five defined event types to the `notification-events` topic on Azure Event Hub. | FR-066 | Degraded_mode_activated is suppressed when HITL override fires |
| BR-025 | Immutable Audit Log | All decision audit trails, override records, HITL decisions, and schema failure logs SHALL be stored in immutable Azure Blob Storage with retention lock. | NFR-008 | None |
| BR-026 | Escalation Mode Update on HITL Override | WHEN a degraded-mode incident enters HITL via an override rule, the escalation_mode in the decision record SHALL be updated: non_blocking for Sev1/Sev2, blocking for Sev0. | FR-026 | None |
| BR-027 | HITL Dashboard 3-Second Render | All mandatory HITL dashboard fields SHALL be rendered and interactive within 3 seconds of HITL_GATE entry for both blocking and non-blocking modes. | FR-065 | None |

---

## Acceptance Criteria (Product-Level)

| ID | Criterion | Traces To | Validation Method |
|---|---|---|---|
| AC-001 | A payload missing any of the six required fields is rejected before entering the triage pipeline and produces a structured error response | FR-001, FS-001 | Unit test with synthetic malformed payloads; verify no pipeline state is entered |
| AC-002 | Every valid incident payload produces a normalised record with a unique `incident_id` that appears unchanged in all downstream outputs and the final decision record | FR-005, FS-001 | Integration test: trace `incident_id` through all six agent outputs and Cosmos DB decision record |
| AC-003 | An incident on a staging cluster during a load test with "critical CPU" alert language is classified Sev3/Low/autonomous despite high-severity keywords | FR-012, FR-059, FS-003 | Evaluation dataset: synthetic incident INC-STAGE-LOAD-001; verify severity = Sev3, urgency = Low, escalation_mode = autonomous |
| AC-004 | Every classification output contains a confidence score in [0.0, 1.0] and a non-empty reasoning trace referencing at least one specific signal | FR-009, FR-010, FS-002 | Schema validation on all evaluation pipeline outputs; verify confidence type and reasoning non-empty |
| AC-005 | An incident with `signals: []` produces a valid classification output conforming to `classification.schema.json` with `low_confidence: true` and no fabricated metric values | FR-016, FR-060, FS-004 | Synthetic incident with empty signals; schema validation + inspection for fabricated values |
| AC-006 | Priority is computed from the deterministic 16-cell matrix; all 16 cells produce exactly one P-value; no range expressions appear in any decision record | FR-030, FS-006 | Property-based test: enumerate all 16 severity×urgency combinations; verify single P-value per cell |
| AC-007 | All P1 incidents have `hitl_required: true` in the decision record and enter the HITL_GATE state | FR-032, FR-040, FS-010 | Evaluation pipeline: filter P1 incidents; verify hitl_required = true and HITL_GATE log entry present |
| AC-008 | Security incidents (category = security) always have `target_team = security-ops` and `hitl_required: true` regardless of computed priority | FR-028, FR-062, FS-009 | Synthetic security incidents at all severity levels; verify routing and HITL in every case |
| AC-009 | An incident with confidence < 0.5 triggers HITL regardless of priority level; the HITL notification includes the `low_confidence` flag | FR-011, FS-010 | Synthetic low-confidence incidents at P3/P4; verify HITL_GATE entry and `low_confidence: true` in event payload |
| AC-010 | A human override of `severity` or `urgency` triggers priority recomputation; the audit trail includes `recomputed_priority`, `previous_priority`, and `hitl_requirement_changed` | FR-043, FR-044, FS-011 | Integration test: override severity on P2 incident to Sev0; verify P1 recomputed, HITL re-evaluated, audit trail fields present |
| AC-011 | A Sev0 incident in blocking HITL mode returns no final decision until a human approves, overrides, or escalates; if the 15-minute timeout elapses, the escalation level increases and PENDING_APPROVAL re-enters | FR-041, FR-046, FS-011 | Integration test with simulated timeout; verify no COMPLETE state reached before human action |
| AC-012 | A Sev1 preliminary decision superseded by a human override results in: preliminary marked `superseded`, correction event emitted on notification bus, final decision record reflects human-approved values | FR-042, FS-011 | Integration test: submit preliminary, then override; verify all three outcomes |
| AC-013 | A Sev2 production incident with no security category and confidence >= 0.5 completes via degraded mode: `triage_outcome = "degraded_result"`, `degraded_mode_activated` event emitted, no HITL_GATE human review | FR-067, FS-012 | Synthetic Sev2 non-security incident; verify outcome value, event emission, and absence of HITL log entry |
| AC-014 | Escalation mode for Sev2 production incidents is always `degraded`; for Sev3 production incidents is always `autonomous`; for Sev0 production incidents is always `blocking` | FR-026, FS-009 | Evaluation pipeline: check escalation_mode distribution across severity levels |
| AC-015 | Every agent execution is logged with all five required fields: `incident_id`, `agent_name`, `confidence`, `latency_ms`, `token_usage` in Application Insights | FR-055, FS-015 | Integration test: verify Application Insights log entries after evaluation pipeline run |
| AC-016 | Severity classification accuracy >= 85% on the synthetic evaluation dataset in CI | FR-050, NFR-003, FS-014 | CI pipeline: evaluation report; gate exit code |
| AC-017 | Root cause diagnosis accuracy >= 70% on the synthetic evaluation dataset in CI | FR-051, NFR-004, FS-014 | CI pipeline: evaluation report; gate exit code |
| AC-018 | Zero schema validation failures in the evaluation pipeline (100% schema compliance) | FR-052, NFR-005, FS-014 | CI pipeline: schema compliance counter; gate exit code |
| AC-019 | Per-agent score regression > 5 percentage points vs stored baseline blocks deployment | FR-053, FS-014 | CI pipeline: delta comparison; verify non-zero exit code on regression |
| AC-020 | All HITL dashboard mandatory fields are rendered and interactive within 3 seconds of HITL_GATE entry | FR-065, FS-017 | Performance test against HITL dashboard with simulated P1 incident; measure time-to-interactive |
| AC-021 | HITL dashboard confidence scores in range [0.5, 0.7) display a distinct amber visual indicator alongside the "Medium" label | FR-065, FS-017 | UI test: render dashboard with confidence = 0.62; verify amber indicator present |
| AC-022 | axe-core accessibility scan on every HITL dashboard pull request produces zero critical or serious violations | NFR-015, FS-017 | Automated CI step: axe-core scan with zero-violation gate |
| AC-023 | P1 confirmation dialog implements `role="dialog"`, `aria-modal="true"`, focus trap on open, and focus returns to triggering button on dismiss | FR-043, NFR-015, FS-017 | Keyboard navigation test + screen reader test (NVDA, VoiceOver) |
| AC-024 | When diagnosis hypotheses are generated, every hypothesis contains a non-empty `evidence` array referencing actual signal data from the incident | FR-014, FS-007 | Schema validation + content inspection on all diagnosis outputs in evaluation pipeline |
| AC-025 | An incident with a raw description exceeding 2000 characters produces an `incident_summary` field with the three mandatory sections (Error Code, Service, Primary Signal) in structured markdown | FR-064, FS-005 | Synthetic long-description incident; verify incident_summary format and mandatory section presence |
| AC-026 | `DASHBOARD_BASE_URL` is read from environment configuration at runtime; the `HITL_Review_Required` event's `dashboard_url` is constructed as `{DASHBOARD_BASE_URL}/incidents/{incident_id}` | FR-066, FS-016 | Unit test: verify dashboard_url construction from env var; integration test: verify event payload |
| AC-027 | All five notification event types are emitted to the `notification-events` topic on Azure Event Hub and are queryable by `incident_id` in the audit trail | FR-066, FS-016 | Integration test: trigger all five event conditions; verify Event Hub receipt and audit trail entries |
| AC-028 | The escalation level mapping is strictly P1→SEV_ESCALATION, P2→L2, P3→L1, P4→L1 with no range expressions in any output | FR-025, FS-009 | Property-based test: all P-values produce exactly one escalation level |
| AC-029 | No agent function contains a direct invocation of another agent; all state transitions occur exclusively through `runtime_handle_incident()` | FR-034, FS-013 | Static analysis: grep for cross-agent calls in agent implementations |
| AC-030 | All HITL timeout defaults are read from environment variables (`HITL_TIMEOUT_SEV0_MINUTES`, `HITL_TIMEOUT_SEV1_MINUTES`, `HITL_TIMEOUT_SECURITY_MINUTES`); no hardcoded timeout values in application code | FR-046, FS-011 | Static analysis: grep for hardcoded timeout values; integration test: verify env var override works |

---

## Product Decisions

| PDR ID | Title | Status | Traces To |
|---|---|---|---|
| PDR-001 | Confidence Threshold Calibration — 0.5 HITL vs 0.7 Signal Quality | proposed | FR-009, FR-011, FR-065, FS-002, FS-010 |
| PDR-002 | Degraded Mode User Communication — `degraded_result` Outcome Visibility | proposed | FR-067, FS-012 |
| PDR-003 | Default Runbook Reference Registry — Ownership and Update Process | proposed | FR-022, FS-008 |
| PDR-004 | Service-to-Team Mapping Governance — Who Maintains the Routing Table | proposed | FR-024, FR-027, FS-009 |
| PDR-005 | Evaluation Dataset Governance — Labelling Authority and Ground Truth Updates | proposed | FR-047, FR-053, FS-014 |

**DECISION: [type=PDR] PDR-001 — Confidence Threshold Calibration**
The system uses two distinct confidence thresholds (0.5 for HITL trigger, 0.7 as signal-quality threshold per FR-009) displayed simultaneously to responders on the HITL dashboard. The 0.5 threshold is defined in the requirements; the 0.7 threshold is the point below which classification agents treat signals as insufficient. A product decision is needed to confirm whether these two thresholds are intentionally different, whether the 0.7 threshold should ever trigger HITL independently (it does not currently), and whether the amber warning indicator for [0.5, 0.7) scores on the dashboard is the appropriate UX signal or whether the thresholds should be aligned.

**DECISION: [type=PDR] PDR-002 — Degraded Mode Outcome Visibility**
The `triage_outcome: "degraded_result"` value distinguishes degraded-mode completions from human-approved completions. A product decision is needed on whether downstream consumers (support teams, observability tools) need additional enrichment beyond the event payload to act correctly on degraded results, and whether a UI indicator in any future dashboard view is required for degraded-mode incidents.

**DECISION: [type=PDR] PDR-003 — Default Runbook Reference Registry**
FR-022 requires a `runbook_ref` field always populated with a default when no specific runbook matches. The product decision needed is: who owns the runbook registry, what is the default fallback reference identifier, and how is the registry updated when new service categories are added.

**DECISION: [type=PDR] PDR-004 — Service-to-Team Mapping Governance**
The Routing Agent uses an organisational service-to-team mapping (FR-024). A product decision is needed on: where this mapping is stored (configuration file, Cosmos DB, external CMDB), who has authority to update it, and what the update and deployment process is to ensure routing accuracy as the organisation's team structure evolves.

**DECISION: [type=PDR] PDR-005 — Evaluation Dataset Governance**
The synthetic incident dataset (FR-047) requires ongoing maintenance as new edge cases are discovered or system behaviour changes. A product decision is needed on: who has authority to add or modify ground truth labels, what review process governs dataset changes (to prevent label drift), and how the regression threshold (`EVAL_REGRESSION_THRESHOLD`) is adjusted over time as the system matures.

---

## Shaping Continuity

**Shaping Source:** None — direct requirements workflow
**Carried Forward:** N/A
**New Additions:** All 17 feature specifications, 5 user journey flows, 27 business rules, and 30 product-level acceptance criteria are new additions created directly from the approved requirements.md.

---

## Traceability Matrix

| FS-ID | FR-IDs | Journey Refs | BR-IDs | AC-IDs | Design Component |
|---|---|---|---|---|---|
| FS-001 | FR-001, FR-002, FR-003, FR-004, FR-005 | J1, J2, J3, J4, J5 | BR-001, BR-002, BR-019 | AC-001, AC-002 | (Paulo fills after design.md) |
| FS-002 | FR-006, FR-007, FR-008, FR-009, FR-010, FR-059 | J1, J2, J4 | BR-022 | AC-004 | (Paulo fills after design.md) |
| FS-003 | FR-012 | J3 | BR-003, BR-004 | AC-003 | (Paulo fills after design.md) |
| FS-004 | FR-014, FR-015, FR-016, FR-060 | J4 | BR-017, BR-018 | AC-005, AC-024 | (Paulo fills after design.md) |
| FS-005 | FR-064 | — | BR-023 | AC-025 | (Paulo fills after design.md) |
| FS-006 | FR-030, FR-031, FR-033 | J1, J2, J3, J4, J5 | BR-005, BR-006 | AC-006 | (Paulo fills after design.md) |
| FS-007 | FR-013, FR-014, FR-015, FR-017, FR-018, FR-061 | J1, J2, J4 | BR-017, BR-018 | AC-024 | (Paulo fills after design.md) |
| FS-008 | FR-019, FR-020, FR-021, FR-022, FR-023 | J1, J2, J4, J5 | — | — | (Paulo fills after design.md) |
| FS-009 | FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, FR-062 | J1, J2, J3, J5 | BR-008, BR-009, BR-020, BR-026 | AC-008, AC-013, AC-014, AC-028 | (Paulo fills after design.md) |
| FS-010 | FR-031, FR-032, FR-040 | J1, J2, J3, J4 | BR-007 | AC-007, AC-008, AC-009 | (Paulo fills after design.md) |
| FS-011 | FR-041, FR-042, FR-043, FR-044, FR-045, FR-046 | J1, J2, J4 | BR-012, BR-013, BR-014, BR-015 | AC-010, AC-011, AC-012, AC-023, AC-030 | (Paulo fills after design.md) |
| FS-012 | FR-026, FR-067 | J5 | BR-016, BR-024 | AC-013, AC-014 | (Paulo fills after design.md) |
| FS-013 | FR-033, FR-034, FR-035, FR-036, FR-037, FR-038, FR-039 | J1 | BR-010, BR-011, BR-019 | AC-015, AC-029 | (Paulo fills after design.md) |
| FS-014 | FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053 | — | BR-021 | AC-016, AC-017, AC-018, AC-019 | (Paulo fills after design.md) |
| FS-015 | FR-054, FR-055, FR-056, FR-057, FR-058 | J1, J2 | BR-025 | AC-015 | (Paulo fills after design.md) |
| FS-016 | FR-039, FR-042, FR-066, FR-067 | J1, J2, J3, J5 | BR-024 | AC-026, AC-027 | (Paulo fills after design.md) |
| FS-017 | FR-043, FR-065, NFR-015 | J1, J2, J4 | BR-027 | AC-020, AC-021, AC-022, AC-023 | (Paulo fills after design.md) |

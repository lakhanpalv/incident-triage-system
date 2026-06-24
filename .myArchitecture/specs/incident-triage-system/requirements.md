# Requirements — Incident Triage System

## Overview

The Incident Triage System is a decision intelligence layer for operational incident management that ingests heterogeneous incident signals (logs, alerts, tickets, metrics), classifies severity and urgency, identifies probable root causes, recommends remediation actions, and routes incidents to the appropriate team — all within 2 seconds, with human-in-the-loop oversight for high-risk decisions. The system reduces mean time to triage (MTTT) and mean time to resolution (MTTR) by providing structured, confidence-scored, fully auditable triage decisions that replace the slow, inconsistent, manual first-pass performed by on-call engineers today.

## Stakeholders

| Role | Concerns |
|---|---|
| SRE / DevOps Engineer | Fast, accurate first-pass triage; reduced cognitive load during outages; trustworthy severity calls |
| Incident Commander | Correct escalation decisions; human override capability; full audit trail for post-mortems |
| Platform Engineering Team | System reliability; schema compliance; integration with Event Hub and Cosmos DB |
| Support Operations Team | Correct team routing; low false-escalation rate; runbook references |
| Security Operations Team | Security incidents always escalated regardless of automated classification; HITL hard gate |
| Engineering Leadership | Measurable accuracy metrics; regression prevention; compliance with audit requirements |
| On-Call Engineer (L1/L2/L3) | Actionable recommendations; correct escalation level assignment; fallback when routing is uncertain |

---

## Functional Requirements

### FR-001: Incident Schema Validation on Ingest
**EARS:** WHEN an incident signal arrives at the ingestion layer, the system SHALL validate the payload against `incident.schema.json` before processing begins.
**Acceptance Criteria:**
- Any payload missing required fields (`incident_id`, `timestamp`, `source`, `service`, `environment`, `description`) is rejected with a structured error response before entering the triage pipeline
- Valid payloads produce a normalised incident record conforming to `incident.schema.json`
- Validation errors are logged to the audit trail with the raw payload
**Source:** constitution.md §1 Schema Supremacy; system-context.md Architecture; azure_agent_runtime_architecture.md §3.2

### FR-002: Accepted Source Systems
**EARS:** The system SHALL accept incident signals originating from logs, alert systems, ticket events, and monitoring platforms as valid ingest sources.
**Acceptance Criteria:**
- The `source` field accepts enum values: `logs`, `alerts`, `ticket`, `monitoring` — representing log pipelines, alerting platforms, ticketing systems, and monitoring tools respectively
- Incidents from any accepted source value are processed identically through the triage pipeline
**Source:** azure_agent_runtime_architecture.md §3.1; system-context.md Architecture; data-guide.md Sample Incidents

### FR-003: Environment Identification
**EARS:** WHEN an incident is ingested, the system SHALL identify and record the target environment (production, staging, development, QA, loadtest) from the incident payload or description.
**Acceptance Criteria:**
- The `environment` field is populated on every normalised incident record
- Incidents explicitly referencing non-production environments (dev, staging, QA, loadtest) are tagged as non-production
- Environment context appears in the reasoning trace for classification decisions
**Source:** domain-model overview.md; quirks.md Q-009; data-guide.md Severity Classification Rules

### FR-004: Structured Signal Attachment
**EARS:** WHEN an incident is ingested, the system SHALL attach all available structured signals (logs, metrics, traces) to the incident record as typed signal objects.
**Acceptance Criteria:**
- Each signal object carries a `type` field (`log`, `metric`, `alert`, `trace`)
- Metrics signals carry `name`, `value`, and `threshold` fields
- Log signals carry a `message` field
- The signals array may be empty; absence of signals does not prevent ingestion
**Source:** data-guide.md Schema Locations; domain-model overview.md; synthetic_incident_generator.md §4 Signal Generation Model

### FR-005: Correlation ID Assignment
**EARS:** WHEN an incident is ingested and normalised, the system SHALL assign a unique correlation ID to the incident record for end-to-end trace linkage.
**Acceptance Criteria:**
- Every incident record contains a unique `incident_id` value
- The `incident_id` propagates unchanged through all downstream agent outputs and the final decision record
- All log and audit entries for an incident reference the same `incident_id`
**Source:** azure_agent_runtime_architecture.md §3.2; observability tracing.md; data-guide.md Schema Locations

---

### FR-006: Severity Assignment
**EARS:** WHEN the Classification Agent processes an incident, the system SHALL assign a severity level of Sev0, Sev1, Sev2, or Sev3 based on service impact and outage scope.
**Acceptance Criteria:**
- Sev0 is assigned for complete service outage, data loss, or active security breach with confirmed service impact
- Sev1 is assigned for major functionality degradation with significant user impact
- Sev2 is assigned for partial degradation where a workaround is available
- Sev3 is assigned for minor issues with no direct user impact
- The assigned severity appears in `classification.schema.json` output
- **Security incident severity**: Security incidents (category = `security`) are severity-classified by their actual service impact using the same criteria above, independently of the security routing override in FR-028. A security incident with no confirmed service impact (e.g. reconnaissance detected, credential exposure without confirmed breach) is classified at the severity matching its current impact level (typically Sev2 or Sev3), NOT automatically Sev0. The security routing override (FR-028) is applied by the Routing Agent regardless of the assigned severity — severity classification and security routing are orthogonal operations. The reasoning trace MUST document the service impact assessment that determined severity for all security incidents.
**Source:** data-guide.md Severity Classification Rules; classification_agent.md; domain-model overview.md; quirks.md Q-005

### FR-007: Urgency Assignment
**EARS:** WHEN the Classification Agent processes an incident, the system SHALL assign an urgency level of Critical, High, Medium, or Low based on the rate of impact growth and time sensitivity.
**Acceptance Criteria:**
- The assigned urgency is one of the four defined levels
- Urgency appears in `classification.schema.json` output alongside severity
- Urgency is assessed independently of severity
**Source:** domain-model overview.md; data-guide.md Escalation Policy; classification_agent.md

### FR-008: Category Assignment
**EARS:** WHEN the Classification Agent processes an incident, the system SHALL assign one of the following categories: infra, app, network, security, data, or unknown.
**Acceptance Criteria:**
- Every classification output contains a non-null `category` field with one of the six permitted values
- `unknown` is used when the signal evidence is insufficient to determine a category
- The category selection is supported by at least one signal reference in the reasoning trace
**Source:** classification_agent.md Output Schema; domain-model overview.md

### FR-009: Confidence Scoring by Classification Agent
**EARS:** WHEN the Classification Agent produces a classification output, the system SHALL include a confidence score in the range [0.0, 1.0] reflecting the agent's certainty given the available signals.
**Acceptance Criteria:**
- The confidence field is a float in [0.0, 1.0]
- Confidence reflects the quality and completeness of available signals
- Low-signal incidents (e.g. empty signals array) produce confidence scores below 0.7
**Source:** constitution.md §5 Explicit Uncertainty Handling; classification_agent.md; quirks.md Q-002

### FR-010: Reasoning Trace in Classification Output
**EARS:** WHEN the Classification Agent produces a classification output, the system SHALL include a structured reasoning trace listing the signals used and the rationale for severity, urgency, and category decisions.
**Acceptance Criteria:**
- The `reasoning` field is a non-empty array of strings
- Each reasoning entry references at least one specific signal or contextual cue from the incident
- The reasoning trace is stored in the final decision audit trail
**Source:** constitution.md §5 and §9; classification_agent.md Output Schema; positioning.md Output Type

### FR-011: Low Confidence HITL Escalation
**EARS:** IF the Classification Agent returns a confidence score below 0.5, the system SHALL escalate the incident to HITL; for P2 incidents where this is the sole basis for HITL escalation, the mode SHALL be `non_blocking`; for P1 incidents, FR-032 and FR-041 govern the HITL mode — the low-confidence rule acts as an additional trigger only and does not override the mode.
**Acceptance Criteria:**
- Classification confidence < 0.5 triggers HITL unconditionally for all severity levels; the resulting HITL mode is `non_blocking` when the low-confidence rule is the sole trigger (P2 incidents); for P1 incidents (Sev0 all urgencies, Sev1+Critical/High), the HITL mode is governed by FR-041 (`blocking` for Sev0) and FR-042 (`non_blocking` for Sev1) — the low-confidence rule adds an additional trigger but does not change the mode
- The HITL notification includes the low-confidence flag and the full reasoning trace
- The `low_confidence` flag appears in the decision payload
**Source:** quirks.md Q-007; data-guide.md Escalation Policy; process-flow.md Error/Fallback Paths

### FR-012: Non-Production Severity Cap
**EARS:** IF an incident is identified as originating from a non-production environment (dev, staging, QA, loadtest), the system SHALL cap the assigned severity at Sev3 and set escalation mode to autonomous.
**Acceptance Criteria:**
- Non-production incidents receive severity of Sev3 regardless of signal intensity
- Non-production incidents have their urgency capped at `Low` regardless of the computed urgency value; the urgency override is applied after classification and before priority computation
- Escalation mode is set to `autonomous` (no HITL triggered)
- The environment override is recorded in the reasoning trace
**Source:** quirks.md Q-009; data-guide.md Escalation Policy

---

### FR-013: Root Cause Hypothesis Generation
**EARS:** WHEN the Diagnosis Agent processes an incident, the system SHALL generate a ranked list of probable root cause hypotheses ordered by confidence.
**Acceptance Criteria:**
- The diagnosis output contains at least one hypothesis in the `hypotheses` array
- Each hypothesis has a `cause`, `confidence`, and `evidence` array
- Hypotheses are ordered from highest to lowest confidence
- The `most_likely_cause` field is set to the top-ranked hypothesis
**Source:** diagnosis_agent.md; domain-model overview.md; scoring_methodology.md §3

### FR-014: Evidence Requirement Per Hypothesis
**EARS:** WHEN the Diagnosis Agent generates a hypothesis, the system SHALL require at least one piece of supporting evidence from the incident signals for each hypothesis.
**Acceptance Criteria:**
- Every hypothesis entry contains a non-empty `evidence` array
- Evidence references specific signals from the incident record (log messages, metric values, alert names)
- Hypotheses with no signal-backed evidence SHALL NOT be returned
**Source:** constitution.md §5; hallucination.md Mitigations; diagnosis_agent.md Output Schema

### FR-015: Unknowns Capture
**EARS:** WHEN the Diagnosis Agent cannot determine aspects of the root cause due to missing or ambiguous signals, the system SHALL capture those unknowns in a structured `unknowns` field.
**Acceptance Criteria:**
- The `unknowns` field is present in every diagnosis output (may be empty array)
- Unknowns explicitly describe what information would improve diagnosis confidence
- Cascading failure scope uncertainty is captured as an unknown when multiple affected services are described
**Source:** diagnosis_agent.md Output Schema; quirks.md Q-002 and Q-004

### FR-016: Graceful Handling of Missing Signals
**EARS:** WHEN the Diagnosis Agent receives an incident with an empty or sparse signals array, the system SHALL return a best-effort structured diagnosis with reduced confidence and populated unknowns rather than an error.
**Acceptance Criteria:**
- Incidents with `signals: []` produce a valid diagnosis output conforming to `diagnosis.schema.json`
- The `low_confidence` flag is set when signals are sparse
- No metric values or log messages are fabricated — unknowns are used instead
**Source:** quirks.md Q-002; constitution.md §5; hallucination.md Mitigations

### FR-017: Affected Layer Identification
**EARS:** WHEN the Diagnosis Agent produces a diagnosis, the system SHALL identify the affected system layer (infrastructure, application, network, security, data).
**Acceptance Criteria:**
- The `affected_layer` field is set in every diagnosis output
- The affected layer is supported by evidence from the hypothesis with highest confidence
- The field uses controlled vocabulary: infrastructure, application, network, security, data, unknown
**Source:** diagnosis_agent.md; domain-model overview.md; data-guide.md Ground Truth Format

### FR-018: Cascading Failure Root Cause Focus
**EARS:** WHEN an incident description references multiple affected downstream services, the system SHALL classify the root cause based on the originating failure, not the cascading symptoms.
**Acceptance Criteria:**
- The `most_likely_cause` identifies the root trigger service, not downstream affected services
- Downstream cascade effects are described in `unknowns` or `evidence` rather than as the primary cause
- The reasoning trace explicitly distinguishes root trigger from cascading effects
**Source:** quirks.md Q-004

---

### FR-019: Actionable Remediation Steps
**EARS:** WHEN the Recommendation Agent produces output, the system SHALL include a list of immediate, actionable remediation steps appropriate to the diagnosed root cause.
**Acceptance Criteria:**
- The `recommended_actions` array contains at least one action
- Each action is specific enough to be executed by an on-call engineer without additional interpretation
- Actions are grounded in the diagnosis output — no generic advice unrelated to the identified cause
**Source:** recommendation_agent.md; scope.md In Scope; vision.md Problem It Solves

### FR-020: Priority Ordering of Actions
**EARS:** WHEN the Recommendation Agent produces a list of remediation actions, the system SHALL assign a priority level (high, medium, low) to each action.
**Acceptance Criteria:**
- Every action in `recommended_actions` has a non-null `priority` field with value high, medium, or low
- At least one action is designated as `high` priority
- Actions are ordered in the output array from highest to lowest priority
**Source:** recommendation_agent.md Output Schema

### FR-021: Rollback Option
**EARS:** IF a recent deployment or configuration change is identified as a probable root cause, the system SHALL include a rollback option in the recommendation output.
**Acceptance Criteria:**
- The `rollback_option` field is populated when deployment regression is in the top hypothesis
- The rollback option describes the specific rollback action (not a generic instruction)
- The `rollback_option` field is null when no deployment change is implicated
**Source:** recommendation_agent.md Output Schema; synthetic_incident_generator.md Failure Type Taxonomy

### FR-022: Runbook Reference
**EARS:** WHEN the Recommendation Agent produces output, the system SHALL include a reference to the most relevant runbook for the identified incident category.
**Acceptance Criteria:**
- The `runbook_ref` field is populated in every recommendation output
- The runbook reference corresponds to the incident category and affected layer from diagnosis
- A default runbook reference is used when no specific runbook can be matched
**Source:** recommendation_agent.md; data-guide.md Domain Vocabulary; process-flow.md Error/Fallback Paths

### FR-023: Recommendation Confidence Score
**EARS:** WHEN the Recommendation Agent produces output, the system SHALL include a confidence score reflecting the relevance and completeness of the recommendations given the available diagnosis.
**Acceptance Criteria:**
- The `confidence` field is a float in [0.0, 1.0]
- Confidence is lower when diagnosis confidence is low or unknowns are high
**Source:** domain-model overview.md; constitution.md §5

---

### FR-024: Team Assignment
**EARS:** WHEN the Routing Agent processes an incident, the system SHALL assign a target team responsible for handling the incident based on the affected service and incident category.
**Acceptance Criteria:**
- The `target_team` field is populated in every routing output
- Team assignment uses the classification category and affected layer from diagnosis
- Assignment logic references an organisational service-to-team mapping
**Source:** routing_agent.md; domain-model overview.md; process-flow.md Target State

### FR-025: Escalation Level Assignment
**EARS:** WHEN the Routing Agent produces output, the system SHALL assign an escalation level of L1, L2, L3, or SEV_ESCALATION derived from the computed priority using the deterministic mapping table below.
**Acceptance Criteria:**
- The escalation level is derived from priority using the following complete deterministic mapping (no ranges permitted):

  | Priority | Escalation Level |
  |----------|-----------------|
  | P1       | SEV_ESCALATION  |
  | P2       | L2              |
  | P3       | L1              |
  | P4       | L1              |

- The `escalation_level` field is always populated and always resolves to exactly one value per priority level
- No range expressions ("L2 or higher", "L1 or L2") appear in routing output or decision records
**Source:** routing_agent.md Output Schema; domain-model overview.md Computed Fields; constitution.md §3 Deterministic System Thinking

### FR-026: Escalation Mode Assignment
**EARS:** WHEN the Routing Agent produces output, the system SHALL assign an escalation mode of blocking, non_blocking, degraded, or autonomous.
**Acceptance Criteria:**
- The escalation mode is derived from severity, urgency, and environment using the following complete deterministic mapping. Every combination is explicitly defined; no cell may produce an ambiguous or missing value:

  | Severity \ Urgency | Critical     | High         | Medium    | Low       |
  |--------------------|--------------|--------------|-----------|-----------|
  | **Sev0**           | blocking     | blocking     | blocking  | blocking  |
  | **Sev1**           | non_blocking | non_blocking | degraded  | degraded  |
  | **Sev2**           | degraded     | degraded     | degraded  | degraded  |
  | **Sev3**           | autonomous   | autonomous   | autonomous| autonomous|

- Non-production incidents (dev, staging, QA, loadtest) receive escalation mode `autonomous` regardless of severity or urgency; this overrides the table above
- The `escalation_mode` field is always populated; no routing output may omit this field
- The mapping above applies to production incidents; `degraded` mode is assigned to all Sev2 production incidents regardless of urgency; `autonomous` mode is assigned to all Sev3 production incidents regardless of urgency
- **Sev1+Medium/Low rationale:** Sev1+Medium and Sev1+Low map to priority P2 per FR-030. P2 incidents do not trigger HITL unless confidence < 0.5 or category = security (FR-040). Assigning `non_blocking` to these cells would imply a parallel human review that never starts; `degraded` is the correct mode — the system returns the full triage result immediately without triggering HITL (unless overridden by FR-040 security or low-confidence rules). `non_blocking` is reserved for Sev1+Critical and Sev1+High, which map to P1 and always trigger HITL.
- **Escalation mode update on HITL override:** WHEN a `degraded` mode incident is escalated to HITL by an override rule (low-confidence per FR-011, or security per FR-028/FR-062), the orchestrator SHALL update the `escalation_mode` field in the decision record to reflect the actual execution mode: `non_blocking` for Sev1 incidents, `blocking` for Sev0 incidents, `non_blocking` for Sev2 incidents; the FR-026 table value represents the default mode absent HITL override rules — it is superseded when an override rule fires
**Source:** data-guide.md Escalation Modes; routing_agent.md; process-flow.md

### FR-027: Fallback Routing for Unknown Services
**EARS:** IF the Routing Agent cannot match the affected service to a known team, the system SHALL route the incident to the default on-call team and flag the routing as a fallback.
**Acceptance Criteria:**
- The `target_team` field is populated with the default on-call team (never empty or null)
- The `routing_fallback` field is set to true
- The `routing_confidence` field is set to low
- No routing failure or empty routing response is returned
**Source:** quirks.md Q-010; process-flow.md Error/Fallback Paths

### FR-028: Security Incident Routing Override
**EARS:** IF an incident is classified with category `security` or contains security indicators, the system SHALL route to the security-ops team and trigger HITL regardless of severity or confidence.
**Acceptance Criteria:**
- Security incidents always target the security-ops team
- HITL is triggered for all security incidents regardless of automated severity classification
- Infrastructure-ops team is never assigned as primary for security incidents
- The security override is recorded in the routing reasoning trace
**Source:** quirks.md Q-005; constitution.md §6

### FR-029: Routing Confidence Score
**EARS:** WHEN the Routing Agent produces output, the system SHALL include a routing confidence indicator reflecting certainty in the team assignment.
**Acceptance Criteria:**
- The `routing_confidence` field is present in every routing output
- Low routing confidence is set when service-to-team mapping is ambiguous or falls back to default
**Source:** quirks.md Q-010; domain-model overview.md; routing_agent.md

---

### FR-030: Priority Computed by Orchestrator
**EARS:** WHEN the orchestrator assembles the final decision, the system SHALL compute the priority (P1–P4) from the severity × urgency matrix and SHALL NOT accept priority as an agent output.
**Acceptance Criteria:**
- Priority is derived deterministically from the complete 16-cell severity × urgency matrix below. Every cell is explicitly defined; no cell may produce a range or ambiguous value:

  | Severity \ Urgency | Critical | High | Medium | Low |
  |--------------------|----------|------|--------|-----|
  | **Sev0**           | P1       | P1   | P1     | P1  |
  | **Sev1**           | P1       | P1   | P2     | P2  |
  | **Sev2**           | P2       | P2   | P3     | P3  |
  | **Sev3**           | P3       | P4   | P4     | P4  |

- No agent output contains a `priority` field
- The computed priority is stored in `decision.schema.json`
- The orchestrator computes priority from severity × urgency immediately after the CLASSIFY state completes and before invoking the Routing Agent (see also FR-033)
- **Design intent (Sev3+Critical = P3 bypasses HITL):** A Critical-urgency Sev3 incident computes to P3 per the matrix above. Per FR-040, P3 non-security incidents with confidence >= 0.5 bypass HITL_GATE. This is intentional — Sev3 indicates minor impact with no direct user effect; Critical urgency reflects fast growth rate but not current impact scope. Human review is not warranted at this priority level. If a Sev3+Critical incident is also security-categorised, FR-028 and FR-040 unconditionally trigger HITL regardless.
**Source:** domain-model overview.md Computed Fields; constitution.md §2 Orchestrator Authority; constitution.md §3 Deterministic System Thinking

### FR-031: Priority Drives Escalation Level
**EARS:** WHEN the orchestrator computes priority, the system SHALL use the resulting P1–P4 value to determine the escalation level and HITL requirement for the routing output.
**Acceptance Criteria:**
- P1 always triggers HITL
- P2 triggers HITL only when classification confidence < 0.5 or category is security
- P3 and P4 do not trigger HITL unless overridden by security rule or low confidence rule
**Source:** domain-model overview.md; data-guide.md Escalation Policy; quirks.md Q-007

### FR-032: P1 Always Triggers HITL
**EARS:** WHEN the orchestrator computes a P1 priority, the system SHALL unconditionally trigger HITL before the incident is marked complete.
**Acceptance Criteria:**
- Every P1 incident has `hitl_required: true` in the decision record
- P1 incidents with `autonomous` escalation mode from routing are overridden to `blocking` or `non_blocking`
- No P1 incident is completed without entering the HITL_GATE state
**Source:** system-context.md Non-Negotiable Constraints §6; data-guide.md Escalation Policy; process-flow.md State Machine

---

### FR-033: State Machine Execution Order
**EARS:** WHEN the orchestrator processes an incident, the system SHALL execute states in the fixed sequence INGEST → CLASSIFY → [PRIORITY_COMPUTE] → DIAGNOSE → RECOMMEND → ROUTE → HITL_GATE → COMPLETE.
**Acceptance Criteria:**
- No state is skipped in normal processing flow
- DIAGNOSE always receives the output of CLASSIFY
- RECOMMEND always receives the output of DIAGNOSE
- ROUTE always receives the output of CLASSIFY and DIAGNOSE
- The orchestrator computes priority (P1–P4) from the severity × urgency matrix (per FR-030) immediately after CLASSIFY completes and before invoking the Routing Agent; this computed priority is passed as input to the Routing Agent
- The Routing Agent uses the pre-computed priority to determine escalation level and HITL requirement; it does not recompute priority independently
**Source:** orchestration.md Core States; process-flow.md State Machine; azure_agent_runtime_architecture.md §3.3

### FR-034: Single Orchestrator Authority
**EARS:** The system SHALL route all state transitions exclusively through the `runtime_handle_incident()` orchestrator function; agents SHALL NOT call other agents directly.
**Acceptance Criteria:**
- No agent implementation contains direct invocations of another agent
- All state transition logic resides in the orchestrator function
- Agent functions accept structured input and return structured output only
**Source:** constitution.md §2 Orchestrator Authority; system-context.md Non-Negotiable Constraints; azure_agent_runtime_architecture.md Key Constraint

### FR-035: Schema Validation at Every State Transition
**EARS:** WHEN the orchestrator transitions between any two states, the system SHALL validate the output of the departing state against its schema before invoking the next state.
**Acceptance Criteria:**
- Classification output is validated against `classification.schema.json` before Diagnosis is called
- Diagnosis output is validated against `diagnosis.schema.json` before Recommendation is called
- Recommendation output is validated against `recommendation.schema.json` before Routing is called
- Any schema validation failure prevents the next state from being entered
**Source:** constitution.md §1; orchestration.md Key Constraint; azure_agent_runtime_architecture.md §3.3

### FR-036: Retry Once on Agent Failure
**EARS:** WHEN an agent call fails (LLM timeout, schema validation failure, or missing required field), the system SHALL retry the agent call once before invoking the fallback path.
**Acceptance Criteria:**
- One and only one automatic retry occurs per agent failure
- The retry uses the original input with the validation error appended to the prompt context for schema failures
- If the retry also fails, the orchestrator proceeds to the defined fallback path for that agent
**Source:** process-flow.md Error/Fallback Paths; quirks.md Q-006; azure_agent_runtime_architecture.md §8

### FR-037: All State Transitions Logged
**EARS:** WHEN the orchestrator executes any state transition, the system SHALL log the transition including the source state, target state, timestamp, and agent output summary.
**Acceptance Criteria:**
- Every state transition produces a log entry in Cosmos DB `decision_traces`
- Log entries include: `incident_id`, source state, target state, `timestamp`, agent name
- State transition logs are retained for post-incident audit
**Source:** constitution.md §7 Observability; orchestration.md Design Principles; tracing.md

### FR-038: Classification Agent Failure Fallback
**EARS:** IF the Classification Agent fails after one retry, the system SHALL default to Sev1 + High urgency, flag the result as low-confidence, and trigger HITL.
**Acceptance Criteria:**
- Default classification of Sev1/High is applied
- `low_confidence` flag is set to true
- The orchestrator SHALL execute the PRIORITY_COMPUTE step (FR-033) using the fallback classification values (Sev1 + High = P1 per the FR-030 matrix) before evaluating HITL_GATE; the fallback path follows the same priority-compute flow as the normal path and does not bypass any pipeline steps
- HITL is triggered with the partial result and failure reason (P1 from fallback classification guarantees HITL per FR-032)
**Source:** process-flow.md Error/Fallback Paths

### FR-039: Agent Failure Fallbacks (Diagnosis, Recommendation, Routing)
**EARS:** IF the Diagnosis Agent fails after one retry, the system SHALL return the classification result only and flag diagnosis as unavailable.
**Acceptance Criteria:**
- Diagnosis unavailability is recorded in the decision payload
- Processing continues to Recommendation with a null diagnosis (recommendation agent handles gracefully)
- IF the Recommendation Agent fails, the system SHALL return a default runbook reference and flag recommendations as unvalidated
- IF the Routing Agent fails, the system SHALL route to the default on-call team and flag routing as fallback
- **Notification events for fallback-routed incidents:** The notification events defined in FR-066 SHALL still be emitted for fallback-routed incidents; the `Triage_Decision_Completed` event SHALL include `routing_fallback: true` in the payload when fallback routing was applied (either from Routing Agent failure or from the unknown-service fallback in FR-027), so that operators can distinguish fallback decisions from fully-resolved routing
**Source:** process-flow.md Error/Fallback Paths; FR-066; FR-027

---

### FR-040: HITL Trigger Rules
**EARS:** WHEN the orchestrator evaluates the HITL_GATE state, the system SHALL trigger HITL when priority is P1, OR when priority is P2 AND classification confidence is below 0.5, OR when the incident category is security.
**Acceptance Criteria:**
- All P1 incidents enter HITL_GATE with `hitl_required: true`
- P2 incidents with confidence < 0.5 enter HITL_GATE
- Security incidents enter HITL_GATE unconditionally
- P3 and P4 non-security incidents with confidence >= 0.5 bypass HITL_GATE
**Source:** data-guide.md Escalation Policy; quirks.md Q-005 and Q-007; constitution.md §6

### FR-041: Blocking HITL Mode for Sev0
**EARS:** WHEN HITL is triggered for a Sev0 incident, the system SHALL pause execution in `blocking` mode and wait for human approval before assembling the final decision.
**Acceptance Criteria:**
- The Durable Function pauses at HITL_GATE for Sev0 incidents
- No final decision is returned to the caller until a human approves, overrides, or escalates
- The system holds state durably during the wait period
**Source:** data-guide.md Escalation Modes; azure_agent_runtime_architecture.md §3.6; process-flow.md

### FR-042: Non-Blocking HITL Mode for Sev1
**EARS:** WHEN HITL is triggered for a Sev1 incident, the system SHALL return a preliminary decision immediately and notify the human responder in parallel without blocking the response.
**Acceptance Criteria:**
- A preliminary decision is returned to the caller while the human review proceeds in parallel
- The `triage_outcome` in the preliminary decision is marked as `pending_human_review`
- Human response updates the decision record in Cosmos DB
- A human override ALWAYS supersedes any action taken on the preliminary decision: if a downstream consumer has already acted on the preliminary decision before the human override arrives, the system records the override in the audit trail with a `supersedes_preliminary: true` flag and the final decision record reflects the human-approved values; the preliminary decision is marked as `superseded`
- WHEN a preliminary decision is superseded by a human override, the system SHALL emit a correction event on the notification bus containing: `incident_id`, the updated fields (only the fields changed by the override), and `superseded_at` timestamp; this enables downstream consumers who acted on the preliminary decision to be informed of the correction
**Source:** data-guide.md Escalation Modes; process-flow.md

### FR-043: Human Actions — Approve, Override, Escalate
**EARS:** WHILE an incident is in PENDING_APPROVAL state, the system SHALL accept human actions of approve, override, or escalate from an authorised responder.
**Acceptance Criteria:**
- Approve advances the incident to COMPLETE with the system's decision unchanged
- Override replaces one or more agent outputs and records the changed fields in the audit trail; the set of overridable fields is bounded to: `severity`, `urgency`, `category`, `target_team`, `escalation_level`, `escalation_mode` only — fields such as `incident_id`, `timestamp`, and schema-structural fields are immutable and cannot be overridden
- **Severity/urgency override cascade:** WHEN a human responder overrides `severity` or `urgency`, the orchestrator SHALL recompute priority per the FR-030 matrix using the new severity and urgency values, and SHALL re-evaluate HITL requirements per FR-040 using the recomputed priority; any resulting change to `priority`, `escalation_level`, `escalation_mode`, or `hitl_required` is applied before the incident advances, and all recomputed fields are recorded in the audit trail alongside the override record
- Escalate increases the escalation level and re-enters the ROUTE state with updated parameters
- Approve and escalate actions require explicit confirmation (secondary dialog or typed acknowledgement) before the action is submitted for P1 incidents, to prevent accidental irreversible actions under pressure
- **P1 confirmation dialog accessibility:** The confirmation dialog displayed for P1 approve and escalate actions SHALL implement `role="dialog"`, `aria-modal="true"`, and a logical focus trap so that keyboard and screen reader users can complete the confirmation flow without requiring a mouse; this is required to meet WCAG 2.1 SC 4.1.2 (Name, Role, Value); additionally, WHEN the confirmation dialog is dismissed (confirmed or cancelled), focus SHALL return to the triggering action button to preserve keyboard navigation context (WCAG 2.4.3 Focus Order)
**Source:** azure_agent_runtime_architecture.md §3.6; constitution.md §6; process-flow.md State Machine; NFR-015

### FR-044: Override Captured in Audit Trail
**EARS:** WHEN a human responder overrides any agent decision, the system SHALL record the override including the original value, the new value, the responder identity, and the timestamp in the immutable audit trail.
**Acceptance Criteria:**
- Audit trail entries for overrides include: `incident_id`, `field_overridden`, `original_value`, `new_value`, `overridden_by`, `overridden_at`
- WHEN a severity or urgency override triggers priority recomputation per FR-043, the audit trail entry SHALL also include `recomputed_priority`, `previous_priority`, and `hitl_requirement_changed` (boolean) to fully capture the cascade effect of the override
- Override records are stored in immutable Blob storage with retention lock
- Override data is accessible in post-incident review
**Source:** azure_agent_runtime_architecture.md §6 Security; constitution.md §6; positioning.md Auditability

### FR-045: System Resumes After Human Approval
**EARS:** WHEN a human responder approves or overrides an incident in PENDING_APPROVAL state, the system SHALL resume pipeline execution from the HITL_GATE state and advance to COMPLETE.
**Acceptance Criteria:**
- The Durable Function resumes execution on receipt of the human approval event
- The final decision is assembled with any approved overrides incorporated
- The incident transitions to COMPLETE state and the final decision is persisted to Cosmos DB
- The final decision record SHALL set `triage_outcome: "completed"` when the incident reaches COMPLETE state via human approval; for incidents that bypass HITL_GATE entirely (P3/P4 non-security with confidence >= 0.5), `triage_outcome` SHALL also be set to `"completed"` upon entering COMPLETE state
**Source:** azure_agent_runtime_architecture.md §3.6; process-flow.md State Machine

### FR-046: HITL Timeout Handling
**EARS:** IF a HITL approval has not been received within the configured timeout period, the system SHALL escalate the incident to the next-level responder, emit a notification event, and log the timeout event.
**Acceptance Criteria:**
- Default timeout values (environment-configurable, overridable via environment variables):
  - Sev0 (blocking HITL): **15 minutes**
  - Sev1 (non-blocking HITL): **30 minutes**
  - P2 low-confidence HITL: **30 minutes**
  - Security-triggered HITL (FR-028/FR-062 security routing override, any severity): **30 minutes** — this covers HITL triggered unconditionally by the security category rule regardless of priority level (e.g. a Sev2 or Sev3 security incident that bypasses normal P-level HITL rules)
- Timeout values are read from environment configuration (e.g. `HITL_TIMEOUT_SEV0_MINUTES`, `HITL_TIMEOUT_SEV1_MINUTES`, `HITL_TIMEOUT_SECURITY_MINUTES`) and validated at startup; no hardcoded timeout values appear in application code
- On timeout, the orchestrator escalates the incident to the next escalation level (e.g. L1 → L2, L2 → SEV_ESCALATION) and re-enters the PENDING_APPROVAL state with the updated escalation level
- On timeout, the system emits a structured notification event containing `incident_id`, `escalation_level`, `timeout_elapsed_seconds`, and `next_escalation_level`; the delivery channel for this event is deferred to Phase 9 but the event emission is implemented and observable in the audit trail
- Timeout events are logged in the audit trail with `incident_id`, elapsed duration, and the new escalation level
- The incident remains in PENDING_APPROVAL state until an explicit human action (approve, override, or escalate) is received — a timeout alone does not advance the incident to COMPLETE
**Source:** constitution.md §8 Failure is a First-Class Citizen; azure_agent_runtime_architecture.md §3.6

---

### FR-047: Synthetic Incident Dataset
**EARS:** The system SHALL maintain a synthetic incident dataset of at least 100 labelled incidents with ground truth covering all severity levels, categories, and key edge cases.
**Acceptance Criteria:**
- Dataset contains >= 100 incidents
- Each incident has a corresponding `ground_truth.schema.json` record with `expected_severity`, `expected_urgency`, `expected_root_cause`, `expected_routing_team`
- Dataset covers all four severity levels (Sev0–Sev3), all six categories, and the edge cases defined in quirks.md
- Incidents include noise: missing signals, conflicting signals, ambiguous descriptions
**Source:** synthetic_incident_generator.md; data-guide.md Evaluation Ground Truth Format; build-plan.md Phase 2

### FR-048: Evaluation Pipeline Execution
**EARS:** WHEN the evaluation pipeline is triggered, the system SHALL execute the full CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE chain against each incident in the synthetic dataset and record the output.
**Acceptance Criteria:**
- Every incident in the dataset is processed through the complete pipeline
- Agent outputs are persisted to `eval/reports/` for comparison
- Pipeline execution completes without unhandled exceptions
**Source:** process-flow.md Evaluation Flow; build-plan.md Phase 5; scoring_methodology.md

### FR-049: Per-Agent Scoring
**EARS:** WHEN evaluation results are computed, the system SHALL produce a per-agent accuracy score for classification, diagnosis, recommendation, and routing agents.
**Acceptance Criteria:**
- Classification score: exact match on severity = 1.0; partial = 0.5; incorrect = 0.0
- Diagnosis score: exact root cause match = 1.0; semantically equivalent = 0.7; partial = 0.4; incorrect = 0.0
- Recommendation score: correct resolution type = 1.0; partially useful = 0.5; irrelevant = 0.0
- Routing score: exact team + level match = 1.0; correct team wrong level = 0.5; incorrect = 0.0
**Source:** scoring_methodology.md §2–§5

### FR-050: CI Gate — Severity Accuracy
**EARS:** WHEN the evaluation pipeline runs in CI, the system SHALL fail the build if severity classification accuracy falls below 85% on the synthetic dataset.
**Acceptance Criteria:**
- CI pipeline reads the classification accuracy metric from the evaluation report
- A score below 0.85 causes the pipeline to exit with a non-zero status code and blocks deployment
- The failing incidents are listed in the CI output
**Source:** build-plan.md Success Criteria; system-context.md Non-Negotiable Constraints; constitution.md §4

### FR-051: CI Gate — Root Cause Accuracy
**EARS:** WHEN the evaluation pipeline runs in CI, the system SHALL fail the build if root cause diagnosis accuracy falls below 70% on the synthetic dataset.
**Acceptance Criteria:**
- CI pipeline reads the diagnosis accuracy metric from the evaluation report
- A score below 0.70 causes the pipeline to exit with a non-zero status code and blocks deployment
**Source:** build-plan.md Success Criteria; system-context.md Non-Negotiable Constraints §4

### FR-052: CI Gate — Schema Compliance
**EARS:** WHEN the evaluation pipeline runs in CI, the system SHALL fail the build if any agent output fails schema validation (target: 100% compliance).
**Acceptance Criteria:**
- Schema validation failures during evaluation are counted and reported
- Any schema validation failure (count > 0) causes the pipeline to exit with non-zero status
- The failing incident IDs and validation errors are listed in CI output
**Source:** constitution.md §1; scoring_methodology.md §9 Failure Conditions; build-plan.md Success Criteria

### FR-053: Regression Detection Against Baseline
**EARS:** WHEN the evaluation pipeline runs after a code change, the system SHALL compare the current per-agent scores against the stored baseline scores and report any regressions.
**Acceptance Criteria:**
- A baseline evaluation report is stored after each approved release
- The pipeline computes the delta between current and baseline scores
- Any per-agent score decrease greater than the regression threshold is reported as a regression; the default threshold is **0.05 (5 percentage points)**
- The regression threshold is environment-configurable via the named key `EVAL_REGRESSION_THRESHOLD`; if not set, the default of 0.05 applies
- Regressions block deployment when they cross the CI gate thresholds
**Source:** build-plan.md Phase 8; scoring_methodology.md §8 Dataset-Level Metrics

---

### FR-054: Full Decision Trace Per Incident
**EARS:** WHEN an incident completes the triage pipeline, the system SHALL produce a full decision trace log capturing all agent inputs, outputs, confidence scores, and state transitions for that incident.
**Acceptance Criteria:**
- The decision trace contains entries for every state: INGEST, CLASSIFY, DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE (if triggered), COMPLETE
- Each entry captures the full agent input and output JSON
- The trace is linked to the incident via `incident_id` and persisted to Cosmos DB `decision_traces`
**Source:** tracing.md; constitution.md §7; azure_agent_runtime_architecture.md §5

### FR-055: Per-Agent Log Fields
**EARS:** WHEN any agent completes execution, the system SHALL log a structured entry containing incident_id, agent_name, confidence, latency_ms, and token_usage.
**Acceptance Criteria:**
- Every agent execution produces a log entry with all five required fields
- Latency is measured from agent call start to schema-validated output return
- Token usage reflects the actual tokens consumed by the LLM call
- Logs are ingested to Azure Application Insights
**Source:** tracing.md What We Track; azure_agent_runtime_architecture.md §5; system-context.md Key Technical Decisions

### FR-056: Schema Validation Failure Logging
**EARS:** WHEN a schema validation failure occurs on any agent output, the system SHALL log the failure including the raw LLM output, the validation errors, and the incident_id before initiating the retry.
**Acceptance Criteria:**
- Schema failure log entries include: `incident_id`, `agent_name`, `validation_errors`, raw LLM output (truncated if > 10KB)
- Log entries are written before the retry is attempted
- Logs are accessible to operators for debugging
**Source:** quirks.md Q-006; constitution.md §7 and §8; azure_agent_runtime_architecture.md §8

### FR-057: State Transition Logging
**EARS:** WHEN the orchestrator executes a state transition, the system SHALL log the transition with source state, destination state, incident_id, and UTC timestamp.
**Acceptance Criteria:**
- Every state transition (including fallback transitions) produces a log entry
- Logs are stored in Cosmos DB `decision_traces` collection
- State transition logs are queryable by `incident_id` for post-incident review
**Source:** constitution.md §7; orchestration.md Design Principles; tracing.md Outputs

### FR-058: Confidence Evolution Tracking
**EARS:** WHEN each successive agent completes, the system SHALL record the confidence scores in sequence to enable confidence evolution analysis across the triage pipeline.
**Acceptance Criteria:**
- The decision trace contains confidence scores from each agent in pipeline order
- The final decision record includes the confidence from all four agents
- Operators can query confidence evolution per incident
**Source:** tracing.md Outputs; scoring_methodology.md §6 Confidence Calibration

---

### FR-059: Ambiguous Severity Signal Resolution (Q-001)
**EARS:** WHEN the Classification Agent encounters an incident containing both high-severity language and low-severity contextual cues, the system SHALL use environmental and contextual signals to determine severity rather than surface-level keyword matching.
**Acceptance Criteria:**
- An incident on a dev/staging cluster during a load test is classified Sev3 even when alert language says "high CPU" or "critical"
- Both the high-severity keyword and the low-severity context signals are recorded in the reasoning trace
- Confidence is set to medium when conflicting signals exist
**Source:** quirks.md Q-001

### FR-060: Sparse Signal Handling (Q-002)
**EARS:** WHEN the Classification or Diagnosis Agent receives an incident with no structured signal data, the system SHALL return a best-effort structured output with `low_confidence` flagged and `unknowns` populated rather than returning an error.
**Acceptance Criteria:**
- Incidents with `signals: []` produce valid outputs conforming to their respective schemas
- `low_confidence` is set to true in the output
- `unknowns` lists the specific missing signals that would improve diagnosis
- No hallucinated metric values or log messages appear in the output
**Source:** quirks.md Q-002; hallucination.md Mitigations

### FR-061: Cascading Failure Root Trigger Classification (Q-004)
**EARS:** WHEN an incident description references multiple downstream service failures, the system SHALL classify based on the root trigger service and capture the cascade scope in unknowns.
**Acceptance Criteria:**
- The `most_likely_cause` and `affected_layer` identify the originating service, not a downstream effect
- Downstream affected services appear in `unknowns` or as additional hypotheses with lower confidence
- The reasoning trace explicitly labels which signals indicate root cause vs downstream cascade
**Source:** quirks.md Q-004

### FR-062: Security Incident Hard Gate (Q-005)
**EARS:** IF an incident carries security indicators (unauthorised access, credential exposure, data exfiltration, anomalous authentication patterns), the system SHALL unconditionally route to security-ops and trigger HITL regardless of severity, urgency, or confidence.
**Acceptance Criteria:**
- Security incidents with ANY severity trigger HITL
- `target_team` is always security-ops for security incidents
- The security routing override is recorded in the decision audit trail
- Infrastructure signals on a security incident do not redirect routing to infrastructure-ops
**Source:** quirks.md Q-005; constitution.md §6

### FR-063: Schema Validation Failure Recovery (Q-006)
**EARS:** WHEN an agent returns output that fails schema validation, the system SHALL retry once with the validation error appended to the prompt context; IF the second attempt also fails, the system SHALL return a structured error response with `triage_outcome: "validation_failure"` and trigger HITL.
**Acceptance Criteria:**
- Exactly one retry is attempted per schema failure
- The retry prompt includes the specific Pydantic validation errors from the first attempt
- Double-failure produces a `validation_failure` triage outcome in the decision payload
- Raw LLM output is never returned to the caller at any point
- The raw LLM output is stored in the audit log for debugging
**Source:** quirks.md Q-006; constitution.md §1 and §8

### FR-064: Long Incident Text Summarisation (Q-008)
**EARS:** WHEN the Classification Agent processes an incident with a raw description exceeding 2000 characters or containing structured data (stack traces, JSON payloads), the system SHALL extract and summarise key triage signals into the `incident_summary` field.
**Acceptance Criteria:**
- The `incident_summary` field is populated for incidents with raw descriptions > 2000 characters
- The reasoning trace references specific extracted signals, not the full raw text
- Signal extraction retains accuracy-critical information (error codes, service names, metric values)
- The `incident_summary` field uses structured markdown with the following labelled sections in order:
  1. **Error Code:** `<error code or "N/A">`
  2. **Service:** `<primary affected service name>`
  3. **Primary Signal:** `<one-sentence description of the most diagnostic signal>`
  - Additional sections (e.g. **Affected Layer**, **Environment**) may be appended but the three sections above are mandatory
- Plain unstructured prose is not a valid `incident_summary` format
**Source:** quirks.md Q-008

### FR-065: HITL Dashboard Minimum Display Content
**EARS:** WHEN the HITL dashboard presents an incident in PENDING_APPROVAL state to a human responder, the system SHALL display all of the following information before the responder can take any action.
**Acceptance Criteria:**
- The following fields are displayed for every incident requiring HITL review:
  - **Classification output**: severity, urgency, category, and classification confidence score
  - **Diagnosis output**: most likely root cause, affected layer, top hypotheses (up to 3), and diagnosis confidence score
  - **Recommendation output**: recommended actions (priority-ordered), rollback option (if applicable), runbook reference, and recommendation confidence score
  - **Routing assignment**: target team, escalation level, escalation mode, and routing confidence
  - **Reasoning traces**: classification reasoning, diagnosis reasoning, and recommendation reasoning (each displayed as a collapsible or scrollable section)
  - **Incident metadata**: incident ID, source, service, environment, and timestamp
- No approve/override/escalate action button is rendered until all mandatory fields above are loaded and displayed
- All mandatory fields SHALL be rendered and interactive within **3 seconds** of HITL_GATE entry; this applies to both blocking (Sev0) and non-blocking (Sev1) HITL modes
- Fields that are unavailable due to agent failure are shown with a clearly labelled "Unavailable" indicator (not hidden or left blank)
- Collapsible reasoning trace sections SHALL carry `aria-expanded` and `aria-controls` attributes so that their expanded/collapsed state is communicated to screen readers (WCAG 2.1 SC 4.1.2)
- Confidence scores SHALL be displayed with a categorical label alongside the raw float value: `< 0.5` = **Low**, `0.5–0.79` = **Medium**, `≥ 0.8` = **High** (e.g. "0.72 — Medium")
- Confidence scores in the range `[0.5, 0.7)` SHALL be displayed with a distinct visual indicator (e.g. an amber warning icon or "⚠" suffix) alongside the "Medium" label to signal to responders that the score is below the 0.7 signal-quality threshold referenced in FR-009, even though it exceeds the 0.5 HITL escalation threshold; this ensures the two distinct thresholds (0.5 for HITL trigger, 0.7 for signal quality) are both visible to the responder without relying solely on prose
**Source:** azure_agent_runtime_architecture.md §3.6; constitution.md §5 and §6; process-flow.md State Machine

---

### FR-066: Notification Event Contract for HITL and Triage Decisions
**EARS:** WHEN the orchestrator completes a triage decision OR triggers a HITL gate OR a HITL timeout occurs, the system SHALL emit a structured notification event to a notification bus; the delivery of that event to on-call engineers is out of scope for this phase.
**Acceptance Criteria:**
- The system emits a `Triage_Decision_Completed` notification event when an incident reaches COMPLETE state; the event payload includes: `incident_id`, `priority`, `target_team`, `escalation_level`, `triage_outcome`, and `timestamp`
- The system emits a `HITL_Review_Required` notification event when HITL_GATE is entered; the event payload includes: `incident_id`, `priority`, `escalation_level`, `hitl_mode` (blocking/non_blocking), and `dashboard_url`; the `dashboard_url` is constructed as `{DASHBOARD_BASE_URL}/incidents/{incident_id}` where `DASHBOARD_BASE_URL` is environment-configurable and read at runtime
- The system emits a `HITL_Timeout_Escalation` notification event on HITL timeout (per FR-046); the event payload includes: `incident_id`, `timeout_elapsed_seconds`, `new_escalation_level`
- All three notification events are published to Azure Event Hub on the `notification-events` topic
- **Delivery to on-call engineers** (SMS, PagerDuty, email, Teams/Slack) is explicitly **Out of Scope** for this phase and is deferred to Phase 9+
- The notification events are observable in the audit trail and queryable by `incident_id`
- **Correction event (preliminary superseded):** WHEN a Sev1 preliminary decision is superseded by a human override (per FR-042), a correction event SHALL be emitted on the `notification-events` topic; the payload is defined in FR-042 (`incident_id`, changed fields, `superseded_at`); this event is the fourth notification bus event type
- **Degraded mode event:** WHEN an incident completes via degraded mode (per FR-067), a `degraded_mode_activated` event SHALL be emitted on the `notification-events` topic; the payload is defined in FR-067; this event is the fifth notification bus event type
**Source:** process-flow.md Error/Fallback Paths; azure_agent_runtime_architecture.md §3.6; constitution.md §7 Observability

---

### FR-067: Degraded Mode Runtime Behaviour
**EARS:** WHEN the Routing Agent assigns escalation mode `degraded` to an incident, the system SHALL return the full triage result immediately without triggering HITL, and SHALL emit a `degraded_mode_activated` structured event to the audit log and notification bus so that operators are aware the incident completed without human review.
**Acceptance Criteria:**
- An incident assigned escalation mode `degraded` proceeds through HITL_GATE without triggering a human approval requirement, then advances to COMPLETE state; HITL_GATE is entered per the mandatory state sequence (FR-033) but evaluates to no-HITL and immediately passes through
- The full triage result — including classification, diagnosis, recommendation, and routing outputs — is assembled and returned to the caller before `degraded_mode_activated` is emitted
- The system emits a `degraded_mode_activated` structured event containing: `incident_id`, `priority`, `severity`, `urgency`, `target_team`, `escalation_level`, and `timestamp`; this event is published to Azure Event Hub on the `notification-events` topic alongside the `Triage_Decision_Completed` event (FR-066)
- The `degraded_mode_activated` event is recorded in the audit trail and queryable by `incident_id`
- If a `degraded` incident is also subject to a HITL override rule (e.g. FR-040 security rule or low-confidence rule), the HITL rule takes precedence and the incident enters HITL_GATE; the `degraded_mode_activated` event is NOT emitted in that case
- The decision record SHALL set `triage_outcome: "degraded_result"` for all incidents resolved through degraded mode; this allows downstream callers to distinguish a degraded-mode result from a fully successful triage outcome
- The `escalation_mode: degraded` value appears in `decision.schema.json` (the Cosmos DB decision record); it does NOT appear in the `Triage_Decision_Completed` notification event payload defined by FR-066 — that event's payload is governed exclusively by FR-066 and FR-039
**Source:** FR-026 (escalation mode assignment); FR-041 (blocking mode — Sev0 HITL); FR-042 (non_blocking mode — Sev1 HITL); FR-040 (HITL trigger rules); FR-066 (notification event contract); constitution.md §7 Observability

---

## Non-Functional Requirements

### NFR-001: End-to-End Triage Latency
**Category:** Performance
**Statement:** The system SHALL complete the full triage pipeline (INGEST through ROUTE, excluding HITL wait time) in under 2 seconds for 95% of incidents.
**Acceptance Criteria:**
- p95 end-to-end latency measured across 100+ evaluation incidents is < 2000ms
- Latency is measured from Event Hub message receipt to HTTP response dispatch
- Latency metrics are tracked in Azure Application Insights and surfaced in evaluation reports

### NFR-002: Per-Agent Latency
**Category:** Performance
**Statement:** Each individual agent execution SHALL complete within 500ms (Classification, Diagnosis, Recommendation); Routing Agent SHALL complete within 200ms.
**Acceptance Criteria:**
- p95 Classification Agent latency < 500ms
- p95 Diagnosis Agent latency < 500ms
- p95 Recommendation Agent latency < 500ms
- p95 Routing Agent latency < 200ms
- Per-agent latency is logged with every agent execution (see FR-055)

### NFR-003: Severity Classification Accuracy
**Category:** Reliability
**Statement:** The system SHALL achieve >= 85% severity classification accuracy on the synthetic evaluation dataset.
**Acceptance Criteria:**
- Evaluation pipeline reports classification accuracy >= 0.85 across all 100+ labelled incidents
- CI gate fails the build if accuracy drops below 0.85 (see FR-050)
- Accuracy is re-measured after every code change to the Classification Agent

### NFR-004: Root Cause Diagnosis Accuracy
**Category:** Reliability
**Statement:** The system SHALL achieve >= 70% root cause correctness on the synthetic evaluation dataset.
**Acceptance Criteria:**
- Evaluation pipeline reports diagnosis accuracy >= 0.70 using the scoring rules in scoring_methodology.md
- CI gate fails the build if accuracy drops below 0.70 (see FR-051)
- Semantic equivalence scoring is applied where exact string match would unfairly penalise correct answers

### NFR-005: Schema Compliance
**Category:** Reliability
**Statement:** The system SHALL achieve 100% schema compliance — zero agent outputs SHALL propagate without passing Pydantic schema validation.
**Acceptance Criteria:**
- Schema validation failures in the evaluation pipeline count of 0 to pass CI gate
- No raw LLM output is ever returned to any caller or downstream state
- Schema compliance rate is tracked and reported per evaluation run

### NFR-006: Explicit Fallback for Every Failure Mode
**Category:** Reliability
**Statement:** The system SHALL have an explicitly defined and implemented fallback path for every agent failure mode, with no silent failures permitted.
**Acceptance Criteria:**
- Each of the four agents has a documented and tested fallback path (see FR-038, FR-039)
- Fallback activations are logged and observable
- Zero unhandled exceptions propagate to the caller — every failure produces a structured error response

### NFR-007: Credential Security — No Hardcoded Secrets
**Category:** Security
**Statement:** The system SHALL use Azure Managed Identity for all service-to-service authentication; no credentials, API keys, or connection strings SHALL be hardcoded in source code or configuration files.
**Acceptance Criteria:**
- Static analysis confirms no credential patterns in source code
- All Azure service connections use Managed Identity tokens
- Secrets rotation does not require code changes

### NFR-008: Immutable Audit Log
**Category:** Security
**Statement:** The system SHALL store all decision audit trails in immutable storage with a retention lock that prevents deletion or modification.
**Acceptance Criteria:**
- Audit logs are stored in Azure Blob Storage with immutability policy enabled
- Override records, HITL decisions, and schema failure logs are all stored in audit storage
- Audit log records cannot be deleted through the application's normal code paths

### NFR-009: Role-Based HITL Access
**Category:** Security
**Statement:** The system SHALL enforce role-based access control on the HITL dashboard so that only authorised responders can approve, override, or escalate incidents.
**Acceptance Criteria:**
- Unauthenticated users cannot access HITL decision endpoints
- HITL actions are associated with the authenticated responder identity in the audit trail
- Azure role assignments control access to the HITL web application

### NFR-010: Full Decision Observability
**Category:** Observability
**Statement:** Every triage decision SHALL be fully traceable from raw incident input through each agent output to the final decision record without gaps.
**Acceptance Criteria:**
- Given any `incident_id`, an operator can retrieve the complete decision trace from Cosmos DB
- The trace covers: raw input, classification, diagnosis, recommendation, routing, HITL outcome (if any), final decision
- No state transition or agent call occurs without a corresponding log entry

### NFR-011: Stateless Agent Design
**Category:** Scalability
**Statement:** All agent execution functions SHALL be stateless — they SHALL NOT read from or write to persistent storage directly and SHALL derive all outputs from their structured input alone.
**Acceptance Criteria:**
- Agent functions have no direct database connections
- Agent outputs are identical for identical inputs (deterministic given same LLM configuration)
- Horizontal scaling of agent execution does not require coordination between instances

### NFR-012: Event Hub Buffering for Ingestion
**Category:** Scalability
**Statement:** The system SHALL use Azure Event Hub as the incident ingestion buffer to decouple signal producers from the triage pipeline and absorb traffic spikes.
**Acceptance Criteria:**
- All incident signals enter the system via Event Hub
- Event Hub consumer group is configured for the normaliser function
- Backpressure from the triage pipeline does not cause data loss at ingest

### NFR-013: Durable Functions for State Persistence
**Category:** Scalability
**Statement:** The orchestration layer SHALL use Azure Durable Functions to persist state machine state, enabling resumption after HITL gates, retries, and infrastructure restarts.
**Acceptance Criteria:**
- Durable Function orchestration history is persisted to Azure Storage
- An incident in PENDING_APPROVAL state survives an Azure Function host restart
- State machine can be resumed from any completed state checkpoint

### NFR-014: Testability at Every Phase
**Category:** Testability
**Statement:** Every agent and orchestrator behaviour SHALL be testable in isolation against ground truth using the synthetic dataset, without requiring live Azure services.
**Acceptance Criteria:**
- Each agent can be invoked with a mock input and its output validated against ground truth in a unit test
- The evaluation pipeline can run locally against the synthetic dataset
- CI pipeline executes the full evaluation suite on every pull request

### NFR-015: HITL Dashboard Accessibility
**Category:** Accessibility
**Statement:** The HITL dashboard SHALL conform to WCAG 2.1 Level AA accessibility standards to ensure that human responders with disabilities can review and act on incidents without barriers.
**Acceptance Criteria:**
- All interactive controls (approve, override, escalate buttons; form inputs) are operable via keyboard navigation without requiring a mouse
- All text and UI components meet the WCAG 2.1 Level AA colour contrast ratio requirements (minimum 4.5:1 for normal text, 3:1 for large text and UI components)
- All non-text content (icons, status indicators, confidence gauges) has a text alternative accessible to screen readers
- The dashboard is navigable with common screen readers (NVDA, JAWS on Windows; VoiceOver on macOS; TalkBack on Android; VoiceOver on iOS); focus order follows the logical reading order of the incident review flow; mobile screen reader support ensures on-call engineers can take HITL actions from mobile devices
- WCAG 2.1 Level AA compliance is verified during the HITL dashboard UI acceptance testing phase; violations are treated as blocking defects
- Automated accessibility scanning using **axe-core** (or an equivalent tool with equivalent rule coverage) SHALL be executed on every pull request that modifies the HITL dashboard codebase, not only on release builds; this ensures accessibility regressions are caught before merge and not only at release time; zero critical or serious violations is a required pass criterion and any such violation blocks the pull request merge
**Source:** WCAG 2.1 Level AA; FR-065

---

## Out of Scope

- Executing automated remediation actions on infrastructure or application systems
- Modifying infrastructure configuration or deploying code changes autonomously
- Sending alerts or notifications to external systems (Phase 9+) — the system emits notification events (FR-066) but delivery to on-call engineers via SMS, PagerDuty, email, Teams, or Slack is deferred to Phase 9+
- Integrating with ticketing systems such as Jira or ServiceNow (Phase 9+)
- Correlating or deduplicating incidents across multiple concurrent events (Phase 9+)
- Multi-product incident correlation across organisational boundaries
- Replacing human incident responders — the system is an AI-assisted first pass only
- Real-time production integration in early build phases (Phase 1–5)
- Providing a conversational or chat-style interface
- Generic conversational AI or assistant functionality
- Active learning or adaptive prompt tuning from HITL overrides (Phase 9 optional)
- Post-completion corrections — overriding or correcting a triage decision after the incident has reached COMPLETE state (applies to P3/P4 incidents that bypassed HITL_GATE); out of scope for this phase

---

## Traceability Matrix

| Stakeholder | Requirement IDs |
|---|---|
| SRE / DevOps Engineer | FR-001, FR-002, FR-003, FR-004, FR-006, FR-007, FR-008, FR-009, FR-010, FR-013, FR-014, FR-015, FR-016, FR-019, FR-020, FR-021, FR-022, NFR-001, NFR-002, NFR-006 |
| Incident Commander | FR-011, FR-030, FR-031, FR-032, FR-040, FR-041, FR-042, FR-043, FR-044, FR-045, FR-046, FR-054, FR-058, FR-065, NFR-008, NFR-009, NFR-010, NFR-015, FR-067 |
| Platform Engineering Team | FR-001, FR-005, FR-033, FR-034, FR-035, FR-036, FR-037, FR-038, FR-039, FR-066, NFR-005, NFR-006, NFR-007, NFR-011, NFR-012, NFR-013, NFR-014, FR-067 |
| Support Operations Team | FR-022, FR-024, FR-025, FR-026, FR-027, FR-029, NFR-001, NFR-002 |
| Security Operations Team | FR-028, FR-062, NFR-007, NFR-008, NFR-009 |
| Engineering Leadership | FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053, NFR-003, NFR-004, NFR-005, NFR-014 |
| On-Call Engineer (L1/L2/L3) | FR-006, FR-007, FR-008, FR-011, FR-012, FR-019, FR-020, FR-024, FR-025, FR-026, FR-027, FR-043, FR-059, FR-060, FR-061, FR-062, FR-063, FR-064, FR-065, FR-066, NFR-015, FR-067 |

---

## Critique Log

### 2026-06-23 — requirements — Party Mode
**Perspectives:** Business Analyst, User Researcher, Domain Expert, Accessibility Advocate

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Business Analyst | FR-025 uses priority as Routing Agent input, but FR-030 says priority is computed by the orchestrator when assembling the final decision; FR-033 execution sequence (CLASSIFY→DIAGNOSE→RECOMMEND→ROUTE) contains no explicit priority-computation step, leaving the ordering ambiguous. Add a requirement or clarify FR-030 that the orchestrator computes priority from severity×urgency immediately after CLASSIFY and passes it to the Routing Agent as input. | medium |
| 2 | Business Analyst | FR-046 HITL timeout references "the configured timeout period" with no measurable default or NFR specifying the duration. Amend FR-046 or add an NFR with a specific default (e.g. 15 min Sev0 / 30 min Sev1) and require it to be environment-configurable. | medium |
| 3 | Business Analyst | Traceability matrix omits FR-011 (Low Confidence HITL), FR-031, FR-032, FR-040 from the Incident Commander row; these directly serve the Commander's stated concern of "correct escalation decisions; human override capability." | low |
| 4 | User Researcher | No requirement specifies what information is displayed to the human responder in the HITL dashboard before they approve/override/escalate. Add an FR for minimum HITL display content: classification output, diagnosis, recommendation, routing assignment, confidence scores, and reasoning traces. | medium |
| 5 | User Researcher | No FR covers how on-call engineers are notified of new triage decisions or HITL requests; FR-046 mentions escalating to the next-level responder on timeout but never specifies the delivery channel. Add an FR or explicit Out of Scope entry for notification delivery. | medium |
| 6 | User Researcher | FR-042 returns a preliminary decision for Sev1 HITL before human review completes, but no requirement addresses what happens if the on-call engineer acts on the preliminary before a human override arrives. Add an acceptance criterion that a human override always supersedes any action taken on the preliminary decision. | low |
| 7 | Domain Expert | FR-025 acceptance criteria state "P2 incidents receive escalation level L2 or higher" and "P3 and P4 incidents receive L1 or L2" — both are non-deterministic ranges. For a deterministic decision system (constitution Rule 3) every P-level must map to exactly one escalation level. Replace range expressions with a full deterministic mapping table. | high |
| 8 | Domain Expert | FR-030 priority matrix describes Sev2 as "P2/P3" and Sev3 as "P3/P4" without specifying which urgency values produce which priority. 10 of the 16 cells in the 4×4 severity×urgency matrix are undefined. Since priority drives HITL (FR-031, FR-032, FR-040), every cell must be explicitly mapped. Add a complete 16-cell matrix to FR-030 acceptance criteria. | high |
| 9 | Domain Expert | FR-006 defines Sev0 as covering "active security breach" and FR-028/FR-062 mandate security routing for any security indicator regardless of severity; but no requirement guides the Classification Agent on how to assign severity to a security incident that has not yet caused service outage (e.g. reconnaissance, credential exposure without impact). Clarify how security incidents are severity-classified independently of the security routing override. | medium |
| 10 | Accessibility Advocate | No NFR addresses accessibility for the HITL dashboard UI. Add an NFR requiring WCAG 2.1 Level AA compliance for keyboard navigation, colour contrast, and screen reader support. | low |
| 11 | Accessibility Advocate | FR-064 requires `incident_summary` to be populated for long incidents but does not specify the output format (plain text, markdown, or structured key-value). Engineers under Sev0 pressure need scannable structure. Amend FR-064 acceptance criteria to specify the required format. | low |
| 12 | Accessibility Advocate | FR-046 HITL timeout escalation produces no specified notification event for the next-level responder; a silent state transition leaves the incident unattended if the responder is not watching the dashboard. Add to FR-046 acceptance criteria that a notification event is emitted on timeout, even if the delivery channel is deferred to a later phase. | medium |

**Resolution:** addressed 2026-06-23 — all 12 findings resolved

### 2026-06-23 — requirements — Party Mode (run 2)
**Perspectives:** Business Analyst, User Researcher, Domain Expert, Accessibility Advocate

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Business Analyst | FR-053 states regression is flagged when score decreases "greater than a configurable threshold" but defines no default threshold value — violates measurability rule. Add a default (e.g. 0.05 / 5 percentage points) and require it to be environment-configurable via a named key. | medium |
| 2 | Business Analyst | FR-066 `HITL_Review_Required` event payload includes `dashboard_url` but no FR or NFR defines how this URL is constructed or where the base URL originates. Add to FR-066 or FR-065 that `dashboard_url = {DASHBOARD_BASE_URL}/incidents/{incident_id}` and `DASHBOARD_BASE_URL` is environment-configurable. | medium |
| 3 | Business Analyst | FR-043 acceptance criteria say "Override replaces one or more agent outputs" with no constraint on which fields may be changed — leaves open overriding `incident_id`, `timestamp`, or other immutable fields. Add an acceptance criterion bounding the overridable set to: severity, urgency, category, target_team, escalation_level, escalation_mode. | medium |
| 4 | User Researcher | FR-065 defines what the HITL dashboard must display but sets no loading/response time requirement. For blocking Sev0 HITL, dashboard load time directly extends decision delay. Add an acceptance criterion that all mandatory fields SHALL be rendered and interactive within 3 seconds of HITL_GATE entry. | medium |
| 5 | User Researcher | FR-042 marks superseded preliminary decisions in the audit trail, but no requirement covers how downstream consumers who already acted on the preliminary are informed of the override. Add an acceptance criterion that a correction event is emitted on the notification bus when a preliminary decision is superseded. | low |
| 6 | User Researcher | FR-043 defines approve and escalate actions but requires no confirmation step before irreversible actions on P1 incidents. Add an acceptance criterion that approve and escalate actions require explicit confirmation (e.g., secondary dialog or typed acknowledgement) for P1 incidents. | low |
| 7 | Domain Expert | FR-026 defines four escalation modes (blocking, non_blocking, degraded, autonomous) and states "`escalation_mode` is always populated," but acceptance criteria only cover Sev0, Sev1+Critical/High, and non-production. Sev1+Medium/Low production, Sev2 production, Sev3 production have no defined escalation mode; `degraded` is never assigned to any case. Complete FR-026 with a full mapping for all severity/urgency/environment combinations. | high |
| 8 | Domain Expert | FR-030 priority matrix assigns Sev3+Critical = P3; FR-040 states P3 non-security incidents bypass HITL. A Critical-urgency Sev3 incident completes without human review — this may be intentional but is never explicitly acknowledged. Add a statement to FR-030 or FR-040 confirming Sev3+Critical bypassing HITL is by design, or reconsider the matrix cell. | medium |
| 9 | Domain Expert | FR-038 applies a Sev1+High fallback classification but does not explicitly state whether the PRIORITY_COMPUTE step (FR-033) runs on the fallback values. Add to FR-038 that the orchestrator SHALL compute priority from the fallback classification (Sev1+High = P1 per FR-030) before evaluating HITL_GATE, ensuring the fallback path uses the same priority-compute flow as the normal path. | low |
| 10 | Accessibility Advocate | NFR-015 states WCAG compliance is "verified during acceptance testing" but specifies no tool, scan coverage, or numeric pass/fail criterion — making it unverifiable as a gate. Add an acceptance criterion requiring automated accessibility scanning (e.g., axe-core) on every HITL dashboard build with zero critical/serious violations as a release gate. | medium |
| 11 | Accessibility Advocate | FR-065 requires reasoning traces as collapsible sections; without `aria-expanded` and `aria-controls` attributes these fail WCAG 2.1 SC 4.1.2 (Name, Role, Value). Add to FR-065 or NFR-015 that collapsible sections SHALL carry `aria-expanded` and `aria-controls` so state is communicated to screen readers. | low |
| 12 | Accessibility Advocate | FR-065 requires confidence scores to be displayed; raw floats (e.g. 0.72) convey no inherent meaning and colour-coding alone violates WCAG 1.4.1. Add to FR-065 that confidence scores SHALL include a categorical label (Low/Medium/High with defined thresholds: < 0.5 = Low, 0.5–0.79 = Medium, ≥ 0.8 = High) alongside the raw value. | low |

**Resolution:** addressed 2026-06-23 — all 12 findings resolved

### 2026-06-23 — requirements — Party Mode (run 3)
**Perspectives:** Business Analyst, User Researcher, Domain Expert, Accessibility Advocate

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Business Analyst | FR-066 appears before FR-065 in the document, breaking sequential numbering. Reorder so FR-065 precedes FR-066. | low |
| 2 | Business Analyst | FR-039 routing fallback is silent on whether FR-066 notification events are still emitted for fallback-routed incidents. Add an acceptance criterion that `Triage_Decision_Completed` is still emitted for fallback-routed incidents with `routing_fallback: true` in the payload. | low |
| 3 | User Researcher | FR-043 bounds overridable fields to include severity and urgency, but specifies no cascade: overriding severity/urgency changes the priority (FR-030 matrix) and potentially the HITL requirement (FR-040). Add an acceptance criterion that when severity or urgency is overridden, the orchestrator SHALL recompute priority and re-evaluate HITL rules before finalising the decision record. | medium |
| 4 | User Researcher | FR-046 defines timeout defaults for Sev0 and Sev1 and "P2 low-confidence HITL" but not for security-triggered HITL at Sev2/Sev3 severity (FR-040 triggers HITL for all security incidents regardless of priority). Add a third timeout default and config variable (e.g. `HITL_TIMEOUT_SECURITY_MINUTES`, default 30 min) for security-triggered HITL. | medium |
| 5 | Domain Expert | FR-026 assigns `degraded` mode to all Sev2 production incidents, but unlike `blocking` (FR-041) and `non_blocking` (FR-042), there is no FR defining `degraded` mode's runtime behaviour — an implementer cannot determine whether it returns a result, triggers HITL, or emits any event. Add a new FR specifying `degraded` mode behaviour (e.g. full result returned immediately without HITL, with a `degraded_mode_activated` alert logged to observability). | high |
| 6 | Domain Expert | Sev1+Medium/Low = P2 per FR-030; P2 does not trigger HITL unless confidence < 0.5 or security (FR-040); but FR-026 assigns escalation mode `non_blocking` to Sev1 for all urgency levels including Medium/Low — implying a parallel human review that never starts. Clarify whether `non_blocking` is assigned only when HITL is actually triggered, or redefine the Sev1+Medium/Low mapping to a mode consistent with no-HITL (e.g. `degraded`). | medium |
| 7 | Accessibility Advocate | NFR-015 requires axe-core scan "on every HITL dashboard build" but does not specify this means every PR — a regression could be merged before scanning. Clarify that the axe-core scan runs on every pull request that modifies HITL dashboard code, not only release builds. | low |
| 8 | Accessibility Advocate | FR-043 requires a P1 confirmation dialog but no requirement specifies that the dialog itself must be accessible (role="dialog", aria-modal="true", focus trap). A non-accessible modal would fail WCAG 2.1 SC 4.1.2. Add to FR-043 or NFR-015 that the confirmation dialog SHALL implement role="dialog", aria-modal="true", and a logical focus trap. | low |

**Resolution:** addressed 2026-06-23 — all 8 findings resolved

### 2026-06-23 — requirements — Party Mode (run 5)
**Perspectives:** Business Analyst, User Researcher, Domain Expert, Accessibility Advocate

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Business Analyst | FR-012 states "Non-production incidents receive urgency of Low or Medium" — a two-value range that is non-deterministic. For a system required to behave deterministically (constitution §3), the Classification Agent has no rule for choosing between Low and Medium. Clarify whether the urgency cap overrides to exactly `Low` unconditionally, or whether the normally-computed urgency is retained when it falls at or below Medium and overridden only when it exceeds Medium. State one deterministic rule. | low |
| 2 | Business Analyst | The `triage_outcome` field enumeration is incomplete. FR-042 defines `pending_human_review`, FR-063 defines `validation_failure`, and FR-067 defines `degraded_result`. No FR defines the value for: (a) an incident that advances to COMPLETE after a human approves it in HITL (FR-045 specifies persistence but not the outcome value); (b) a P3/P4 non-security incident that bypasses HITL_GATE and reaches COMPLETE directly. Add to FR-045 that WHEN a human approves and the incident advances to COMPLETE, `triage_outcome` SHALL be set to a specified value (e.g. `completed`), and add a corresponding value for automatic P3/P4 completion. | low |
| 3 | User Researcher | FR-067 states "proceeds to COMPLETE state without entering HITL_GATE." FR-033 states "No state is skipped in normal processing flow" with HITL_GATE in the mandatory sequence. These directly contradict. The intent is that HITL_GATE is entered but immediately passes through without triggering approval — not that it is skipped entirely. Reword FR-067 to "proceeds through HITL_GATE without triggering a human approval requirement" to align with FR-033's no-skip rule. | low |
| 4 | User Researcher | FR-066 is titled "Notification Event Contract for HITL and Triage Decisions" and defines exactly three events, but two additional notification bus events are defined outside it: the FR-042 correction event (emitted when a Sev1 preliminary decision is superseded) and FR-067's `degraded_mode_activated` event. An implementer reading FR-066 as the master contract would not discover these events. Add entries to FR-066 for both the FR-042 correction event and FR-067's `degraded_mode_activated` event with references back to their defining FRs, making FR-066 a complete index of all notification bus events. | medium |
| 5 | Domain Expert | FR-026's escalation mode update rule on HITL override specifies `non_blocking` for Sev1 and `blocking` for Sev0, but does not cover Sev2. A Sev2 security incident enters HITL via FR-040's security rule; its `escalation_mode` is `degraded` per the FR-026 table; the HITL override fires — but the rule provides no target mode for Sev2. An implementer has no guidance. Extend the FR-026 escalation mode update rule to cover Sev2: when a Sev2 incident enters HITL via a security or low-confidence override rule, the `escalation_mode` in the decision record SHALL be set to `non_blocking`. | medium |
| 6 | Domain Expert | FR-011 states the system SHALL escalate with `non_blocking` mode "regardless of the assigned severity" when confidence < 0.5. FR-041 states Sev0 HITL is always `blocking`. These conflict for a Sev0+low-confidence incident. Since Sev0 always computes to P1 (FR-030), FR-032 already mandates HITL unconditionally — FR-011's trigger is redundant for Sev0. Amend FR-011 to state that the `non_blocking` mode applies only when the confidence trigger is the sole basis for HITL escalation (priority P2 or lower); for P1 incidents, FR-041 and FR-032 govern the HITL mode and FR-011 acts as an additional trigger with no mode override. | medium |
| 7 | Accessibility Advocate | NFR-015 specifies screen reader compatibility with NVDA, JAWS on Windows, and VoiceOver on macOS, but omits mobile screen readers. On-call engineers frequently respond from mobile devices; Android TalkBack and iOS VoiceOver are the dominant mobile screen readers and are not covered. Add to NFR-015 that the HITL dashboard SHALL also be navigable with TalkBack on Android and VoiceOver on iOS. | low |
| 8 | Accessibility Advocate | FR-065 acceptance criteria include "responders should treat any score below 0.7 as potentially low-signal" — the only instance of lowercase "should" (ambiguous modal) in the document, violating the EARS no-ambiguity rule. Additionally, the note provides no visual affordance: a score of 0.65 is indistinguishable on screen from 0.75 (both labelled "Medium"). Change "should" to "SHALL" and add an acceptance criterion that confidence scores in the range `[0.5, 0.7)` SHALL be displayed with a distinct visual indicator (e.g. an amber warning icon) to distinguish them from scores at or above 0.7. | low |

**Resolution:** addressed 2026-06-23 — all 8 findings resolved

### 2026-06-23 — requirements — Party Mode (run 4)
**Perspectives:** Business Analyst, User Researcher, Domain Expert, Accessibility Advocate

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Business Analyst | FR-067 (Degraded Mode Runtime Behaviour) was added in the previous fix pass but does not appear in any row of the traceability matrix. Degraded mode directly affects Platform Engineering Team (system reliability), On-Call Engineer (receives a triage result without human review), and Incident Commander (mode determines whether human oversight occurred). Add FR-067 to those three stakeholder rows. | low |
| 2 | Business Analyst | FR-043 requires that when severity or urgency is overridden, "all recomputed fields are recorded in the audit trail alongside the override record." However, FR-044 acceptance criteria only list `incident_id`, `field_overridden`, `original_value`, `new_value`, `overridden_by`, `overridden_at` — the cascaded recomputation fields are absent. Add to FR-044 that when a severity or urgency override triggers priority recomputation per FR-043, the audit trail entry SHALL also include `recomputed_priority`, `previous_priority`, and `hitl_requirement_changed` (boolean). | medium |
| 3 | User Researcher | FR-067 defines the degraded mode execution path but never specifies what value is set on the `triage_outcome` field in the decision record. FR-042 specifies `pending_human_review` and FR-063 specifies `validation_failure`. Without a distinct value, a downstream caller cannot distinguish a degraded-mode result from a normal completed triage. Add to FR-067 acceptance criteria that the decision record SHALL set `triage_outcome: "degraded_result"` for all incidents resolved through degraded mode. | low |
| 4 | User Researcher | FR-043 correctly limits override actions to PENDING_APPROVAL state, meaning no override mechanism exists for P3/P4 incidents that bypassed HITL and went directly to COMPLETE. This scope boundary is never explicitly stated. The Out of Scope section does not mention post-completion corrections, leaving it ambiguous whether this is intentional design or an oversight. Add an explicit statement to the Out of Scope section or FR-043 that post-COMPLETE corrections are out of scope for this phase. | low |
| 5 | Domain Expert | FR-026 assigns `degraded` to Sev1+Medium and Sev1+Low. FR-067 correctly states HITL override rules take precedence. But when a Sev1+Medium low-confidence incident enters HITL (via FR-011/FR-040), the `escalation_mode` field in the routing output still reads `degraded` (from FR-026), while the actual execution follows the `non_blocking` path per FR-042. The decision record therefore carries a contradictory value. Add a requirement (to FR-026 or FR-067) that when a `degraded` mode incident is escalated to HITL by an override rule, the `escalation_mode` in the decision record is updated to reflect the actual execution mode (`non_blocking` for Sev1, `blocking` for Sev0). | medium |
| 6 | Domain Expert | FR-067 states: "The `escalation_mode: degraded` value appears in `decision.schema.json` and in the `Triage_Decision_Completed` event payload." However, FR-066 defines that event's payload as: `incident_id`, `priority`, `target_team`, `escalation_level`, `triage_outcome`, and `timestamp` — `escalation_mode` is not included. The two FRs are contradictory: an implementer following FR-066 would not emit `escalation_mode`; one following FR-067 would. Resolve by either adding `escalation_mode` to the FR-066 payload definition, or rewording FR-067 to state the value appears in `decision.schema.json` only and not in the notification event. | medium |
| 7 | Accessibility Advocate | FR-065 defines confidence display labels as `< 0.5` = Low, `0.5–0.79` = Medium, `≥ 0.8` = High. FR-009 states low-signal incidents produce confidence scores below 0.7. A score of 0.65 is labelled "Medium" on the dashboard yet the system treats it as below the low-signal threshold. An on-call responder making a time-critical override decision may not realise the system considers this a low-confidence signal. Either align the Medium/High boundary in FR-065 to 0.7 to match FR-009, or add a note in FR-065 that the label thresholds are for human readability orientation only and do not define the 0.5 HITL trigger threshold or the 0.7 signal-quality threshold. | low |
| 8 | Accessibility Advocate | FR-043 now requires the P1 confirmation dialog to implement `role="dialog"`, `aria-modal="true"`, and a logical focus trap. Focus trapping governs where focus goes while the dialog is open; WCAG 2.4.3 (Focus Order) additionally requires that when the dialog closes (confirmed or cancelled), focus returns to the triggering element. Without this, keyboard users lose their position in the dashboard. Add to FR-043 or NFR-015 that when the P1 confirmation dialog is dismissed, focus SHALL return to the triggering action button. | low |

**Resolution:** addressed 2026-06-23 — all 8 findings resolved

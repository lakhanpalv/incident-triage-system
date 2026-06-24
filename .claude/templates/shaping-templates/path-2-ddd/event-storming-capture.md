---
template: event-storming-capture
version: 1.0
owner: Zoya (Product Manager)
phase: shaping
trace: REQ-F-009, REQ-F-011, TASK-016
description: >
  Event Storming Capture template for Path 2 (Domain-Driven) shaping.
  Captures the structured output of a facilitated event-storming session:
  domain events, commands, aggregates, policies, external systems, hot spots,
  bounded context identification, and context map. This is the FIRST document
  in Path 2 — it translates workshop artifacts into a format that Zoya and Paulo
  can use to generate the domain model. Structured capture format derived from
  HOW-TO-DDD.md section 6.
  Reference: .claude/docs/HOW-TO-DDD.md
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{session_date}}"
  - "{{facilitator}}"
  - "{{participants}}"
  - "{{event_name}}"
  - "{{command_name}}"
  - "{{aggregate_name}}"
  - "{{policy_name}}"
  - "{{external_system_name}}"
  - "{{bounded_context_name}}"
---

<!-- TRACE: REQ-F-009, REQ-F-011, TASK-016, TC-017 -->

# Event Storming Capture: {{initiative_name}}

**Date:** {{date}}
**Session Date:** {{session_date}}
**Facilitator:** {{facilitator}}
**Participants:** {{participants}}
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}

---

## 1. Event Storming Overview

<!--
  Event Storming is a collaborative workshop technique (Alberto Brandolini) that
  maps a business domain by exploring what happens (events) rather than what
  data exists. Participants place color-coded sticky notes on a timeline to
  build a shared understanding of the domain.

  Color/Sticky Note Legend:

  | Color        | Concept          | Meaning                                                        |
  |--------------|------------------|----------------------------------------------------------------|
  | Orange       | Domain Event     | Something that happened in the domain (past tense verb phrase). |
  | Blue         | Command          | An intent to make something happen (imperative verb phrase).    |
  | Yellow       | Actor            | A person or role that issues a command.                        |
  | Pale Yellow  | Aggregate        | A cluster of domain objects treated as a transactional unit.   |
  | Lilac        | Policy           | Reactive logic — "when X happens, then Y should happen."       |
  | Pink         | External System  | A system outside the domain boundary (3rd party, legacy, etc.).|
  | Green        | Read Model       | A view or projection that an actor reads before issuing a command.|
  | Red          | Hot Spot         | An unresolved question, conflict, or area of confusion.        |

  This template captures the outputs of a completed event-storming session.
  The facilitator (human) leads the session; Zoya and Paulo consume these
  outputs to generate DDD artifacts.
-->

### Session Summary

<!--
  2-3 sentences describing what was explored, the scope of the domain
  covered, and any notable outcomes or surprises.
-->

{{session_summary}}

### Session Scope

<!--
  What parts of the business domain were covered?
  List the business processes or capabilities explored.
-->

| # | Business Process / Capability | Covered? |
|---|-------------------------------|----------|
| 1 | {{process_name}}              | Yes / Partial / No |
| 2 | {{process_name}}              | Yes / Partial / No |
| 3 | {{process_name}}              | Yes / Partial / No |

---

## 2. Timeline of Domain Events

<!--
  List domain events in CHRONOLOGICAL order as they emerged on the workshop
  timeline. This is the backbone of the event storm.

  Event Naming Conventions:
  - ALWAYS use past tense (something that HAS happened, not something that will happen)
  - Use business language, not technical language
    Good:  "Order Placed", "Payment Authorized", "Shipment Dispatched"
    Bad:   "CreateOrderCommand Executed", "POST /orders called", "DB row inserted"
  - Each event name should be self-explanatory to a domain expert
  - Avoid generic names like "Data Updated" — be specific about WHAT changed and WHY

  The Triggered By column captures what caused this event:
  - A Command (blue) issued by an Actor (yellow)
  - A Policy (lilac) reacting to a previous event
  - An External System (pink) sending a notification
  - Time-based trigger ("Every day at midnight", "After 30 minutes")
-->

| # | Event Name (Past Tense) | Triggered By | Aggregate | Bounded Context |
|---|-------------------------|--------------|-----------|-----------------|
| 1 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |
| 2 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |
| 3 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |
| 4 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |
| 5 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |
| 6 | {{event_name}} | {{trigger}} | {{aggregate_name}} | {{bounded_context_name}} |

<!--
  Add rows as needed. A typical event storm produces 20-100+ events.
  Group events by business process when the timeline is long.
-->

### Event Clusters

<!--
  During the session, events naturally cluster into groups that represent
  distinct business processes or subdomains. List the clusters here — these
  are early signals for bounded context boundaries.
-->

| Cluster Name | Events Included (by #) | Candidate Bounded Context |
|--------------|------------------------|---------------------------|
| {{cluster_name}} | #1, #2, #3 | {{bounded_context_name}} |
| {{cluster_name}} | #4, #5, #6 | {{bounded_context_name}} |

---

## 3. Commands

<!--
  Commands represent INTENT — an actor or system wants to make something happen.
  Unlike events (which are facts about the past), commands can be rejected if
  preconditions are not met.

  How to distinguish commands from events:
  - Command: "Place Order" (imperative — this might fail)
  - Event: "Order Placed" (past tense — this DID happen)
  - A command, when accepted, produces one or more domain events
  - A command, when rejected, produces an error/exception event

  Every command should have clear preconditions (what must be true for the
  command to succeed) and postconditions (what events are emitted on success).
-->

| Command Name | Actor | Target Aggregate | Preconditions | Postconditions (Events) |
|--------------|-------|------------------|---------------|-------------------------|
| {{command_name}} | {{actor}} | {{aggregate_name}} | {{preconditions}} | {{event_name}}, {{event_name}} |
| {{command_name}} | {{actor}} | {{aggregate_name}} | {{preconditions}} | {{event_name}} |
| {{command_name}} | {{actor}} | {{aggregate_name}} | {{preconditions}} | {{event_name}} |
| {{command_name}} | {{actor}} | {{aggregate_name}} | {{preconditions}} | {{event_name}} |

### Rejected Command Scenarios

<!--
  List known scenarios where commands are rejected.
  These become important for error-handling requirements later.
-->

| Command | Rejection Condition | Error Event / Outcome |
|---------|--------------------|-----------------------|
| {{command_name}} | {{rejection_condition}} | {{error_event}} |
| {{command_name}} | {{rejection_condition}} | {{error_event}} |

---

## 4. Aggregates

<!--
  Aggregates are transactional consistency boundaries. Everything inside an
  aggregate is guaranteed to be consistent after a command completes.

  Guidelines for identifying aggregate boundaries:
  - An aggregate enforces business rules (invariants) that MUST be checked
    within a single transaction
  - If two entities must ALWAYS be consistent with each other, they belong
    in the same aggregate
  - If two entities can be EVENTUALLY consistent, they belong in different
    aggregates (use domain events to synchronize)
  - Keep aggregates small — large aggregates cause contention and scaling issues
  - Each aggregate has a single root entity through which all external access occurs
  - Only the aggregate root is referenced by ID from outside the aggregate
-->

| Aggregate Name | Invariants (Business Rules) | Commands Accepted | Events Emitted | Bounded Context |
|----------------|----------------------------|-------------------|----------------|-----------------|
| {{aggregate_name}} | {{invariant_description}} | {{command_name}}, {{command_name}} | {{event_name}}, {{event_name}} | {{bounded_context_name}} |
| {{aggregate_name}} | {{invariant_description}} | {{command_name}} | {{event_name}} | {{bounded_context_name}} |
| {{aggregate_name}} | {{invariant_description}} | {{command_name}} | {{event_name}} | {{bounded_context_name}} |

### Aggregate Relationship Notes

<!--
  Document relationships between aggregates:
  - Which aggregates reference each other by ID (not by direct object reference)?
  - Which aggregates communicate via domain events?
  - Are there any aggregate pairs that are suspiciously tightly coupled
    (potential candidates for merging or re-boundary)?
-->

| Aggregate A | Aggregate B | Relationship | Notes |
|-------------|-------------|-------------|-------|
| {{aggregate_name}} | {{aggregate_name}} | References by ID / Event-based / None | {{notes}} |

---

## 5. Policies (Reactive Logic)

<!--
  Policies represent automated reactions: "When X happens, then Y should happen."
  They are the glue between events and commands — a policy listens for an event
  and issues a command in response.

  Policies often span bounded context boundaries. When a policy's triggering
  event comes from one context and its resulting command targets another context,
  this indicates an integration point that needs careful design (ACL, event bus,
  saga, etc.).

  Examples:
  - "When Order Placed, then Reserve Inventory" (cross-context: Ordering -> Inventory)
  - "When Payment Failed, then Cancel Order" (within context: Payments -> Ordering)
  - "When Shipment Dispatched, then Notify Customer" (cross-context: Fulfillment -> Notifications)
-->

| Policy Name | Triggered By (Event) | Action (Command) | Target Aggregate | Same Context? |
|-------------|---------------------|-------------------|------------------|---------------|
| {{policy_name}} | {{event_name}} | {{command_name}} | {{aggregate_name}} | Yes / No |
| {{policy_name}} | {{event_name}} | {{command_name}} | {{aggregate_name}} | Yes / No |
| {{policy_name}} | {{event_name}} | {{command_name}} | {{aggregate_name}} | Yes / No |

### Cross-Context Policies

<!--
  Policies that cross bounded context boundaries are architecturally significant.
  List them separately — these become integration requirements in design-spec.md.
-->

| Policy | Source Context | Target Context | Integration Pattern Needed |
|--------|---------------|----------------|---------------------------|
| {{policy_name}} | {{bounded_context_name}} | {{bounded_context_name}} | Event Bus / API Call / Saga / TBD |

---

## 6. External Systems

<!--
  External systems sit outside the domain boundary. They either provide data/events
  into the domain (inbound) or receive data/events from the domain (outbound).
  Each external system integration becomes an Anti-Corruption Layer (ACL) or
  Open Host Service (OHS) decision in the design phase.
-->

| System Name | Integration Point | Direction | Data Exchanged | Bounded Context |
|-------------|-------------------|-----------|----------------|-----------------|
| {{external_system_name}} | {{integration_point}} | In / Out / Bidirectional | {{data_description}} | {{bounded_context_name}} |
| {{external_system_name}} | {{integration_point}} | In / Out / Bidirectional | {{data_description}} | {{bounded_context_name}} |
| {{external_system_name}} | {{integration_point}} | In / Out / Bidirectional | {{data_description}} | {{bounded_context_name}} |

### External System Risks

<!--
  External systems introduce coupling and reliability risks. Note known concerns.
-->

| System | Risk | Impact on Domain |
|--------|------|-----------------|
| {{external_system_name}} | {{risk_description}} | {{impact_description}} |

---

## 7. Hot Spots

<!--
  Hot spots are the RED sticky notes — unresolved questions, disagreements,
  areas of confusion, or known unknowns that surfaced during the session.
  Hot spots MUST be addressed before bounded context boundaries are finalized.
  Unresolved hot spots create risk in every downstream artifact.
-->

| # | Description | Impact | Who Can Resolve | Status |
|---|-------------|--------|-----------------|--------|
| HS-1 | {{hotspot_description}} | {{impact_level}}: {{impact_detail}} | {{resolver}} | Open / In Progress / Resolved |
| HS-2 | {{hotspot_description}} | {{impact_level}}: {{impact_detail}} | {{resolver}} | Open / In Progress / Resolved |
| HS-3 | {{hotspot_description}} | {{impact_level}}: {{impact_detail}} | {{resolver}} | Open / In Progress / Resolved |

### Hot Spot Resolution Log

<!--
  Track resolution of hot spots here. When a hot spot is resolved, document
  the decision and who approved it. Unresolved hot spots block the DDD
  Artifact Review gate (HOW-TO-DDD.md section 8).
-->

| Hot Spot | Resolution | Decided By | Date |
|----------|-----------|------------|------|
| HS-1 | {{resolution_description}} | {{decider}} | {{resolution_date}} |

---

## 8. Bounded Context Canvas

<!--
  For each candidate bounded context identified during the session, fill out
  a canvas that summarizes its strategic characteristics. This section feeds
  directly into domain-model.md.

  Classification guide:
  - Core Domain: Where competitive advantage lives. High investment. Custom-built.
  - Supporting Subdomain: Necessary but not differentiating. Moderate investment.
  - Generic Subdomain: Commodity. Buy or use open source. Minimal custom code.

  Strategic role guide:
  - Execution: Runs business operations in real-time
  - Analysis: Provides insights and reporting
  - Engagement: Handles user-facing interactions
  - Compliance: Enforces regulatory and policy requirements
-->

### Context: {{bounded_context_name}}

| Attribute | Value |
|-----------|-------|
| **Classification** | Core Domain / Supporting Subdomain / Generic Subdomain |
| **Strategic Role** | Execution / Analysis / Engagement / Compliance |
| **Description** | {{context_description}} |
| **Key Aggregates** | {{aggregate_name}}, {{aggregate_name}} |
| **Upstream Dependencies** | {{upstream_context}} via {{pattern}} |
| **Downstream Dependencies** | {{downstream_context}} via {{pattern}} |
| **Key Domain Events (In)** | {{event_name}}, {{event_name}} |
| **Key Domain Events (Out)** | {{event_name}}, {{event_name}} |
| **Ubiquitous Language Terms** | {{term}}, {{term}}, {{term}} |
| **Key Business Rules** | {{rule_description}} |

<!--
  Repeat the canvas block above for each bounded context.
  Typical initiatives have 3-8 bounded contexts.
-->

### Context: {{bounded_context_name}}

| Attribute | Value |
|-----------|-------|
| **Classification** | Core Domain / Supporting Subdomain / Generic Subdomain |
| **Strategic Role** | Execution / Analysis / Engagement / Compliance |
| **Description** | {{context_description}} |
| **Key Aggregates** | {{aggregate_name}}, {{aggregate_name}} |
| **Upstream Dependencies** | {{upstream_context}} via {{pattern}} |
| **Downstream Dependencies** | {{downstream_context}} via {{pattern}} |
| **Key Domain Events (In)** | {{event_name}}, {{event_name}} |
| **Key Domain Events (Out)** | {{event_name}}, {{event_name}} |
| **Ubiquitous Language Terms** | {{term}}, {{term}}, {{term}} |
| **Key Business Rules** | {{rule_description}} |

---

## 9. Context Map

<!--
  The context map shows how bounded contexts relate to each other.
  This is a text-based representation — Paulo will produce a visual
  diagram during design-spec.md.

  Relationship types (from DDD strategic patterns):

  | Pattern              | Meaning                                                                 |
  |----------------------|-------------------------------------------------------------------------|
  | Upstream/Downstream  | One context (upstream) provides data/events; the other (downstream) consumes. |
  | Customer-Supplier    | Downstream context can negotiate with upstream about what it needs.      |
  | Conformist           | Downstream context accepts upstream's model as-is (no negotiation).     |
  | Anti-Corruption Layer| Downstream translates upstream's model to protect its own domain model. |
  | Open Host Service    | Upstream exposes a well-defined protocol/API for multiple consumers.    |
  | Published Language   | Shared data format (e.g., canonical events, standard schemas).          |
  | Shared Kernel        | Two contexts share a small, co-owned subset of the model.              |
  | Partnership          | Two contexts evolve together with mutual dependency.                    |
-->

### Context Relationships

| Context A (Upstream) | Context B (Downstream) | Relationship Type | Integration Mechanism | Notes |
|---------------------|----------------------|-------------------|----------------------|-------|
| {{bounded_context_name}} | {{bounded_context_name}} | Customer-Supplier / Conformist / ACL / OHS / Published Language / Shared Kernel / Partnership | Sync API / Async Events / Shared DB / File Transfer | {{notes}} |
| {{bounded_context_name}} | {{bounded_context_name}} | {{relationship_type}} | {{mechanism}} | {{notes}} |
| {{bounded_context_name}} | {{bounded_context_name}} | {{relationship_type}} | {{mechanism}} | {{notes}} |

### Context Map Diagram (Text)

<!--
  Draw a simple text-based map showing context relationships.
  Use arrows to indicate upstream/downstream flow.
  Annotate arrows with the relationship pattern.
  Example:

  [Ordering] --(Customer-Supplier)--> [Fulfillment]
       |                                    |
       |                                    v
       +-----(ACL)-----> [Payments]    [Shipping]
                              |             ^
                              +----(OHS)----+
-->

```
{{context_map_diagram}}
```

---

## 10. Next Steps

After event-storming-capture.md is reviewed and hot spots are addressed:

1. Proceed to `domain-model.md` (Zoya leads, Paulo validates bounded contexts)
2. Zoya generates detailed bounded context descriptions, ubiquitous language registries, and entity/value object definitions
3. Paulo validates context map relationships and identifies integration patterns
4. All unresolved hot spots (section 7) MUST be resolved before finalizing domain-model.md
5. DDD Facilitator and Domain Experts review this capture for accuracy before artifact generation begins

**Suggested commands:**
- `/critique event-storming-capture` -- adversarial review of the capture
- `/approve event-storming-capture` -- approve and proceed to domain model
- `/knowledge ADA conceptual blueprint` -- reference ADA patterns for context mapping

---

## 11. Self-Evaluation

<!--
  Zoya and Paulo complete this after the capture is finalized.
  Rate each dimension 1-5 (1 = poor, 5 = excellent).
-->

| Dimension | Rating (1-5) | Notes |
|-----------|-------------|-------|
| Event completeness (all business processes covered) | | |
| Event naming quality (past tense, business language) | | |
| Command-event traceability (every event has a trigger) | | |
| Aggregate boundary clarity (invariants well-defined) | | |
| Policy coverage (cross-context reactions captured) | | |
| External system identification (all integrations noted) | | |
| Hot spot resolution progress (% resolved) | | |
| Bounded context boundary confidence (clear clustering) | | |
| Context map relationship accuracy (patterns identified) | | |
| Domain expert validation (experts agree with capture) | | |

**Overall Confidence:** Low / Medium / High

**Gaps to Address Before domain-model.md:**

1. {{gap_description}}
2. {{gap_description}}
3. {{gap_description}}

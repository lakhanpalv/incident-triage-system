---
template: domain-model
version: 1.0
owner: Zoya (Product Manager)
phase: shaping
trace: REQ-F-009, REQ-F-011, TASK-016
description: >
  Domain Model template for Path 2 (Domain-Driven) shaping. This is the SECOND
  document in Path 2 — it builds on event-storming-capture.md to produce formal
  DDD artifacts: ubiquitous language registry, detailed bounded context specifications,
  context map with integration patterns, entity-relationship overview, domain service
  catalog, and cross-context concerns. Zoya leads with Paulo validating bounded
  contexts and integration patterns.
  Reference: .claude/docs/HOW-TO-DDD.md
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{event_storming_reference}}"
  - "{{bounded_context_name}}"
  - "{{term}}"
  - "{{entity_name}}"
  - "{{value_object_name}}"
  - "{{domain_service_name}}"
  - "{{event_name}}"
---

<!-- TRACE: REQ-F-009, REQ-F-011, TASK-016, TC-017 -->

# Domain Model: {{initiative_name}}

**Date:** {{date}}
**Author:** Zoya (Product Manager), validated by Paulo (Solutions Architect)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}
**Event Storming Capture:** {{event_storming_reference}}

---

## 1. Ubiquitous Language Registry

<!--
  The ubiquitous language is the shared vocabulary used by domain experts AND
  developers within a bounded context. This is NOT a glossary of technical terms —
  it is the language of the business domain as agreed upon by everyone involved.

  Rules for ubiquitous language:
  - Terms MUST be agreed by domain experts AND the development team together
  - The same word may mean different things in different bounded contexts
    (e.g., "Account" in Banking vs "Account" in Authentication)
  - When a term is ambiguous, the bounded context qualifier resolves it
  - Code identifiers (class names, method names, variable names) MUST match
    these terms exactly — language drift is a defect
  - "Synonyms to Avoid" prevents confusion when stakeholders use different
    words for the same concept

  This registry feeds directly into EARS requirements — every requirement
  MUST use terms from the relevant bounded context's language.
-->

### Global Terms (Cross-Context)

<!--
  Terms that have the same meaning across ALL bounded contexts.
  Keep this list small — most terms should be context-specific.
-->

| Term | Definition | Used In Contexts | Synonyms to Avoid |
|------|-----------|-----------------|-------------------|
| {{term}} | {{definition}} | {{bounded_context_name}}, {{bounded_context_name}} | {{synonym}} |
| {{term}} | {{definition}} | {{bounded_context_name}}, {{bounded_context_name}} | {{synonym}} |

### Context-Specific Terms

<!--
  Terms that have meaning within a specific bounded context.
  If the same word appears in multiple contexts with DIFFERENT meanings,
  list it separately in each context with its context-specific definition.
-->

#### {{bounded_context_name}} Context

| Term | Definition | Examples | Synonyms to Avoid |
|------|-----------|----------|-------------------|
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |

<!--
  Repeat the context-specific terms block for each bounded context.
-->

#### {{bounded_context_name}} Context

| Term | Definition | Examples | Synonyms to Avoid |
|------|-----------|----------|-------------------|
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |
| {{term}} | {{definition}} | {{usage_example}} | {{synonym}} |

### Language Conflict Log

<!--
  Track terms where domain experts and/or developers disagreed on meaning.
  Each conflict must be resolved before the domain model is approved.
-->

| Term | Context A Meaning | Context B Meaning | Resolution | Resolved By |
|------|------------------|------------------|------------|-------------|
| {{term}} | {{meaning_a}} | {{meaning_b}} | {{resolution}} | {{resolver}} |

---

## 2. Bounded Context Detailed Specifications

<!--
  Each bounded context identified in event-storming-capture.md gets a full
  specification here. This is where the event storm's raw data becomes a
  structured domain model.

  Paulo validates:
  - Context boundaries are cohesive (everything inside belongs together)
  - No aggregate spans multiple contexts
  - Integration patterns between contexts are feasible
  - Data ownership is clear and non-overlapping
-->

### Context: {{bounded_context_name}}

**Purpose:** {{context_purpose}}
**Classification:** Core Domain / Supporting Subdomain / Generic Subdomain
**Data Ownership:** This context is the authoritative source for: {{owned_data}}

#### Entities

<!--
  Entities have identity — two entities with the same attributes but different
  IDs are different objects. Entities are mutable (their state changes over time).
  The first entity listed should be the aggregate root.
-->

| Entity | Role | Key Attributes | Lifecycle States |
|--------|------|---------------|-----------------|
| {{entity_name}} | Aggregate Root | {{attribute}}, {{attribute}}, {{attribute}} | {{state}}, {{state}}, {{state}} |
| {{entity_name}} | Child Entity | {{attribute}}, {{attribute}} | {{state}}, {{state}} |

#### Value Objects

<!--
  Value objects have NO identity — two value objects with the same attributes
  are interchangeable. Value objects are IMMUTABLE — to change one, create a
  new instance. They encapsulate validation rules for their attributes.
-->

| Value Object | Attributes | Validation Rules | Used By |
|-------------|-----------|-----------------|---------|
| {{value_object_name}} | {{attribute}}, {{attribute}} | {{validation_rule}} | {{entity_name}} |
| {{value_object_name}} | {{attribute}}, {{attribute}} | {{validation_rule}} | {{entity_name}} |

#### Domain Services

<!--
  Operations that don't naturally belong to a single entity or value object.
  Domain services are stateless and express domain logic that spans entities.
-->

| Service | Input | Output | Business Rule Enforced |
|---------|-------|--------|----------------------|
| {{domain_service_name}} | {{input}} | {{output}} | {{business_rule}} |

#### Domain Events

<!--
  Events emitted by this context. Includes both internal events (consumed
  within this context) and published events (consumed by other contexts).
-->

| Event | Triggered By | Payload (Key Fields) | Published? |
|-------|-------------|---------------------|-----------|
| {{event_name}} | {{trigger}} | {{field}}, {{field}} | Internal / Published |
| {{event_name}} | {{trigger}} | {{field}}, {{field}} | Internal / Published |

#### Invariants and Business Rules

<!--
  Business rules that this context enforces. Invariants must ALWAYS be true
  after any command completes. These become assertions in code and test cases.
-->

| # | Rule | Enforced By | Violation Consequence |
|---|------|------------|----------------------|
| BR-1 | {{rule_description}} | {{aggregate_or_service}} | {{consequence}} |
| BR-2 | {{rule_description}} | {{aggregate_or_service}} | {{consequence}} |

#### External Dependencies

<!--
  What this context needs from outside its boundary.
-->

| Dependency | Type | Provided By | Failure Mode |
|-----------|------|------------|-------------|
| {{dependency}} | Data / Event / Service | {{source_context_or_system}} | {{what_happens_if_unavailable}} |

<!--
  Repeat the full bounded context specification block for each context.
-->

### Context: {{bounded_context_name}}

**Purpose:** {{context_purpose}}
**Classification:** Core Domain / Supporting Subdomain / Generic Subdomain
**Data Ownership:** This context is the authoritative source for: {{owned_data}}

#### Entities

| Entity | Role | Key Attributes | Lifecycle States |
|--------|------|---------------|-----------------|
| {{entity_name}} | Aggregate Root | {{attribute}}, {{attribute}}, {{attribute}} | {{state}}, {{state}}, {{state}} |
| {{entity_name}} | Child Entity | {{attribute}}, {{attribute}} | {{state}}, {{state}} |

#### Value Objects

| Value Object | Attributes | Validation Rules | Used By |
|-------------|-----------|-----------------|---------|
| {{value_object_name}} | {{attribute}}, {{attribute}} | {{validation_rule}} | {{entity_name}} |

#### Domain Services

| Service | Input | Output | Business Rule Enforced |
|---------|-------|--------|----------------------|
| {{domain_service_name}} | {{input}} | {{output}} | {{business_rule}} |

#### Domain Events

| Event | Triggered By | Payload (Key Fields) | Published? |
|-------|-------------|---------------------|-----------|
| {{event_name}} | {{trigger}} | {{field}}, {{field}} | Internal / Published |

#### Invariants and Business Rules

| # | Rule | Enforced By | Violation Consequence |
|---|------|------------|----------------------|
| BR-1 | {{rule_description}} | {{aggregate_or_service}} | {{consequence}} |

#### External Dependencies

| Dependency | Type | Provided By | Failure Mode |
|-----------|------|------------|-------------|
| {{dependency}} | Data / Event / Service | {{source_context_or_system}} | {{what_happens_if_unavailable}} |

---

## 3. Context Map (Detailed)

<!--
  This expands the preliminary context map from event-storming-capture.md
  into a detailed relationship specification. Paulo leads this section.

  Each relationship defines how two contexts communicate, what data flows
  between them, and what integration pattern protects each context's model.
-->

### Relationship Table

| # | Context A | Context B | Relationship Type | Integration Mechanism | Data Flow Description |
|---|-----------|-----------|-------------------|----------------------|----------------------|
| 1 | {{bounded_context_name}} | {{bounded_context_name}} | Customer-Supplier | Sync API / Async Events / Event Streaming | {{data_flow_description}} |
| 2 | {{bounded_context_name}} | {{bounded_context_name}} | Anti-Corruption Layer | {{mechanism}} | {{data_flow_description}} |
| 3 | {{bounded_context_name}} | {{bounded_context_name}} | Open Host Service | {{mechanism}} | {{data_flow_description}} |
| 4 | {{bounded_context_name}} | {{bounded_context_name}} | Published Language | {{mechanism}} | {{data_flow_description}} |
| 5 | {{bounded_context_name}} | {{bounded_context_name}} | Shared Kernel | {{mechanism}} | {{data_flow_description}} |
| 6 | {{bounded_context_name}} | {{bounded_context_name}} | Partnership | {{mechanism}} | {{data_flow_description}} |
| 7 | {{bounded_context_name}} | {{bounded_context_name}} | Conformist | {{mechanism}} | {{data_flow_description}} |

### Integration Pattern Details

<!--
  For each relationship above, describe the integration pattern in detail.
  This section feeds into design-spec.md and eventually into ADRs.
-->

#### Relationship #1: {{context_a}} <-> {{context_b}}

- **Pattern:** {{relationship_type}}
- **Direction:** {{context_a}} (upstream) -> {{context_b}} (downstream)
- **Mechanism:** {{sync_api / async_events / event_streaming / file_transfer}}
- **Contract:** {{api_contract_or_event_schema_description}}
- **Failure Handling:** {{what_happens_when_communication_fails}}
- **Consistency Model:** Strong / Eventual (max delay: {{delay}})

<!--
  Repeat for each relationship.
-->

---

## 4. Entity-Relationship Overview

<!--
  For each bounded context, show how entities relate to each other.
  Use text-based diagrams. These are NOT database schemas — they represent
  domain model relationships (aggregation, composition, association).
-->

### {{bounded_context_name}} Context

```
[{{aggregate_root}}]
  |-- has many --> [{{child_entity}}]
  |-- contains --> [{{value_object}}]
  |-- references (by ID) --> [{{other_aggregate}}] (in {{other_context}})
```

<!--
  Relationship notation:
  - "has many" = one-to-many composition (child cannot exist without parent)
  - "contains" = value object embedded in entity
  - "references (by ID)" = loose coupling to another aggregate (possibly cross-context)
  - "associated with" = many-to-many or optional relationship
-->

### {{bounded_context_name}} Context

```
[{{aggregate_root}}]
  |-- has many --> [{{child_entity}}]
  |-- contains --> [{{value_object}}]
  |-- references (by ID) --> [{{other_aggregate}}] (in {{other_context}})
```

---

## 5. Domain Service Catalog

<!--
  Domain services are stateless operations that express domain logic not
  naturally owned by a single entity. They coordinate behavior across
  entities within a context or encapsulate complex business rules.

  Domain services are NOT application services (which orchestrate use cases)
  and NOT infrastructure services (which handle I/O). A domain service
  contains pure domain logic.
-->

| Service Name | Bounded Context | Input | Output | Business Rule Enforced | Entities Involved |
|-------------|-----------------|-------|--------|----------------------|-------------------|
| {{domain_service_name}} | {{bounded_context_name}} | {{input_description}} | {{output_description}} | {{business_rule}} | {{entity_name}}, {{entity_name}} |
| {{domain_service_name}} | {{bounded_context_name}} | {{input_description}} | {{output_description}} | {{business_rule}} | {{entity_name}} |
| {{domain_service_name}} | {{bounded_context_name}} | {{input_description}} | {{output_description}} | {{business_rule}} | {{entity_name}}, {{entity_name}} |

---

## 6. Cross-Context Concerns

<!--
  Issues that span multiple bounded contexts and require coordinated
  architectural decisions. Paulo leads this analysis.
-->

### Shared Data

<!--
  Data that is needed by multiple contexts. Each piece of shared data
  must have a single authoritative source (the context that owns it).
  Other contexts receive copies via integration patterns.
-->

| Data | Authoritative Context | Consuming Contexts | Sync Mechanism | Staleness Tolerance |
|------|----------------------|-------------------|----------------|-------------------|
| {{data_description}} | {{bounded_context_name}} | {{bounded_context_name}}, {{bounded_context_name}} | Event / API / Cache | {{tolerance}} |

### Eventual Consistency Patterns

<!--
  Where strong consistency across contexts is impossible (and it usually is),
  document how eventual consistency is achieved and what the business impact
  of temporary inconsistency is.
-->

| Scenario | Contexts Involved | Consistency Window | Business Impact During Window | Mitigation |
|----------|------------------|-------------------|------------------------------|-----------|
| {{scenario}} | {{bounded_context_name}}, {{bounded_context_name}} | {{time_window}} | {{business_impact}} | {{mitigation_strategy}} |

### Saga / Orchestration Patterns

<!--
  Multi-step business processes that span bounded contexts. Each saga
  coordinates commands across contexts and handles compensation (rollback)
  when a step fails.
-->

| Saga Name | Steps (Context: Command) | Compensation Steps | Trigger |
|-----------|--------------------------|-------------------|---------|
| {{saga_name}} | 1. {{context}}: {{command}}, 2. {{context}}: {{command}}, 3. {{context}}: {{command}} | 1. {{context}}: {{compensating_command}}, 2. {{context}}: {{compensating_command}} | {{triggering_event}} |

### Cross-Context Event Flows

<!--
  End-to-end event flows that traverse multiple contexts. These become
  integration test scenarios.
-->

| Flow Name | Event Chain | Business Outcome |
|-----------|------------|-----------------|
| {{flow_name}} | {{context_a}}: {{event}} -> {{context_b}}: {{event}} -> {{context_c}}: {{event}} | {{outcome}} |

---

## 7. Domain Risks

<!--
  Domain-specific risks that could undermine the domain model's effectiveness.
  These are not project risks — they are risks to the correctness and
  maintainability of the domain design itself.
-->

| # | Risk | Category | Likelihood | Impact | Mitigation |
|---|------|----------|-----------|--------|-----------|
| DR-1 | {{risk_description}} | Ambiguous Boundaries | High / Medium / Low | High / Medium / Low | {{mitigation}} |
| DR-2 | {{risk_description}} | Naming Conflicts | High / Medium / Low | High / Medium / Low | {{mitigation}} |
| DR-3 | {{risk_description}} | Missing Events | High / Medium / Low | High / Medium / Low | {{mitigation}} |
| DR-4 | {{risk_description}} | Overly Coupled Contexts | High / Medium / Low | High / Medium / Low | {{mitigation}} |
| DR-5 | {{risk_description}} | Anemic Domain Model | High / Medium / Low | High / Medium / Low | {{mitigation}} |

### Risk Categories

<!--
  Common domain risk categories to consider:
  - Ambiguous Boundaries: Two contexts claim ownership of the same data or behavior
  - Naming Conflicts: Same term means different things and nobody noticed
  - Missing Events: A business-critical state change has no corresponding event
  - Overly Coupled Contexts: Two contexts cannot evolve independently
  - Anemic Domain Model: Behavior lives in services instead of aggregates
  - God Aggregate: An aggregate that does too much (>10 methods, >5 entities)
  - Missing Context: A subdomain was overlooked during event storming
  - Language Drift: Code no longer matches the ubiquitous language registry
-->

---

## 8. Next Steps

After domain-model.md is reviewed and validated:

1. Proceed to `product-brief.md` with domain context (Zoya leads)
   - Product brief incorporates bounded context awareness
   - Goals and constraints are informed by domain complexity
   - User personas are mapped to bounded contexts
2. Paulo begins architecture work informed by the context map
   - Integration patterns become architectural decisions (ADRs)
   - Context boundaries inform service decomposition
3. Each bounded context becomes one or more epics in the planning package
   - Core domain contexts are prioritized for early delivery
   - Supporting/generic contexts may use build vs. buy analysis
4. DDD Facilitator and Domain Experts provide final sign-off on the domain model

**Suggested commands:**
- `/critique domain-model` -- adversarial review of the domain model
- `/approve domain-model` -- approve and proceed to product brief
- `/knowledge ADA conceptual blueprint` -- inform architecture from domain model
- `/knowledge application architecture` -- microservice patterns per context

---

## 9. Self-Evaluation

<!--
  Zoya and Paulo complete this after the domain model is finalized.
  Rate each dimension 1-5 (1 = poor, 5 = excellent).
-->

| Dimension | Rating (1-5) | Notes |
|-----------|-------------|-------|
| Ubiquitous language completeness (all key terms defined) | | |
| Language consistency (no conflicts or ambiguities remain) | | |
| Bounded context cohesion (each context has a clear purpose) | | |
| Context boundary clarity (no overlapping data ownership) | | |
| Entity/value object distinction (correct classification) | | |
| Invariant coverage (all business rules captured) | | |
| Context map accuracy (all relationships and patterns identified) | | |
| Cross-context concern coverage (sagas, consistency, shared data) | | |
| Domain risk identification (all major risks captured) | | |
| Domain expert validation (experts agree with the model) | | |

**Overall Confidence:** Low / Medium / High

**Gaps to Address Before product-brief.md:**

1. {{gap_description}}
2. {{gap_description}}
3. {{gap_description}}

---
template: design-spec
version: 2.0
owner: Paulo (Solutions Architect)
phase: shaping
trace: REQ-F-005, REQ-F-008, REQ-F-011, TASK-014
description: >
  Design specification template for the shaping phase. Defines the high-level
  architecture approach, component overview, key technical decisions, enablers,
  and feasibility assessment. Lighter than a full design.md — enough to validate
  technical feasibility and identify blockers before committing to detailed specs.
  Integrates Method One Architecture Design Process patterns.
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{author}}"
  - "{{architecture_style}}"
  - "{{architecture_rationale}}"
  - "{{component_name}}"
  - "{{component_responsibility}}"
  - "{{component_technology}}"
  - "{{decision_title}}"
  - "{{options_considered}}"
  - "{{chosen_option}}"
  - "{{decision_rationale}}"
  - "{{risk_description}}"
  - "{{risk_probability}}"
  - "{{risk_impact}}"
  - "{{risk_mitigation}}"
  - "{{enabler_name}}"
  - "{{enabler_type}}"
  - "{{enabler_description}}"
  - "{{enabler_blocks}}"
---

<!-- TRACE: REQ-F-005, REQ-F-011, TASK-014, TC-050 -->

# Design Specification: {{initiative_name}}

**Date:** {{date}}
**Author:** {{author}}
**Status:** Draft
**Product Brief:** {{product_brief_reference}}
**Functional Spec:** {{functional_spec_reference}}
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} — {{path_name}}

---

## Architecture Approach

<!--
  High-level architecture style and rationale.
  This is NOT a full architecture design (that happens in design.md during the spec phase).
  Focus on the "how" at a strategic level — enough to assess feasibility and identify risks.

  Method One Reference — Phase 1 (Planning and Preparation):
  - Review relevant Architecture Blueprints (Conceptual, Logical, Physical)
  - Review requirements at epic and feature level
  - Confirm deliverable scope and success criteria
-->

### Architecture Style

**Selected Style:** {{architecture_style}}
<!--
  Examples: Microservices, Modular Monolith, Event-Driven, Serverless,
  Layered (N-Tier), CQRS, Hexagonal/Ports-and-Adapters, Hybrid
-->

**Rationale:** {{architecture_rationale}}

### Architecture Principles

<!--
  Principles that guide design decisions for this initiative.
  These should align with the project constitution (section 2 Core Principles)
  and extend them for this specific initiative.
-->

| # | Principle | Rationale | Implications |
|---|---|---|---|
| AP-1 | {{principle}} | {{rationale}} | {{implications}} |
| AP-2 | {{principle}} | {{rationale}} | {{implications}} |
| AP-3 | {{principle}} | {{rationale}} | {{implications}} |

### Context Diagram

<!--
  High-level system context showing the initiative boundary
  and its interactions with external systems and actors.
  Use text-based diagram or reference an Excalidraw file.
-->

```
                    ┌──────────────────────────────┐
                    │                              │
  {{actor_1}} ────→ │     {{initiative_name}}      │ ────→ {{external_system_1}}
                    │                              │
  {{actor_2}} ────→ │                              │ ←───→ {{external_system_2}}
                    │                              │
                    └──────────────────────────────┘
```

---

## Component Overview

<!--
  Major components and their responsibilities.
  Each component should be cohesive and loosely coupled.
  This maps to the Logical Architecture Blueprint in Method One.

  Method One Reference — Phase 2 (Design and Development):
  - Define component structures and interfaces
  - Document integration patterns and data flows
  - Maintain traceability from requirements to design decisions
-->

### Component Map

| ID | Component | Responsibility | Technology | Owner | Notes |
|---|---|---|---|---|---|
| C-001 | {{component_name}} | {{component_responsibility}} | {{component_technology}} | {{team_or_agent}} | {{notes}} |
| C-002 | {{component_name}} | {{component_responsibility}} | {{component_technology}} | {{team_or_agent}} | {{notes}} |
| C-003 | {{component_name}} | {{component_responsibility}} | {{component_technology}} | {{team_or_agent}} | {{notes}} |
| C-004 | {{component_name}} | {{component_responsibility}} | {{component_technology}} | {{team_or_agent}} | {{notes}} |

### Component Interactions

<!--
  How components communicate with each other.
  Document the primary data flows and integration patterns.
-->

```
  C-001 ──── REST ────→ C-002
    │                     │
    │                     ▼
    └──── Events ────→ C-003 ──── DB ────→ C-004
```

### Interface Contracts

<!--
  Key interfaces between components. Not detailed API specs —
  just enough to validate integration feasibility.
-->

| Interface | From | To | Protocol | Key Data | Notes |
|---|---|---|---|---|---|
| IF-001 | C-001 | C-002 | {{protocol}} | {{key_data}} | {{notes}} |
| IF-002 | C-002 | C-003 | {{protocol}} | {{key_data}} | {{notes}} |

---

## Key Technical Decisions

<!--
  Decisions that shape implementation.
  At shaping level, these are preliminary — they will become formal ADRs
  during the design phase if they survive shaping review.

  Method One Reference — Phase 2 (Design and Development):
  - Document rationale for technology selections
  - Reference applicable standards and guidelines
  - Establish links to other architecture deliverables
-->

| ID | Decision | Options Considered | Chosen | Rationale | Confidence |
|---|---|---|---|---|---|
| TD-001 | {{decision_title}} | {{options_considered}} | {{chosen_option}} | {{decision_rationale}} | High / Medium / Low |
| TD-002 | {{decision_title}} | {{options_considered}} | {{chosen_option}} | {{decision_rationale}} | High / Medium / Low |
| TD-003 | {{decision_title}} | {{options_considered}} | {{chosen_option}} | {{decision_rationale}} | High / Medium / Low |

### Decisions Requiring ADRs

<!--
  Flag which preliminary decisions should become formal ADRs during the spec phase.
  High-impact or low-confidence decisions should always get an ADR.
-->

| Decision | ADR Needed? | Reason |
|---|---|---|
| TD-001 | Yes / No | {{reason}} |
| TD-002 | Yes / No | {{reason}} |
| TD-003 | Yes / No | {{reason}} |

---

## Technical Risks

<!--
  Risks that could affect implementation success.
  Focus on technical risks — business risks belong in the product brief.

  Method One Reference — Phase 3 (Review and Validation):
  - Compare current state with target architecture
  - Identify capability, technology, and process gaps
  - Prioritize gap remediation based on risk and value
-->

| ID | Risk | Probability | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| TR-001 | {{risk_description}} | High / Medium / Low | Critical / High / Medium / Low | {{risk_mitigation}} | {{owner}} |
| TR-002 | {{risk_description}} | High / Medium / Low | Critical / High / Medium / Low | {{risk_mitigation}} | {{owner}} |
| TR-003 | {{risk_description}} | High / Medium / Low | Critical / High / Medium / Low | {{risk_mitigation}} | {{owner}} |

### Risk Heat Map

```
              High Impact
                  |
  TR-001 *        |        * TR-003
  (High Prob,     |        (Low Prob,
   High Impact)   |         High Impact)
                  |
  ────────────────+────────────────
                  |
                  |        * TR-002
                  |        (Low Prob,
                  |         Low Impact)
                  |
              Low Impact
```

---

## Enablers Required

<!--
  Infrastructure, tooling, and research needed before or during implementation.
  Enablers produce no direct user-visible value — they unblock other work.

  Types:
  - Infrastructure: Environment setup, CI/CD, databases, cloud resources
  - Research: Spikes, POCs, technology evaluations
  - Tooling: Developer tools, testing frameworks, monitoring
  - Compliance: Security reviews, regulatory approvals, audits

  Method One Reference — Phase 4 (Finalization and Approval):
  - Break down work into manageable packages
  - Define dependencies and sequencing requirements
  - Assess skill requirements and resource needs
  - Consider proof-of-concept requirements
-->

| ID | Enabler | Type | Description | Blocks | SP Estimate | Priority |
|---|---|---|---|---|---|---|
| EN-001 | {{enabler_name}} | Infrastructure / Research / Tooling / Compliance | {{enabler_description}} | {{enabler_blocks}} | {{sp_estimate}} | P0 / P1 |
| EN-002 | {{enabler_name}} | Infrastructure / Research / Tooling / Compliance | {{enabler_description}} | {{enabler_blocks}} | {{sp_estimate}} | P0 / P1 |
| EN-003 | {{enabler_name}} | Infrastructure / Research / Tooling / Compliance | {{enabler_description}} | {{enabler_blocks}} | {{sp_estimate}} | P0 / P1 |

### Enabler Dependencies

```
EN-001 (infrastructure) ──→ EPIC-01, EPIC-02
EN-002 (research) ──→ TD-003 (validates decision)
EN-003 (tooling) ──→ EPIC-03
```

---

## Feasibility Assessment

<!--
  Can we build this with current capabilities and within constraints?
  This is the key output of the design-spec at shaping level.

  Method One Reference — Phase 3 (Review and Validation):
  - Validate vendor product usage and support
  - Confirm alignment with client capabilities
  - Assess implementation feasibility
-->

### Overall Feasibility

**Verdict:** Feasible / Partially Feasible / Needs Investigation / Not Feasible

### Assessment by Dimension

| Dimension | Assessment | Key Concerns | Confidence |
|---|---|---|---|
| **Technical** | Feasible / Partial / Needs Investigation | {{concerns}} | High / Medium / Low |
| **Resource** | Feasible / Partial / Needs Investigation | {{concerns}} | High / Medium / Low |
| **Timeline** | Feasible / Partial / Needs Investigation | {{concerns}} | High / Medium / Low |
| **Integration** | Feasible / Partial / Needs Investigation | {{concerns}} | High / Medium / Low |
| **Security** | Feasible / Partial / Needs Investigation | {{concerns}} | High / Medium / Low |

### Recommended Spikes

<!--
  Research spikes needed to resolve low-confidence areas.
  Each spike should have a clear question to answer and a timebox.
-->

| Spike | Question to Answer | Timebox | Blocks |
|---|---|---|---|
| {{spike_name}} | {{question}} | {{timebox}} | {{what_it_blocks}} |
| {{spike_name}} | {{question}} | {{timebox}} | {{what_it_blocks}} |

---

## Non-Functional Requirements (Preview)

<!--
  High-level NFR targets for this initiative.
  These will be refined into measurable NFR-XXX entries during the requirements phase.
  Include enough detail to validate feasibility.
-->

| Category | Target | Rationale |
|---|---|---|
| **Performance** | {{target}} (e.g., < 200ms p95 response time) | {{rationale}} |
| **Scalability** | {{target}} (e.g., 10K concurrent users) | {{rationale}} |
| **Availability** | {{target}} (e.g., 99.9% uptime SLA) | {{rationale}} |
| **Security** | {{target}} (e.g., OWASP Top 10 compliance) | {{rationale}} |
| **Accessibility** | {{target}} (e.g., WCAG 2.1 AA) | {{rationale}} |

---

## Technology Stack (Proposed)

<!--
  Proposed technology choices for this initiative.
  Align with existing project technology stack (constitution Technology Stack section).
  Flag any NEW technology introductions.
-->

| Layer | Technology | Rationale | New? |
|---|---|---|---|
| **Frontend** | {{technology}} | {{rationale}} | Yes / No |
| **Backend** | {{technology}} | {{rationale}} | Yes / No |
| **Database** | {{technology}} | {{rationale}} | Yes / No |
| **Infrastructure** | {{technology}} | {{rationale}} | Yes / No |
| **CI/CD** | {{technology}} | {{rationale}} | Yes / No |

---

## Cross-Cutting Concerns

<!--
  Concerns that span multiple components and affect the entire initiative.
  Method One emphasizes addressing these consistently across architecture domains.
-->

| Concern | Approach | Components Affected |
|---|---|---|
| **Authentication** | {{approach}} | {{components}} |
| **Authorization** | {{approach}} | {{components}} |
| **Logging/Monitoring** | {{approach}} | {{components}} |
| **Error Handling** | {{approach}} | {{components}} |
| **Configuration** | {{approach}} | {{components}} |
| **Data Migration** | {{approach}} | {{components}} |

---

## Architecture Blueprints (Full ADA Only)

<!--
  MODE GATE: Include this section ONLY when mode is Full ADA.
  For Light ADA mode, skip to the "Architecture Summary (Light ADA Only)" section below.

  Full ADA mode requires formal Conceptual and Logical Architecture Blueprints
  following the ADA framework structure. These replace the separate
  conceptual-blueprint.md and logical-blueprint.md files — all architecture
  documentation lives in this single design-spec.md.

  TRACE: REQ-F-018 — design-spec absorbs blueprint content
-->

### Conceptual Architecture

<!--
  The Conceptual Architecture Blueprint captures the high-level vision:
  business context, use cases, architecture requirements, principles, and patterns.
  This maps to the ADA CAB (Conceptual Architecture Blueprint) template.
  Paulo should reference `.claude/knowledge/archimethod/` for ADA guidance.
-->

#### Business Context and Strategy

<!--
  Where does this initiative sit in the broader business landscape?
  What organizational objectives does it support?
  How does it relate to existing enterprise capabilities?
-->

{{business_context}}

#### Use Case Summary

<!--
  Key use cases at the system level — not user journeys (those are in functional-spec).
  Use cases define what the system does in relation to actors and external systems.
-->

| UC ID | Use Case | Actors | Priority | Traces To |
|---|---|---|---|---|
| UC.01 | {{use_case_name}} | {{actors}} | {{priority}} | F-{{id}} |
| UC.02 | {{use_case_name}} | {{actors}} | {{priority}} | F-{{id}} |
| UC.03 | {{use_case_name}} | {{actors}} | {{priority}} | F-{{id}} |

#### Architecture Requirements (Conceptual Level)

<!--
  Requirements that constrain architecture at the conceptual level.
  These are broader than functional requirements — they include
  concerns like interoperability, maintainability, and governance.
-->

| Req ID | Type | Requirement | Acceptance Criteria |
|---|---|---|---|
| AR-001 | Functional | {{requirement}} | {{criteria}} |
| AR-002 | Non-Functional | {{requirement}} | {{criteria}} |
| AR-003 | Constraint | {{requirement}} | {{criteria}} |

#### Architecture Concerns and Constraints

<!--
  Concerns: cross-cutting issues that affect multiple components.
  Constraints: non-negotiable boundaries (regulatory, organizational, technical).
-->

**Concerns:**
- {{concern_description}}
- {{concern_description}}

**Constraints:**
- {{constraint_description}}
- {{constraint_description}}

#### Architecture Principles (Formal)

<!--
  Principles organized by domain following ADA structure.
  Each principle has a statement, rationale, and implications.
-->

**Business Principles:**

| Principle | Statement | Rationale | Implications |
|---|---|---|---|
| BP-1 | {{statement}} | {{rationale}} | {{implications}} |

**Data Principles:**

| Principle | Statement | Rationale | Implications |
|---|---|---|---|
| DP-1 | {{statement}} | {{rationale}} | {{implications}} |

**Application Principles:**

| Principle | Statement | Rationale | Implications |
|---|---|---|---|
| AP-1 | {{statement}} | {{rationale}} | {{implications}} |

**Technology Principles:**

| Principle | Statement | Rationale | Implications |
|---|---|---|---|
| TP-1 | {{statement}} | {{rationale}} | {{implications}} |

#### Architecture Patterns

<!--
  Patterns selected for this initiative with rationale.
  Pattern selection should align with the architecture style
  chosen in the "Architecture Approach" section above.
-->

| Pattern | Description | Applicability | Benefits | Trade-offs |
|---|---|---|---|---|
| {{pattern_name}} | {{description}} | {{where_it_applies}} | {{benefits}} | {{trade_offs}} |
| {{pattern_name}} | {{description}} | {{where_it_applies}} | {{benefits}} | {{trade_offs}} |

### Logical Architecture

<!--
  The Logical Architecture Blueprint defines the logical structure:
  business capabilities, logical application components, data entities,
  technology capabilities, and integration patterns.
  This maps to the ADA LAB (Logical Architecture Blueprint) template.
-->

#### Business Capability Model

<!--
  How do business capabilities map to the initiative scope?
  This connects to the capability hierarchy in Path 3 (if used).
-->

| Capability Area | Capability | Description | Business Value |
|---|---|---|---|
| {{area}} | {{capability}} | {{description}} | {{value}} |
| {{area}} | {{capability}} | {{description}} | {{value}} |

#### Logical Application Components

<!--
  The logical building blocks of the solution — not physical deployments,
  but functional groupings that define what the system does.
-->

| Component | Purpose | Key Functions | Interfaces | Dependencies |
|---|---|---|---|---|
| {{component}} | {{purpose}} | {{functions}} | {{interfaces}} | {{dependencies}} |
| {{component}} | {{purpose}} | {{functions}} | {{interfaces}} | {{dependencies}} |

#### Data Architecture (Logical)

<!--
  Data entities, ownership, and flow at the logical level.
  Physical data design happens during the spec design phase.
-->

**Core Entities:**

| Entity | Description | Key Attributes | Relationships | Owner Component |
|---|---|---|---|---|
| {{entity}} | {{description}} | {{attributes}} | {{relationships}} | {{owner}} |

**Logical Data Flows:**

```
{{source}} ──[{{event}}]──→ {{target}}
{{source}} ──[{{event}}]──→ {{target}}
```

#### Integration and Orchestration (Logical)

<!--
  How do logical components communicate?
  Define integration patterns, not specific protocols (those are physical).
-->

| From | To | Pattern | Data | Synchronicity |
|---|---|---|---|---|
| {{source}} | {{target}} | {{pattern}} | {{data}} | Sync / Async / Event |
| {{source}} | {{target}} | {{pattern}} | {{data}} | Sync / Async / Event |

#### Security and Privacy (Logical)

<!--
  Security domains and privacy controls at the logical level.
  Map to STRIDE categories where applicable.
-->

| Domain | Protection | Implementation Approach | Components Affected |
|---|---|---|---|
| {{domain}} | {{what_is_protected}} | {{approach}} | {{components}} |
| {{domain}} | {{what_is_protected}} | {{approach}} | {{components}} |

---

## Architecture Summary (Light ADA Only)

<!--
  MODE GATE: Include this section ONLY when mode is Light ADA.
  For Full ADA mode, use the "Architecture Blueprints (Full ADA Only)" section above.

  Light ADA mode uses a concise architecture summary instead of formal
  CAB/LAB blueprints. This replaces the separate architecture-overview.md file.
  Focus on decisions and structure, not exhaustive documentation.
  Target: keep this section under 3 pages.

  TRACE: REQ-F-018 — design-spec absorbs architecture-overview content
-->

### System Context (Light)

<!--
  One-paragraph description of the system and its environment.
  Include a simple context diagram showing actors and external systems.
-->

{{system_context_description}}

```
  {{actor}} ──→ [ {{system}} ] ──→ {{external_system}}
                      ↕
              {{external_system_2}}
```

### Core Data Model (Light)

<!--
  Essential data entities and how they flow between components.
  Keep it to 5-10 entities maximum.
-->

| Entity | Description | Primary Store | Shared With |
|---|---|---|---|
| {{entity}} | {{description}} | {{store}} | {{shared_with}} |

**Data Flow:**

```
{{source}} → {{transformation}} → {{destination}}
```

### Key Decisions Summary (Light)

<!--
  Most important architectural decisions.
  Keep to 3-5 decisions. Each may become a formal ADR during the spec design phase.
-->

| Decision | Choice | Rationale | Impact |
|---|---|---|---|
| {{topic}} | {{choice}} | {{rationale}} | {{impact}} |

### Quality Attributes (Light)

<!--
  Non-functional targets that shape the architecture.
  Keep to the top 3-5 most impactful attributes.
-->

| Attribute | Target | How Measured | Priority |
|---|---|---|---|
| {{attribute}} | {{target}} | {{measurement}} | High / Medium |

---

## Alignment Checklist

<!--
  Method One — Phase 2 Step 4: Align with Other Design Deliverables.
  Verify this design-spec is consistent with other shaping artifacts.
-->

- [ ] Aligns with product-brief.md goals and constraints
- [ ] All functional-spec.md features are architecturally feasible
- [ ] All integration points from functional-spec.md are represented
- [ ] NFR targets are achievable with proposed architecture
- [ ] Enablers are identified for all high-risk areas
- [ ] No conflicts with existing project constitution (technology stack, principles)
- [ ] Data requirements match data entity definitions in functional-spec.md
- [ ] If Full ADA: Conceptual and Logical Architecture sections are complete
- [ ] If Light ADA: Architecture Summary section covers decisions, data model, and quality attributes

---

## Self-Evaluation

<!--
  Appended by Paulo on completion. Do not fill in the template.
  Contains: key decisions made, assumptions with rationale, open questions remaining.
-->

---

## Next Steps

After design-spec.md is approved:
1. Proceed to `planning-package.md` (Soren leads, Zoya and Paulo co-author)
2. Update `status.yaml` — `design-spec.status: "completed"`
3. Key decisions (TD-XXX) become formal ADRs during spec `/design` phase
4. Enablers become tasks or separate enabler specs in the planning package

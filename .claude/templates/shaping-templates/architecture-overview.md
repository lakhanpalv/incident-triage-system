---
id: "{{shaping_id}}"
title: "Architecture Overview — {{shaping_name}}"
mode: "light-ada"
phase: "architecture"
version: "1.0"
created_at: "{{created_at}}"
author: "Paulo (Solutions Architect)"
status: "draft"
traces_to: "{{requirement_ids}}"
spec_slug: "{{spec_slug}}"
---

<!-- TRACE: REQ-F-014, TASK-019 -->

# Architecture Overview — {{shaping_name}}

> This is a lightweight architecture view for **Light ADA** shaping mode. It captures the essential architectural decisions and structure without the full ADA blueprint formality. For comprehensive architecture documentation, use the Full ADA mode with `conceptual-blueprint.md` and `logical-blueprint.md`.

---

## 1. Component Overview

A high-level view of the system's major components and their responsibilities.

### 1.1 System Context

{{system_context_description}}

```mermaid
graph TD
    {{system_context_diagram}}
```

### 1.2 Component Inventory

| Component | Responsibility | Technology | Owner |
|-----------|---------------|------------|-------|
| {{component_name}} | {{component_responsibility}} | {{component_technology}} | {{component_owner}} |

### 1.3 Component Descriptions

#### {{component_name}}

- **Purpose:** {{component_purpose}}
- **Inputs:** {{component_inputs}}
- **Outputs:** {{component_outputs}}
- **Dependencies:** {{component_dependencies}}
- **Key Constraints:** {{component_constraints}}

---

## 2. Integration Points

How components communicate and where external systems connect.

### 2.1 Internal Integration

| From | To | Method | Data Format | Frequency |
|------|----|--------|-------------|-----------|
| {{source_component}} | {{target_component}} | {{integration_method}} | {{data_format}} | {{integration_frequency}} |

### 2.2 External Integration

| External System | Direction | Protocol | Authentication | SLA |
|-----------------|-----------|----------|----------------|-----|
| {{external_system}} | {{direction}} | {{protocol}} | {{auth_method}} | {{sla}} |

### 2.3 Integration Patterns

{{integration_patterns_description}}

- **Synchronous:** {{sync_patterns}}
- **Asynchronous:** {{async_patterns}}
- **Event-Driven:** {{event_patterns}}

---

## 3. Shared Data Model

Core data entities and how they flow across components.

### 3.1 Core Entities

| Entity | Description | Primary Store | Shared With |
|--------|-------------|---------------|-------------|
| {{entity_name}} | {{entity_description}} | {{primary_store}} | {{shared_with}} |

### 3.2 Data Flow

{{data_flow_description}}

```mermaid
flowchart LR
    {{data_flow_diagram}}
```

### 3.3 Data Ownership

| Entity | Owner Component | Read Access | Write Access |
|--------|-----------------|-------------|--------------|
| {{entity_name}} | {{owner_component}} | {{read_access}} | {{write_access}} |

---

## 4. Key Decisions

Architectural decisions made during shaping that constrain downstream spec work.

### 4.1 Decision Summary

| Decision | Choice | Rationale | Impact |
|----------|--------|-----------|--------|
| {{decision_topic}} | {{decision_choice}} | {{decision_rationale}} | {{decision_impact}} |

### 4.2 Technology Choices

| Category | Choice | Alternatives Considered | Why This Choice |
|----------|--------|------------------------|-----------------|
| {{tech_category}} | {{tech_choice}} | {{alternatives}} | {{choice_rationale}} |

### 4.3 Constraints and Assumptions

**Constraints:**
- {{constraint}}

**Assumptions:**
- {{assumption}}

### 4.4 Open Questions

| Question | Impact if Unresolved | Decision Needed By |
|----------|---------------------|--------------------|
| {{open_question}} | {{impact}} | {{deadline}} |

---

## 5. Quality Attributes

Non-functional requirements that shape the architecture.

| Attribute | Target | Measurement | Priority |
|-----------|--------|-------------|----------|
| {{quality_attribute}} | {{target}} | {{measurement}} | {{priority}} |

---

## 6. Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| {{risk_description}} | {{likelihood}} | {{impact}} | {{mitigation}} |

---

## Template Usage Notes

- This template is for **Light ADA** shaping mode only
- It replaces the full Conceptual + Logical Blueprint pair used in Full ADA mode
- Focus on decisions and structure, not exhaustive documentation
- Each decision in Section 4 may become a formal ADR during the spec design phase
- Keep the total document under 3 pages for shaping efficiency
- Sections can be omitted if not applicable, but Sections 1, 2, and 4 are required

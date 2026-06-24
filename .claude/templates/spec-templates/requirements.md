# Product Requirements Document - {{specName}}

## Executive Summary
<!-- High-level overview of requirements -->

## Functional Requirements

<!-- 🚨 EARS FORMAT REQUIRED:
- MUST contain "SHALL" (uppercase) to indicate obligation
- MUST end with a period (.)
- MUST start with WHEN, IF, WHERE, WHILE, or "The system"

EARS Patterns:
1. Ubiquitous: The system SHALL <action>.
2. Event-Driven: WHEN <trigger> THEN the system SHALL <action>.
3. State-Driven: WHILE <state> the system SHALL <action>.
4. Optional: WHERE <condition> the system SHALL <action>.
5. Unwanted: IF <condition> THEN the system SHALL <action>.
-->

### FR-001: [Feature Name]
**Description:** [Brief description]

**Requirement:** WHEN [trigger] THEN the system SHALL [action].

**Acceptance Criteria:**
- ✅ [Criterion 1]
- ✅ [Criterion 2]
- ✅ [Criterion 3]

**Priority:** High | Medium | Low  
**Traces To:** [Stakeholder needs, business goals]

---

### User Stories
<!-- Document user stories with acceptance criteria -->

### Features
<!-- List features and their requirements -->

## Non-Functional Requirements

<!-- Non-functional requirements also follow EARS format with "SHALL" -->

### NFR-001: Performance
**Requirement:** The system SHALL respond within 200ms (p95).

**Acceptance Criteria:**
- ✅ API response time < 200ms at 95th percentile
- ✅ Database query time < 50ms
- ✅ Page load time < 1 second

**Category:** Performance  
**Priority:** High

---

### NFR-002: Security
**Requirement:** The system SHALL encrypt all data at rest using AES-256.

**Acceptance Criteria:**
- ✅ All database data encrypted with AES-256
- ✅ All file storage encrypted
- ✅ Encryption key management implemented

**Category:** Security  
**Priority:** Critical

---

### NFR-003: Usability
**Requirement:** The system SHALL meet WCAG 2.1 AA standards.

**Acceptance Criteria:**
- ✅ WCAG 2.1 AA compliance verified
- ✅ Screen reader compatible
- ✅ Keyboard navigation supported

**Category:** Usability/Accessibility  
**Priority:** High

---

### Performance
<!-- Performance targets and metrics -->

### Security
<!-- Security requirements and constraints -->

### Scalability
<!-- Scalability requirements -->

### Reliability
<!-- Availability and reliability targets -->

## Constraints
<!-- Business, technical, and regulatory constraints -->

## Success Metrics
<!-- How success will be measured -->

## Traceability Matrix
| Stakeholder | Requirements |
|-------------|--------------|
| [Stakeholder 1] | FR-001, FR-002, NFR-001 |
| [Stakeholder 2] | FR-003, NFR-002 |

---
id: "sprint-history-template"
title: "Sprint History Template"
version: "1.0"
created_at: "{{currentDate}}"
author: "Soren (Delivery Owner)"
traces_to: "REQ-F-023"
---

<!--
TRACE: REQ-F-023 (Retrospective)
TRACE: TASK-038 (Create retrospective.md and sprint-history.md templates)
TRACE: TC-033, TC-041
-->

# Sprint History -- {{projectName}}

Complete archive of all sprints. This document is **append-only** -- never delete or overwrite historical entries. Updated automatically by `/retro`.

---

## Summary

| Metric | Cumulative |
|--------|-----------|
| Total Sprints | {{totalSprints}} |
| Total SP Delivered | {{totalSPDelivered}} |
| Total Tokens Consumed | {{totalTokens}} |
| Total Tests Added | {{totalTests}} |
| Avg Velocity (SP/Sprint) | {{avgVelocity}} |
| Specs Completed | {{completedSpecs}} |
| Decision Records Created | {{totalDRs}} |

---

## Sprint 0: Project Setup

**Status:** Complete
**Dates:** {{sprint0Dates}}
**Goal:** Initialize project structure, governance, and first specifications

### Deliverables
- Initial project scaffolding
- Constitution and governance documents
- Agent skill files
- CLAUDE.md project context

### Metrics

| Metric | Value |
|--------|-------|
| SP Delivered | 0 |
| Tests Added | 0 |
| Specs Created | 0 |
| Tokens Consumed | {{tokens}} |

### Sprint Rating: {{rating}}/5

---

## Sprint {{sprintNumber}}: {{sprintTitle}}

**Status:** {{sprintStatus}}
**Dates:** {{sprintStartDate}} to {{sprintEndDate}}
**Goal:** {{sprintGoal}}

### Deliverables
- {{deliverable1}}
- {{deliverable2}}

### Metrics

| Metric | Value |
|--------|-------|
| SP Planned | {{plannedSP}} |
| SP Delivered | {{deliveredSP}} |
| Velocity | {{velocity}} |
| Tests Added | +{{testsAdded}} |
| Specs Active | {{activeSpecs}} |
| Specs Completed | {{completedSpecs}} |
| Tokens Consumed | {{tokensConsumed}} |
| Estimation Accuracy | {{estimationAccuracy}}% |

### Goals

| # | Goal | Status |
|---|------|--------|
| 1 | {{goal1}} | {{goalStatus}} |
| 2 | {{goal2}} | {{goalStatus}} |

### Work Items

| WI | Title | Spec | SP | Status |
|----|-------|------|----|--------|
| WI-{{sprintNumber}}.1 | {{title}} | {{specSlug}} | {{sp}} | {{status}} |

### Sprint Rating: {{overallRating}}/5

### Key Lessons
- {{lesson1}}
- {{lesson2}}

---

{Future sprints will be appended here by /retro}

---

## Velocity Trend

| Sprint | SP Planned | SP Delivered | Velocity | Trend |
|--------|-----------|-------------|----------|-------|
| 0 | 0 | 0 | 0 | — |
| {{sprintNumber}} | {{plannedSP}} | {{deliveredSP}} | {{velocity}} | {{trend}} |

---

_Last Updated: Sprint {{lastSprintNumber}} -- {{lastUpdateDate}}_

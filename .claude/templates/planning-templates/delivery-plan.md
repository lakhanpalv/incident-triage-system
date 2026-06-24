---
id: "delivery-plan-template"
title: "Delivery Plan Template"
version: "1.0"
created_at: "{{currentDate}}"
author: "Soren (Delivery Owner)"
traces_to: "REQ-F-021, REQ-F-022"
---

<!--
TRACE: REQ-F-021 (Sprint Planning)
TRACE: REQ-F-022 (Sprint Plan Update)
TRACE: TASK-037 (Create delivery-plan.md template)
TRACE: TC-031, TC-032, TC-041
-->

# Delivery Plan -- {{projectName}}

**Version:** 0.1.0
**Last Updated:** {{currentDate}}
**Owner:** Soren (Delivery Owner)

This is the **single source of truth** for all planned work across specifications. Before starting new work:
1. Cross-check this plan -- is the work already here? Conflicts? Dependencies?
2. Add the new item to the backlog and sequence it
3. Commit the plan update
4. Then cut the feature branch and start implementation

---

## Cumulative Stats

| Metric | Value |
|--------|-------|
| Active Specs | {{activeSpecCount}} |
| Completed Specs | {{completedSpecCount}} |
| Total Story Points (Planned) | {{totalPlannedSP}} |
| Total Story Points (Actual) | {{totalActualSP}} |
| Total Tests | {{totalTests}} |
| Velocity (SP/Sprint) | {{velocity}} |

---

## Active Sprint

### Sprint {{sprintNumber}}: {{sprintTitle}}

**Status:** {{sprintStatus}}
**Duration:** {{sprintStartDate}} to {{sprintEndDate}}
**Goal:** {{sprintGoal}}

| WI | Title | Spec | Phase | SP | Status | Health | Tests Added |
|----|-------|------|-------|----|--------|--------|-------------|
| WI-{{sprintNumber}}.1 | {{workItemTitle}} | {{specSlug}} | {{specPhase}} | {{storyPoints}} | {{workItemStatus}} | {{healthSignal}} | +{{testsAdded}} |
| WI-{{sprintNumber}}.2 | {{workItemTitle}} | {{specSlug}} | {{specPhase}} | {{storyPoints}} | {{workItemStatus}} | {{healthSignal}} | +{{testsAdded}} |

**Work Item Status values:** Pending | In Progress | Complete | Blocked
**Health Signal values:** On Track | At Risk | Off Track | Ahead

### Sprint Summary

| Metric | Planned | Actual | Health |
|--------|---------|--------|--------|
| Story Points | {{plannedSP}} | {{actualSP}} | {{healthSignal}} |
| Token Budget | {{plannedTokens}} | {{actualTokens}} | {{healthSignal}} |
| Work Items | {{totalWI}} | {{completedWI}} complete | — |

---

## Sprint History

| Sprint | Title | Status | Dates | SP Planned | SP Actual | Velocity | Tests Added | Key Deliverables |
|--------|-------|--------|-------|------------|-----------|----------|-------------|------------------|
| {{sprintNumber}} | {{sprintTitle}} | {{sprintStatus}} | {{sprintDates}} | {{plannedSP}} | {{actualSP}} | {{velocity}} | +{{testsAdded}} | {{keyDeliverables}} |

---

## Backlog

### Ready (Spec Complete, Sequenced)

| Priority | Spec | Title | Size (SP) | Dependencies | Health | Target Sprint |
|----------|------|-------|-----------|--------------|--------|---------------|
| P0 | {{specSlug}} | {{specTitle}} | {{storyPoints}} | {{dependencies}} | {{healthSignal}} | Sprint {{targetSprint}} |

### Needs Spec (Shaped, Not Yet Specified)

| Priority | Shaping Package | Epic | Est. SP | Notes |
|----------|----------------|------|---------|-------|
| P1 | {{shapingPackage}} | {{epicName}} | {{estimatedSP}} | {{notes}} |

### Needs Shaping (Idea, Not Yet Shaped)

| Priority | Idea | Notes | Source |
|----------|------|-------|--------|
| P2 | {{ideaTitle}} | {{notes}} | {{source}} |

### Icebox (Future, Unsequenced)

| Idea | Notes |
|------|-------|
| {{ideaTitle}} | {{notes}} |

---

## Spec Status Overview

| Spec | Phase | Status | SP (Plan/Actual) | Token (Plan/Actual) | Health |
|------|-------|--------|-------------------|---------------------|--------|
| {{specSlug}} | {{currentPhase}} | {{phaseStatus}} | {{plannedSP}} / {{actualSP}} | {{plannedTokens}} / {{actualTokens}} | {{healthSignal}} |

---

## Dependencies

```
{{specSlugA}} --> {{specSlugB}} --> {{specSlugC}}
                  |
                  v
               {{specSlugD}}
```

---

## Risk Register

| Risk | Probability | Impact | Mitigation | Owner |
|------|-------------|--------|------------|-------|
| {{riskDescription}} | {{probability}} | {{impact}} | {{mitigation}} | {{riskOwner}} |

---

## Health Signal Calculation

Health signals are calculated per work item and per sprint:

| Signal | Condition |
|--------|-----------|
| **On Track** | Actual tokens/SP within 25% of estimate |
| **At Risk** | 25-50% above estimate |
| **Off Track** | >50% above estimate |
| **Ahead** | >20% below estimate |

---

_Plan is a living document. Update after every session using `/sprint update`._

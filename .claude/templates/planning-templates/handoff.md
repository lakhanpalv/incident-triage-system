# Agent Handoff Document

<!--
TRACE: REQ-F-006 (Handoff Template)
TRACE: TASK-010 (Create handoff.md template)
TRACE: CDR-V2-008 (handoff required L/XL, on_fail: warn)

This template is REQUIRED for L/XL work items requiring cross-agent collaboration.
For S/M items, handoff is optional (CDR-V2-008 advisory).

Usage:
  1. Copy this template into the spec's implementation folder or inline in conversation
  2. Replace all {{variable}} placeholders with actual values
  3. The originating agent completes all sections before handoff
  4. The receiving agent acknowledges receipt and reviews context

Template source: Adapted from DDE HANDOFF_TEMPLATE.md for myArchitecture 9-agent system.
-->

---

## Handoff Metadata

| Field | Value |
|---|---|
| **From Agent** | {{from_agent}} (e.g., Soren, Paulo, Maia, Axel, Zoya, Nora, Enzo, Lina) |
| **To Agent** | {{to_agent}} |
| **Spec Reference** | {{spec_slug}} (e.g., `.myArchitecture/specs/{{spec_slug}}/`) |
| **Task Reference** | {{task_ids}} (e.g., TASK-010, TASK-011) |
| **Date** | {{date}} |
| **Work Item Size** | {{size}} (S / M / L / XL) |

---

## 1. Work Completed

### Primary Deliverables

- [ ] {{deliverable_1}}
- [ ] {{deliverable_2}}
- [ ] {{deliverable_3}}

### Quality Gates Passed

- [ ] Phase gate verified (status.yaml updated)
- [ ] Tests passing (if applicable)
- [ ] TRACE comments present (if implementation)
- [ ] Code review completed (if implementation)
- [ ] Documentation updated

---

## 2. Artifacts Created

| Artifact | Path | Purpose |
|---|---|---|
| {{artifact_name_1}} | `{{artifact_path_1}}` | {{artifact_purpose_1}} |
| {{artifact_name_2}} | `{{artifact_path_2}}` | {{artifact_purpose_2}} |
| {{artifact_name_3}} | `{{artifact_path_3}}` | {{artifact_purpose_3}} |

### Status Updates Made

- `status.yaml`: {{status_yaml_changes}}
- `.meta.json`: {{meta_json_changes}}
- `tasks.md`: {{tasks_md_changes}}

---

## 3. Context for Next Agent

### Summary

{{brief_summary_of_work_completed_and_current_state}}

### Important Constraints

- **{{constraint_name_1}}**: {{constraint_description_1}}
- **{{constraint_name_2}}**: {{constraint_description_2}}

### Dependencies Resolved

- {{resolved_dependency_1}}

### Dependencies Still Pending

- {{pending_dependency_1}}

### Required Reading

The receiving agent MUST read these files before proceeding:

- [ ] `{{required_reading_path_1}}` -- {{reading_purpose_1}}
- [ ] `{{required_reading_path_2}}` -- {{reading_purpose_2}}

---

## 4. Key Decisions

Decisions made during this work that the next agent must be aware of.

| # | Decision | Rationale | Decision Record |
|---|---|---|---|
| 1 | {{decision_1_topic}} | {{decision_1_rationale}} | {{decision_record_id_or_none}} |
| 2 | {{decision_2_topic}} | {{decision_2_rationale}} | {{decision_record_id_or_none}} |

### Decisions Deferred

Decisions explicitly NOT made, left for the receiving agent or user.

- {{deferred_decision_1}}

---

## 5. Open Questions

### Requires Immediate Attention

| # | Question | Impact | Recommendation |
|---|---|---|---|
| 1 | {{question_1}} | {{impact_level}} (Low / Medium / High / Critical) | {{recommendation_1}} |

### Known Issues / Technical Debt

| # | Issue | Description | Priority |
|---|---|---|---|
| 1 | {{issue_1}} | {{issue_description_1}} | {{priority}} (Low / Medium / High) |

---

## 6. Next Steps

### Primary Objectives for {{to_agent}}

1. {{objective_1}}
2. {{objective_2}}
3. {{objective_3}}

### Expected Outputs

- {{expected_output_1}}
- {{expected_output_2}}

### Success Criteria

- [ ] {{success_criterion_1}}
- [ ] {{success_criterion_2}}

### Suggested Workflow

```
{{suggested_skill_or_command_sequence}}
```

---

## Handoff Validation

### {{from_agent}} Sign-Off

- [ ] All deliverables listed above are complete
- [ ] All artifacts exist at documented paths
- [ ] status.yaml reflects current state
- [ ] No blockers remain for next agent
- [ ] This handoff document is complete

### {{to_agent}} Acknowledgment

- [ ] Handoff document reviewed
- [ ] Required reading completed
- [ ] Context understood
- [ ] Open questions reviewed
- [ ] Ready to proceed

---

**Handoff Status:** {{status}} (Pending / Acknowledged / In Progress / Complete)
**Last Updated:** {{last_updated}}

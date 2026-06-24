# Checkpoint: {{spec_slug}} -- Session {{session_number}}

**Date:** {{date}}
**Agent:** {{agent_name}}
**Spec Reference:** `.myArchitecture/specs/{{spec_slug}}/`
**Current Phase:** {{current_phase}}
**Branch:** `spec/{{spec_slug}}`
**Task IDs in Progress:** {{task_ids}}
**Status:** Mid-Session

---

## In-Flight Work Items

| Task ID | Description | Status | % Complete | Notes |
|---------|-------------|--------|------------|-------|
| {{task_id_1}} | {{task_description_1}} | In Progress | {{percent_complete_1}} | {{notes_1}} |
| {{task_id_2}} | {{task_description_2}} | Pending | {{percent_complete_2}} | {{notes_2}} |

**How to populate:**
- List every task from `tasks.md` that was being worked on during this session
- Status values: In Progress, Pending, Blocked, Under Review
- % Complete is an estimate -- be honest, not optimistic
- Notes should describe what specifically remains to be done

---

## Partial Implementations

| File | What's Done | What Remains |
|------|-------------|--------------|
| `{{file_path_1}}` | {{done_description_1}} | {{remaining_description_1}} |
| `{{file_path_2}}` | {{done_description_2}} | {{remaining_description_2}} |

**How to populate:**
- List every file created or modified during this session that is not yet complete
- "What's Done" should describe the functional state of the code/content
- "What Remains" should be specific enough for the resuming agent to continue without re-analysis
- Include both source files (`src/`) and spec artifacts (`.myArchitecture/specs/`)

---

## Known Issues

| Issue | Severity | Investigation State |
|-------|----------|---------------------|
| {{issue_description_1}} | {{severity_1}} | {{investigation_state_1}} |
| {{issue_description_2}} | {{severity_2}} | {{investigation_state_2}} |

**How to populate:**
- Severity values: Blocking, High, Medium, Low
- Investigation State should include: what you have tried, what you know, relevant error output
- For test failures: include the test ID (TC-###), expected vs actual result, and stack trace summary
- For design ambiguities: reference the requirement (REQ-F-###) and the specific unclear point

---

## Environment State

- **Branch:** `spec/{{spec_slug}}` ({{commits_ahead}} commits ahead of `main`)
- **Uncommitted changes:** {{uncommitted_changes_description}}
- **Tests passing:** {{tests_passing_count}}/{{tests_total_count}}
- **Last test run command:** `{{test_command}}`
- **status.yaml current phase:** {{status_yaml_phase}}
- **Dependencies installed:** {{dependencies_state}}
- **Config overrides:** {{config_overrides}}

**How to populate:**
- Run `git status` and `git log --oneline main..HEAD` to capture branch state
- Run the test suite and record pass/fail counts
- Read `status.yaml` and confirm the phase matches your work
- Note any environment-specific setup (env vars, running services, tool versions)

---

## Resumption Instructions

When resuming this session:

1. **Verify environment:** {{resumption_step_1}}
2. **Check branch state:** {{resumption_step_2}}
3. **Run tests to confirm baseline:** {{resumption_step_3}}
4. **Continue work:** {{resumption_step_4}}
5. **Context that won't be in the code:** {{resumption_context}}

**How to populate:**
- Step 1: Any environment setup needed (install deps, start services, set env vars)
- Step 2: Confirm you are on the correct branch and pull latest
- Step 3: Run the test suite to verify the baseline state matches this checkpoint
- Step 4: Describe the specific next action (e.g., "Continue TASK-###: implement error handling in src/module.ts")
- Context: Anything the resuming agent needs to know that is not captured in code comments or spec files (e.g., design decisions discussed with user, workarounds attempted, rationale for an approach)

---

## Spec Artifact Checklist

Use this section to track which spec artifacts were modified or need attention:

- [ ] `status.yaml` -- phase status updated
- [ ] `tasks.md` -- task checkboxes updated for completed tasks
- [ ] Test files -- any new or modified test expectations
- [ ] Implementation files -- TRACE comments present on all created/modified files
- [ ] Decision records -- any pending decisions flagged but not yet recorded

---

**This checkpoint supplements the Session Lifecycle Protocol (_shared-behaviors.md). Read this BEFORE reading other spec artifacts when resuming a session.**

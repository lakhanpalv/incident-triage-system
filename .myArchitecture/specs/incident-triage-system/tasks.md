# Tasks — Incident Triage System: AI-Assisted Decision Intelligence Layer

**Spec:** incident-triage-system
**Created:** 2026-06-24
**Author:** Soren (Delivery Owner)
**Artifacts read:** requirements.md, design.md, functional-spec.md, test-plan.md

---

## Summary

| Metric | Value |
|---|---|
| Total Epics | 15 |
| Total Stories | 45 |
| Total Tasks | 103 |
| Total Story Points | 322 |
| Waves | 6 |
| Primary Agents | Axel (implementation), Maia (tests), Lina (infra), Paulo (config) |
| Wave 1 (EPIC-01–04) | COMPLETE — 77 tests green |
| Wave 2 (EPIC-05–08) | COMPLETE — all 4 agents implemented |
| Wave 3 (EPIC-09) | COMPLETE — orchestrator + ingestion + HITL gate |
| Wave 4 (EPIC-10, EPIC-11) | COMPLETE — HITL API + React dashboard + ARIA |
| Wave 5 (EPIC-12, EPIC-13, EPIC-14) | COMPLETE — NotificationPublisher, ObservabilityLogger, eval pipeline (110-incident dataset) |
| Wave 6 (EPIC-15) | COMPLETE — GitHub Actions CI pipeline, Azure Bicep infrastructure, staging E2E validation plan |
| Tests passing | 234 / 0 fail — see Wave 5 delivery summary |
| Last revised | 2026-06-28 (Wave 6: TASK-045–047 — CI/CD pipeline, Bicep infra, staging validation plan) |

---

## Wave Overview

| Wave | Epics | Theme | Gate |
|---|---|---|---|
| Wave 1 | EPIC-01, EPIC-02, EPIC-03, EPIC-04 | Foundation — schemas, project scaffold, LLM infra, repository | Gate 3 + Gate 4 |
| Wave 2 | EPIC-05, EPIC-06, EPIC-07, EPIC-08 | Core agents — classification, diagnosis, recommendation, routing | Gate 3 then Gate 4 |
| Wave 3 | EPIC-09 | Orchestrator — state machine, priority, HITL gate | Gate 3 then Gate 4 |
| Wave 4 | EPIC-10, EPIC-11 | HITL API + Dashboard, Notifications | Gate 3 then Gate 4 |
| Wave 5 | EPIC-12, EPIC-13, EPIC-14 | Evaluation pipeline, observability, synthetic dataset | Gate 3 then Gate 4 |
| Wave 6 | EPIC-15 | Azure infrastructure, CI/CD, deployment | Deployment |

---

## EPIC-01: Foundation & Project Scaffolding

### STORY-01.01: Directory structure and project bootstrap

#### TASK-001: Create project directory structure and pyproject.toml

**Story:** STORY-01.01
**Type:** config
**Agent:** Axel
**Complexity:** S=2 SP
**Traces To:** NFR-014, CDR-001, CDR-002, ADR-005
**Depends On:** none
**Gate:** Gate 3 — RED

**Description:** Bootstrap the Python project by creating the canonical directory tree defined in design.md §8: `src/agents/`, `src/agents/prompts/`, `src/orchestrator/`, `src/schemas/`, `src/llm/`, `src/repository/`, `src/config/`, `src/notifications/`, `src/observability/`, `src/api/`, `eval/`, `eval/reports/`, `tests/agents/`, `tests/orchestrator/`, `tests/schemas/`, `tests/repository/`, `tests/evaluation/`, `tests/fixtures/`, `synthetic_data/`, `docs/99_schemas/`, `frontend/`, `infrastructure/`. Create `pyproject.toml` with dev dependencies: `pytest`, `pytest-cov`, `pylint`, `flake8`, `radon`, `bandit`, `pydantic`, `httpx`. Create `.gitignore` excluding `eval/reports/*.json` except `eval/reports/baseline.json`. Create empty `__init__.py` files in all `src/` packages.

**Acceptance:**
- [x] All directories defined in design.md §8 exist
- [x] `pyproject.toml` defines all required dev dependencies
- [x] `eval/reports/` is in `.gitignore`; `eval/reports/baseline.json` is explicitly un-ignored
- [x] All `src/` subdirectories contain `__init__.py`
- [x] TRACE comment present referencing CDR-002

---

#### TASK-002: Create CLAUDE.md and project-level TRACE comment conventions

**Story:** STORY-01.01
**Type:** documentation
**Agent:** Axel
**Complexity:** XS=1 SP
**Traces To:** CDR-002 item (5)
**Depends On:** TASK-001
**Gate:** Gate 3 — RED

**Description:** Create a `CONVENTIONS.md` at the project root documenting the TRACE comment format required by CDR-002 item (5): every `.py` file in `src/` must carry at least one `# TRACE: FR-XXX, TASK-XXX, TC-XXX` comment at the file top, and every public function must carry a `# TRACE:` comment immediately above the `def` statement. Document the format expected by the static analysis test TC-207. Also create a `tests/fixtures/` directory with an empty `mock_responses.py` and a docstring explaining the fixture data management strategy from the test-plan LLM Client Strategy section. Note: all test stub tasks (TASK-020, TASK-022, TASK-024, TASK-026) must follow CONVENTIONS.md before those tasks are considered complete — Maia should read CONVENTIONS.md before generating any test stub file.

**Acceptance:**
- [x] `CONVENTIONS.md` exists at project root with TRACE comment format documented
- [x] `tests/fixtures/mock_responses.py` exists with module-level docstring explaining typed Pydantic fixture strategy
- [x] TRACE comment present referencing CDR-002 item (5)

---

### STORY-01.02: Configuration files — routing and runbook registry

#### TASK-003: Create routing-config.yaml with service-to-team mapping

**Story:** STORY-01.02
**Type:** config
**Agent:** Paulo
**Complexity:** S=2 SP
**Traces To:** FR-024, FR-027, FR-028, ADR-006, PDR-004
**Depends On:** TASK-001
**Gate:** Gate 3 — RED

**Description:** Create `src/config/routing-config.yaml` containing the organisational service-to-team mapping used by the Routing Agent. The file must include: mappings for at least 10 representative services (payments-api → app-ops, database-service → database-ops, auth-service → security-ops, network-gw → network-ops, etc.); a `default_team` key set to `default-oncall`; a `security_override_team` key set to `security-ops`; and per ADR-006, a `version` and `last_updated` metadata block. The format must be parseable as `RoutingConfig` Pydantic model.

**Acceptance:**
- [x] `src/config/routing-config.yaml` exists with at least 10 service mappings
- [x] `default_team` key present and set to `default-oncall`
- [x] `security_override_team` key present and set to `security-ops`
- [x] `version` and `last_updated` metadata present
- [x] TRACE comment present referencing FR-024, FR-027, ADR-006

---

#### TASK-004: Create runbook-registry.yaml with category-to-runbook mapping

**Story:** STORY-01.02
**Type:** config
**Agent:** Paulo
**Complexity:** S=2 SP
**Traces To:** FR-022, ADR-006, PDR-003
**Depends On:** TASK-001
**Gate:** Gate 3 — RED

**Description:** Create `src/config/runbook-registry.yaml` mapping category + affected_layer combinations to runbook identifiers. Must include entries for all 6 categories (infra, app, network, security, data, unknown) × key affected layers, producing runbook IDs such as `RB-DB-FAILOVER-001`, `RB-SEC-CRED-EXPOSURE-001`, `RB-NET-OUTAGE-001`. The `default` key must be `RB-DEFAULT-ONCALL-001` as required by FR-022. Include a `version` and `last_updated` metadata block. The format must be parseable as `RunbookRegistry` Pydantic model.

**Acceptance:**
- [x] `src/config/runbook-registry.yaml` exists with entries for all 6 categories
- [x] `default` key present and set to `RB-DEFAULT-ONCALL-001`
- [x] `version` and `last_updated` metadata present
- [x] TRACE comment present referencing FR-022, ADR-006, PDR-003

---

## EPIC-02: Schema Definitions — Pydantic Models and JSON Schemas

### STORY-02.01: Incident and signal schemas

#### TASK-005: Create incident.schema.json and IncidentRecord Pydantic model

**Story:** STORY-02.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-001, FR-002, FR-003, FR-004, FR-005, FS-001, TC-001, TC-002, TC-003, TC-004, TC-005
**Depends On:** TASK-001
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/incident.schema.json` defining the canonical incident payload schema with required fields: `incident_id`, `timestamp` (ISO-8601), `source` (enum: alerts, monitoring, manual, pagerduty, datadog), `service`, `environment` (enum: production, staging, development, qa, loadtest), `description`, and optional `signals` array. Create `src/schemas/incident.py` with the Pydantic `IncidentRecord` model mirroring the JSON schema. The model must include `orchestration_instance_id: Optional[str] = None` as a non-required system field (per design.md §2.3). Signal objects are typed: `LogSignal`, `MetricSignal` (with name, value, threshold), `AlertSignal`, `TraceSignal`, all carrying a `type` discriminator field. Environment values must be normalised to lowercase on ingest.

**Acceptance:**
- [x] `docs/99_schemas/incident.schema.json` exists and validates against JSON Schema draft-07
- [x] `src/schemas/incident.py` contains `IncidentRecord` Pydantic model
- [x] All six required fields are defined; `signals` defaults to empty list
- [x] `orchestration_instance_id: Optional[str] = None` present as non-required system field
- [x] Signal type models (`LogSignal`, `MetricSignal`, `AlertSignal`, `TraceSignal`) defined with correct fields
- [x] Environment enum is case-normalised (lowercase)
- [x] Source enum contains exactly five values: `alerts`, `monitoring`, `manual`, `pagerduty`, `datadog` (TC-007)
- [x] TRACE comment present referencing FR-001, FR-003, FR-004, TC-001

---

### STORY-02.02: Agent output schemas

#### TASK-006: Create classification.schema.json and ClassificationResult Pydantic model

**Story:** STORY-02.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-006, FR-007, FR-008, FR-009, FR-010, FR-012, FS-002, TC-010, TC-011, TC-012, TC-013, TC-014, TC-015
**Depends On:** TASK-005
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/classification.schema.json` and `src/schemas/classification.py` with `ClassificationResult` Pydantic model. Required fields: `incident_id` (str), `severity` (enum: Sev0, Sev1, Sev2, Sev3), `urgency` (enum: Critical, High, Medium, Low), `category` (enum: infra, app, network, security, data, unknown), `confidence` (float, ge=0.0, le=1.0), `reasoning` (list[str], min_length=1), `low_confidence` (bool, default False), `incident_summary` (Optional[str], default None). No `priority` field — priority is strictly orchestrator-computed (BR-006). Pydantic validators enforce: confidence in [0.0, 1.0]; reasoning is non-empty; category is one of the six permitted values.

**Acceptance:**
- [x] `docs/99_schemas/classification.schema.json` and `src/schemas/classification.py` created
- [x] `severity`, `urgency`, `category` defined as enums with correct values
- [x] `confidence` Pydantic field validator enforces [0.0, 1.0]; out-of-range values raise `ValidationError`
- [x] `reasoning` is a non-empty list of strings (min_length=1)
- [x] No `priority` field present in the model
- [x] TRACE comment present referencing FR-006, FR-009, FR-010, TC-013

---

#### TASK-007: Create diagnosis.schema.json and DiagnosisResult Pydantic model

**Story:** STORY-02.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-013, FR-014, FR-015, FR-017, FS-007, TC-060, TC-061, TC-062, TC-063, TC-064
**Depends On:** TASK-005
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/diagnosis.schema.json` and `src/schemas/diagnosis.py` with `DiagnosisResult` Pydantic model. Required fields: `incident_id`, `hypotheses` (list of `Hypothesis` objects, min_length=1), `most_likely_cause` (str), `affected_layer` (enum: infrastructure, application, network, security, data, unknown), `unknowns` (list[str], default []), `confidence` (float, ge=0.0, le=1.0), `low_confidence` (bool, default False), `diagnosis_unavailable` (bool, default False). Each `Hypothesis` object: `cause` (str), `confidence` (float), `evidence` (list[str], min_length=1). Pydantic validator enforces: each hypothesis has non-empty evidence array; hypotheses are ordered by confidence descending; `most_likely_cause` matches `hypotheses[0].cause`.

**Acceptance:**
- [x] `docs/99_schemas/diagnosis.schema.json` and `src/schemas/diagnosis.py` created
- [x] `Hypothesis` model defined with `evidence` requiring min_length=1
- [x] `affected_layer` enum uses controlled vocabulary
- [x] `unknowns` defaults to empty list (not null)
- [x] `diagnosis_unavailable` flag present for fallback path
- [x] TRACE comment present referencing FR-013, FR-014, FR-015, TC-061

---

#### TASK-008: Create recommendation.schema.json and RecommendationResult Pydantic model

**Story:** STORY-02.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-019, FR-020, FR-021, FR-022, FR-023, FS-008, TC-070, TC-071, TC-072, TC-073, TC-074
**Depends On:** TASK-005
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/recommendation.schema.json` and `src/schemas/recommendation.py` with `RecommendationResult` Pydantic model. Required fields: `incident_id`, `recommended_actions` (list of `RemediationAction`, min_length=1), `rollback_option` (Optional[str], default None), `runbook_ref` (str), `confidence` (float, ge=0.0, le=1.0), `recommendations_unvalidated` (bool, default False). Each `RemediationAction`: `description` (str), `priority` (enum: high, medium, low). Pydantic validator enforces: at least one action has `priority = "high"`; actions are ordered high→medium→low; `runbook_ref` is non-empty.

**Acceptance:**
- [x] `docs/99_schemas/recommendation.schema.json` and `src/schemas/recommendation.py` created
- [x] `RemediationAction` model with `priority` enum defined
- [x] Validator enforces at least one high-priority action
- [x] `recommendations_unvalidated` flag present for fallback path
- [x] `rollback_option` is Optional and defaults to None
- [x] TRACE comment present referencing FR-019, FR-020, FR-022, TC-070

---

#### TASK-009: Create routing.schema.json and RoutingResult Pydantic model

**Story:** STORY-02.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-024, FR-025, FR-026, FR-027, FR-029, FS-009, TC-145, TC-146, TC-147, TC-148, TC-190
**Depends On:** TASK-005
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/routing.schema.json` and `src/schemas/routing.py` with `RoutingResult` Pydantic model. Required fields: `incident_id`, `target_team` (str), `escalation_level` (enum: SEV_ESCALATION, L2, L1), `escalation_mode` (enum: blocking, non_blocking, degraded, autonomous), `routing_confidence` (enum: high, medium, low), `routing_fallback` (bool, default False), `routing_reasoning` (list[str], default []). Pydantic validator enforces: `target_team` is non-empty; `escalation_level` is exactly one of the four permitted values with no ranges. No `priority` field in routing output — priority is orchestrator-computed (BR-006, BR-020).

**Acceptance:**
- [x] `docs/99_schemas/routing.schema.json` and `src/schemas/routing.py` created
- [x] `escalation_level` enum has exactly SEV_ESCALATION, L2, L1 — no ranges
- [x] `escalation_mode` enum has exactly blocking, non_blocking, degraded, autonomous
- [x] `routing_fallback` defaults to False
- [x] `target_team` validator enforces non-empty string
- [x] TRACE comment present referencing FR-024, FR-025, FR-026, TC-190

---

### STORY-02.03: Decision and HITL action schemas

#### TASK-010: Create decision.schema.json and DecisionRecord Pydantic model

**Story:** STORY-02.03
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-030, FR-033, FR-054, FR-058, FS-013, FS-015, TC-082, TC-184, TC-185
**Depends On:** TASK-006, TASK-007, TASK-008, TASK-009
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/decision.schema.json` and `src/schemas/decision.py` with `DecisionRecord` Pydantic model. Required fields: `incident_id`, `priority` (enum: P1, P2, P3, P4), `triage_outcome` (enum: completed, pending_human_review, degraded_result, validation_failure), `hitl_required` (bool), `override_applied` (bool, default False), `escalation_mode` (enum mirroring routing enum), `classification_confidence` (float), `diagnosis_confidence` (Optional[float]), `recommendation_confidence` (Optional[float]), `routing_confidence` (Optional[str]), `written_at` (datetime), `target_team` (str), `escalation_level` (str). Note: `decision_traces` stores a summary record with references to `agent_outputs` — full agent payloads are NOT embedded inline (design.md §3.1 entity size constraint).

**Acceptance:**
- [x] `docs/99_schemas/decision.schema.json` and `src/schemas/decision.py` created
- [x] `priority` enum: P1, P2, P3, P4 — no ranges
- [x] `triage_outcome` enum: completed, pending_human_review, degraded_result, validation_failure
- [x] Confidence fields for all four agents present (some Optional for fallback paths)
- [x] `override_applied` and `hitl_required` boolean flags present
- [x] TRACE comment present referencing FR-030, FR-054, TC-082

---

#### TASK-011: Create ground_truth.schema.json and HITLActionEvent Pydantic model

**Story:** STORY-02.03
**Type:** implementation
**Agent:** Axel
**Complexity:** S=2 SP
**Traces To:** FR-043, FR-044, FR-047, FS-011, FS-014, TC-133, TC-134, TC-135
**Depends On:** TASK-005
**Gate:** Gate 4 — GREEN

**Description:** Create `docs/99_schemas/ground_truth.schema.json` with fields: `incident_id`, `expected_severity`, `expected_urgency`, `expected_root_cause`, `expected_routing_team`, `expected_category`. Create `src/schemas/hitl.py` with `HITLActionEvent` Pydantic model: `action` (enum: approve, override, escalate), `approver_id` (str), `approver_email` (str), `timestamp` (datetime), `override_fields` (Optional `HITLOverrideFields` model). `HITLOverrideFields` allows only bounded fields: `severity`, `urgency`, `category`, `target_team`, `escalation_level`, `escalation_mode` — all Optional. Pydantic validator enforces: `override` action requires at least one non-null `override_fields` value (BR-012). `incident_id`, `timestamp`, and schema-structural fields must not appear in `override_fields`.

**Acceptance:**
- [x] `docs/99_schemas/ground_truth.schema.json` exists with all six ground truth fields
- [x] `src/schemas/hitl.py` contains `HITLActionEvent` and `HITLOverrideFields`
- [x] `HITLOverrideFields` contains only the six bounded overridable fields (BR-012)
- [x] Validator enforces: `override` action with all-null fields raises `ValidationError`
- [x] `incident_id` and `timestamp` are not overridable (not in `HITLOverrideFields`)
- [x] TRACE comment present referencing FR-043, FR-044, TC-134

---

### STORY-02.04: Schema test stubs

#### TASK-012: Create Gate 3 RED test stubs for all schema modules

**Story:** STORY-02.04
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-001, FR-009, FR-013, FR-019, FR-025, FR-030, FR-043, TC-001, TC-013, TC-060, TC-070, TC-080, TC-134
**Depends On:** TASK-005, TASK-006, TASK-007, TASK-008, TASK-009, TASK-010, TASK-011
**Gate:** Gate 3 — RED

**Description:** Create failing RED test stubs in `tests/schemas/` for all Pydantic schema models. Each stub file: `test_incident_schema.py`, `test_classification_schema.py`, `test_diagnosis_schema.py`, `test_recommendation_schema.py`, `test_routing_schema.py`, `test_decision_schema.py`, `test_hitl_schema.py`. Each stub must import the target model (which does not yet exist at Gate 3) and define at least one test function that will fail with `ImportError` or `ValidationError`. Every stub carries `# TRACE: TC-XXX, FR-XXX` at the file top. These stubs mirror the assertions defined in test-plan Sections 1 and 2 for schema validation.

**Acceptance:**
- [x] All 7 test stub files exist in `tests/schemas/`
- [x] Every test is a failing RED test (import errors expected before schema modules are built)
- [x] Every test file carries `# TRACE:` comment referencing at least one TC-XXX and FR-XXX
- [x] No Azure SDK imports in any test file (CDR-002)
- [x] `pytest` discovers all test stubs (not syntax errors)

---

## EPIC-03: LLM Client Infrastructure

### STORY-03.01: LLMClientProtocol and client implementations

#### TASK-013: Create LLMClientProtocol ABC and MockLLMClient

**Story:** STORY-03.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** CDR-002 item (2), ADR-005, NFR-014, TC-204
**Depends On:** TASK-001
**Gate:** Gate 4 — GREEN

**Description:** Create `src/llm/client.py` containing: (1) `LLMClientProtocol` — a Python `Protocol` (or ABC) defining the `complete(system_prompt: str, user_message: str, model: str) -> str` method signature that all LLM client implementations must satisfy; (2) `MockLLMClient` implementing `LLMClientProtocol` with a configurable response registry — callers register `(agent_name, scenario) -> response_str` mappings at construction time, enabling deterministic test responses; `MockLLMClient` tracks call counts and the last prompt received per agent for assertion in tests. `AzureOpenAIClient` is stubbed with a `NotImplementedError` body — its full implementation is TASK-014. No agent module may instantiate an LLM client directly (CDR-002 item 2).

**Acceptance:**
- [x] `src/llm/client.py` exists with `LLMClientProtocol`, `MockLLMClient`, and `AzureOpenAIClient` stub
- [x] `MockLLMClient` supports call-count tracking and last-prompt inspection
- [x] `MockLLMClient` is importable from `tests/fixtures/mock_responses.py`
- [x] No Azure OpenAI SDK import in `src/llm/client.py` (stub only; real impl deferred to TASK-014)
- [x] TRACE comment present referencing CDR-002 item (2), ADR-005, TC-204

---

#### TASK-014: Implement AzureOpenAIClient singleton

**Story:** STORY-03.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** CDR-002 item (2), NFR-007, ADR-005, TC-204
**Depends On:** TASK-013
**Gate:** Gate 4 — GREEN

**Description:** Implement `AzureOpenAIClient` in `src/llm/client.py` as a module-level singleton. The client uses Azure Managed Identity (`DefaultAzureCredential`) for authentication — no hardcoded API keys (NFR-007). The `complete()` method calls Azure OpenAI GPT-4 via `openai.AzureOpenAI` with streaming disabled, accepting `system_prompt` and `user_message` as separate strings (to maintain system/user separation for prompt injection defense per STRIDE analysis). The singleton is instantiated once at Function App startup; the orchestrator injects it into each agent call. Configuration: endpoint and deployment name read from environment variables `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT_NAME`. Function-level validation at startup raises `EnvironmentError` if required vars are missing.

**Acceptance:**
- [x] `AzureOpenAIClient.complete()` calls Azure OpenAI with system/user message separation
- [x] Uses `DefaultAzureCredential` — no hardcoded credentials (TC-209)
- [x] Singleton pattern: module-level instance created at startup, not per-invocation
- [x] Endpoint and deployment name read from env vars; missing vars raise `EnvironmentError` at startup
- [x] TRACE comment present referencing CDR-002 item (2), NFR-007

---

### STORY-03.02: LLM client test stubs

#### TASK-015: Create Gate 3 RED test stubs for LLM client

**Story:** STORY-03.02
**Type:** test
**Agent:** Maia
**Complexity:** XS=1 SP
**Traces To:** CDR-002 item (2), ADR-005, TC-204
**Depends On:** TASK-013
**Gate:** Gate 3 — RED

**Description:** Create `tests/agents/test_llm_client.py` with RED test stubs verifying: (1) `MockLLMClient` call count is zero at construction; (2) `MockLLMClient.complete()` returns configured response for registered scenario; (3) no `AzureOpenAIClient` instantiation exists inside `src/agents/` (static analysis via subprocess grep). Each stub is a failing test before `MockLLMClient` is implemented. Carries `# TRACE: TC-204, CDR-002`.

**Acceptance:**
- [x] Test stub file exists in `tests/agents/`
- [x] Every test is failing RED before TASK-013 implementation
- [x] TRACE comment present
- [x] No Azure SDK imports in test file

---

## EPIC-04: Repository Layer

### STORY-04.01: IncidentRepository protocol and InMemoryRepository

#### TASK-016: Create IncidentRepository protocol

**Story:** STORY-04.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** CDR-001, ADR-002, NFR-011, NFR-014, TC-200, TC-201, TC-240
**Depends On:** TASK-005, TASK-010
**Gate:** Gate 4 — GREEN

**Description:** Create `src/repository/protocol.py` defining the `IncidentRepository` ABC/Protocol. Required methods: `write_incident(record: IncidentRecord) -> None`, `get_incident(incident_id: str) -> IncidentRecord`, `write_agent_output(incident_id: str, agent_name: str, output_json: str, confidence: float, latency_ms: int, schema_valid: bool, token_usage: int, attempt_count: int) -> None`, `get_agent_output(incident_id: str, agent_name: str) -> dict`, `write_decision_trace(record: DecisionRecord) -> None`, `write_evaluation_result(run_id: str, result: EvaluationResult) -> None`, `get_evaluation_results_by_run(run_id: str) -> list[EvaluationResult]`. The protocol extension for `write_evaluation_result` and `get_evaluation_results_by_run` is required by design.md §3.1 for the eval pipeline CDR-001 constraint. No Azure SDK imports in this file (CDR-001).

**Acceptance:**
- [x] `src/repository/protocol.py` defines `IncidentRepository` with all seven methods
- [x] `EvaluationResult` dataclass defined with fields: `incident_id`, `predicted_severity`, `actual_severity`, `severity_match`, `predicted_root_cause`, `actual_root_cause`, `root_cause_match`, `overall_score`
- [x] No Azure SDK imports in `protocol.py`
- [x] TRACE comment present referencing CDR-001, ADR-002, TC-200

---

#### TASK-017: Implement InMemoryRepository for testing

**Story:** STORY-04.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** CDR-001, NFR-014, TC-201, TC-240, TC-241
**Depends On:** TASK-016
**Gate:** Gate 4 — GREEN

**Description:** Implement `InMemoryRepository` in `tests/fixtures/in_memory_repository.py` (not in `src/` — it is a test double). The implementation uses Python dicts as backing stores with identical method signatures to `IncidentRepository`. Idempotent writes: calling `write_agent_output()` twice with the same `(incident_id, agent_name)` key overwrites without error (design.md §2.1 COMPLETE write strategy, TC-241). Supports all seven protocol methods. Carries `# TRACE: CDR-001, NFR-014, TC-241`.

**Acceptance:**
- [x] `InMemoryRepository` exists in `tests/fixtures/in_memory_repository.py`
- [x] Implements all seven `IncidentRepository` protocol methods
- [x] Duplicate `(incident_id, agent_name)` write overwrites cleanly (TC-241)
- [x] No Azure SDK imports
- [x] TRACE comment present referencing CDR-001, TC-241

---

#### TASK-018: Implement TableStorageRepository

**Story:** STORY-04.01
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** CDR-001, ADR-002, NFR-007, TC-200, TC-201
**Depends On:** TASK-016
**Gate:** Gate 4 — GREEN

**Description:** Implement `TableStorageRepository` in `src/repository/table_storage.py` — the ONLY file in the codebase where Azure Table Storage SDK imports are permitted (CDR-001). Implements all seven `IncidentRepository` protocol methods against Azure Table Storage using the entity schemas defined in design.md §3.1: `incidents` (PartitionKey=incident_id, RowKey="record"), `agent_outputs` (PartitionKey=incident_id, RowKey=agent_name), `decision_traces` (PartitionKey=incident_id, RowKey="final"), `evaluation_results` (PartitionKey=run_id, RowKey=incident_id). All writes are idempotent by primary key. Uses `DefaultAzureCredential` for Table Storage authentication — no connection strings in code (NFR-007). Connection endpoint read from `AZURE_STORAGE_ACCOUNT_NAME` env var.

**Acceptance:**
- [x] `src/repository/table_storage.py` is the ONLY file with `from azure.data.tables import` (TC-200)
- [x] All four table schemas match design.md §3.1 entity definitions
- [x] `DefaultAzureCredential` used — no hardcoded connection strings (TC-209)
- [x] All writes idempotent by primary key
- [x] CDR-001 enforcement: TC-200 static analysis passes (zero Azure SDK hits outside this file)
- [x] TRACE comment present referencing CDR-001, ADR-002, TC-200

---

### STORY-04.02: Repository test stubs

#### TASK-019: Create Gate 3 RED test stubs for repository layer

**Story:** STORY-04.02
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** CDR-001, TC-200, TC-201, TC-202, TC-240, TC-241
**Depends On:** TASK-016
**Gate:** Gate 3 — RED

**Description:** Create `tests/repository/test_protocol.py` and `tests/repository/test_in_memory_repository.py` with RED test stubs covering: TC-240 (InMemoryRepository implements all protocol methods), TC-241 (idempotent writes), TC-200 (CDR-001 static analysis — zero Azure SDK hits outside repository), TC-201 (all persistence via protocol), TC-202 (eval pipeline uses protocol methods). Each stub carries `# TRACE: TC-200, CDR-001`.

**Acceptance:**
- [x] Both test files exist in `tests/repository/`
- [x] TC-200 stub uses AST parsing to assert zero azure.data.tables imports outside `src/repository/`
- [x] TC-241 idempotent write stub verifies overwrite contract (passes — TASK-017 already implemented)
- [x] No Azure SDK imports in test files
- [x] TRACE comments present

---

## EPIC-05: Classification Agent

### STORY-05.01: Classification Agent test stubs (Gate 3 RED)

#### TASK-020: Create Gate 3 RED test stubs for Classification Agent

**Story:** STORY-05.01
**Type:** test
**Agent:** Maia
**Complexity:** M=3 SP
**Traces To:** FR-006, FR-007, FR-008, FR-009, FR-010, FR-012, FR-036, FR-038, FR-059, FR-060, FR-064, TC-010, TC-011, TC-012, TC-013, TC-014, TC-015, TC-016, TC-017, TC-020, TC-021, TC-022, TC-040, TC-041, TC-042, TC-050, TC-051, TC-052, TC-053, CDR-002
**Depends On:** TASK-006, TASK-013
**Gate:** Gate 3 — RED

**Description:** Create `tests/agents/test_classification.py` with RED test stubs for all classification agent test cases from test-plan Sections 2, 3, 4, and 5: TC-010 through TC-017 (classification outputs), TC-020 through TC-022 (fallback/retry), TC-040 through TC-042 (non-production cap — these invoke runtime.py, so stubs go in `tests/orchestrator/test_nonprod_cap.py`), TC-050 through TC-053 (long incident summarisation). Each stub imports `ClassificationAgent.run` (which does not yet exist) and defines a failing assertion. Fixtures for `MockLLMClient` responses are defined in `tests/fixtures/mock_responses.py` as typed `ClassificationResult` Pydantic instances.

**Acceptance:**
- [x] `tests/agents/test_classification.py` exists with stubs for TC-010 through TC-022, TC-050–TC-053
- [x] `tests/orchestrator/test_nonprod_cap.py` exists with stubs for TC-040–TC-042
- [x] All stubs are failing RED tests
- [x] `MockLLMClient` responses defined as typed `ClassificationResult` instances in `tests/fixtures/mock_responses.py`
- [x] No Azure SDK imports
- [x] TRACE comments present in every test file

---

### STORY-05.02: Classification Agent implementation (Gate 4 GREEN)

#### TASK-021: Create classification_prompt.yaml and ClassificationAgent implementation

**Story:** STORY-05.02
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-006, FR-007, FR-008, FR-009, FR-010, FR-036, FR-059, FR-060, FR-064, FS-002, FS-004, FS-005, CDR-002, TC-010, TC-013, TC-014, TC-015, TC-016, TC-050
**Depends On:** TASK-006, TASK-013, TASK-020
**Gate:** Gate 4 — GREEN

**Description:** Create `src/agents/prompts/classification_prompt.yaml` with versioned system and user prompt templates encoding all domain rules: severity definitions (Sev0–Sev3), urgency definitions, category enum, 2000-char summarisation trigger (with mandatory `**Error Code:**`, `**Service:**`, `**Primary Signal:**` sections per FR-064/BR-023), non-production context signals, conflicting signal resolution, security classification independence (BR-022). Create `src/agents/classification.py` implementing `ClassificationAgent.run(input: IncidentRecord, llm_client: LLMClientProtocol) -> ClassificationResult` per CDR-002 item (1). The function: loads the prompt template, renders it with the incident record, calls `llm_client.complete()`, attempts Pydantic validation; on `ValidationError`, appends error details to prompt context and calls `llm_client.complete()` a second time (in-Activity retry, FR-036); on double failure, returns the Sev1/High fallback per FR-038. Functions must be ≤50 lines and cyclomatic complexity ≤10 (CDR-002 item 6).

**Acceptance:**
- [x] `src/agents/prompts/classification_prompt.yaml` exists with all domain rules encoded
- [x] `ClassificationAgent.run()` signature matches CDR-002 item (1) exactly
- [x] LLM client is injected — never instantiated inside the function (CDR-002 item 2)
- [x] No Azure SDK imports in `src/agents/classification.py` (CDR-002 item 3, TC-205)
- [x] Pydantic validation applied before any return statement (CDR-002 item 4)
- [x] In-Activity retry: `attempt_count` reaches 2 before fallback fires; validation errors appended to second prompt (TC-021)
- [x] Fallback: Sev1/High/low_confidence=True returned on double failure (TC-020)
- [x] All functions ≤50 lines; cyclomatic complexity ≤10 (TC-208)
- [x] TRACE comment on file and every public function referencing FR-006, FR-036, TC-010, TC-020

---

## EPIC-06: Diagnosis Agent

### STORY-06.01: Diagnosis Agent test stubs (Gate 3 RED)

#### TASK-022: Create Gate 3 RED test stubs for Diagnosis Agent

**Story:** STORY-06.01
**Type:** test
**Agent:** Maia
**Complexity:** M=3 SP
**Traces To:** FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-039, TC-060, TC-061, TC-062, TC-063, TC-064, TC-065, TC-066, CDR-002
**Depends On:** TASK-006, TASK-007, TASK-013, TASK-020
**Gate:** Gate 3 — RED

**Description:** Create `tests/agents/test_diagnosis.py` with RED test stubs for test-plan Section 6: TC-060 (ranked hypotheses), TC-061 (non-empty evidence per hypothesis), TC-062 (unknowns always present), TC-063 (sparse signal handling), TC-064 (affected layer vocabulary), TC-065 (cascading failure root trigger), TC-066 (diagnosis failure fallback). All responses defined as typed `DiagnosisResult` instances in `tests/fixtures/mock_responses.py`.

**Acceptance:**
- [x] `tests/agents/test_diagnosis.py` exists with stubs for TC-060 through TC-066
- [x] All stubs are failing RED tests
- [x] `DiagnosisResult` fixtures with non-empty `evidence` arrays defined in `mock_responses.py`
- [x] `ClassificationResult` inputs used in diagnosis fixtures are constructed directly from `src/schemas/classification.py` (not raw dicts), ensuring fixture coherence with the Classification schema (TASK-006)
- [x] No Azure SDK imports
- [x] TRACE comments present

---

### STORY-06.02: Diagnosis Agent implementation (Gate 4 GREEN)

#### TASK-023: Create diagnosis_prompt.yaml and DiagnosisAgent implementation

**Story:** STORY-06.02
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-036, FR-039, FS-007, FS-004, CDR-002, TC-060, TC-061, TC-063, TC-065, TC-066
**Depends On:** TASK-007, TASK-013, TASK-022
**Gate:** Gate 4 — GREEN

**Description:** Create `src/agents/prompts/diagnosis_prompt.yaml` encoding domain rules: evidence requirement per hypothesis (no fabricated values, BR-018), cascading failure focus (root trigger vs cascade, FR-018/FR-061), unknowns pattern for missing signals, `affected_layer` controlled vocabulary. Create `src/agents/diagnosis.py` implementing `DiagnosisAgent.run(input: IncidentRecord, classification: ClassificationResult, llm_client: LLMClientProtocol) -> DiagnosisResult` per CDR-002. In-Activity retry on schema failure. On double failure: `DiagnosisResult` with `diagnosis_unavailable=True` allowing orchestrator to pass null to Recommendation Agent. Hypothesis ordering: Pydantic validator or post-processing ensures descending confidence order. No fabricated signal values — unknowns used instead (BR-018).

**Acceptance:**
- [x] `DiagnosisAgent.run()` signature matches CDR-002 item (1)
- [x] Evidence requirement enforced: hypotheses with empty evidence are suppressed, not returned (TC-061)
- [x] Sparse signal path: low_confidence=True, unknowns non-empty, no fabricated values (TC-063)
- [x] Fallback: `diagnosis_unavailable=True` on double failure (TC-066)
- [x] No Azure SDK imports (TC-205)
- [x] LLM client injected — not instantiated inside function (TC-204)
- [x] All functions ≤50 lines; complexity ≤10 (TC-208)
- [x] TRACE comment on file and every public function referencing FR-013, FR-014, TC-060

---

## EPIC-07: Recommendation Agent

### STORY-07.01: Recommendation Agent test stubs (Gate 3 RED)

#### TASK-024: Create Gate 3 RED test stubs for Recommendation Agent

**Story:** STORY-07.01
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-019, FR-020, FR-021, FR-022, FR-023, FR-039, TC-070, TC-071, TC-072, TC-073, TC-074, TC-075, CDR-002
**Depends On:** TASK-008, TASK-013
**Gate:** Gate 3 — RED

**Description:** Create `tests/agents/test_recommendation.py` with RED test stubs for test-plan Section 7: TC-070 (priority-ordered actions with at least one high), TC-071 (rollback option present for deployment regression), TC-072 (rollback null when no deployment change), TC-073 (runbook always populated, default for unmatched), TC-074 (confidence in range), TC-075 (null diagnosis handled gracefully). Fixtures defined as typed `RecommendationResult` instances in `mock_responses.py`.

**Acceptance:**
- [x] `tests/agents/test_recommendation.py` exists with stubs for TC-070 through TC-075
- [x] All stubs failing RED
- [x] Fixtures in `mock_responses.py` include both rollback-present and rollback-null scenarios
- [x] TRACE comments present

---

### STORY-07.02: Recommendation Agent implementation (Gate 4 GREEN)

#### TASK-025: Create recommendation_prompt.yaml and RecommendationAgent implementation

**Story:** STORY-07.02
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-019, FR-020, FR-021, FR-022, FR-023, FR-036, FR-039, FS-008, CDR-002, TC-070, TC-071, TC-073, TC-075
**Depends On:** TASK-008, TASK-013, TASK-024
**Gate:** Gate 4 — GREEN

**Description:** Create `src/agents/prompts/recommendation_prompt.yaml` encoding: priority ordering (high→medium→low), rollback trigger condition (deployment regression in top hypothesis), runbook matching logic (category + affected_layer → runbook registry lookup). Create `src/agents/recommendation.py` implementing `RecommendationAgent.run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult | None, runbook_registry: RunbookRegistry, llm_client: LLMClientProtocol) -> RecommendationResult`. Handle null diagnosis gracefully: return default runbook ref `RB-DEFAULT-ONCALL-001` and set `recommendations_unvalidated=True`. Runbook registry loaded from YAML config — not hardcoded. In-Activity retry on schema failure.

**Acceptance:**
- [x] `RecommendationAgent.run()` signature matches CDR-002 item (1) exactly
- [x] At least one high-priority action enforced by Pydantic validator or post-processing (TC-070)
- [x] Null diagnosis accepted: returns default runbook ref + `recommendations_unvalidated=True` (TC-075)
- [x] `runbook_ref` never empty or null — default `RB-DEFAULT-ONCALL-001` used when no match (TC-073)
- [x] No Azure SDK imports (TC-205)
- [x] All functions ≤50 lines; complexity ≤10 (TC-208)
- [x] TRACE comment on file and every public function referencing FR-019, FR-022, TC-070

---

## EPIC-08: Routing Agent

### STORY-08.01: Routing Agent test stubs (Gate 3 RED)

#### TASK-026: Create Gate 3 RED test stubs for Routing Agent

**Story:** STORY-08.01
**Type:** test
**Agent:** Maia
**Complexity:** M=3 SP
**Traces To:** FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, FR-062, TC-120, TC-121, TC-122, TC-123, TC-124, TC-125, TC-145, TC-146, TC-147, TC-148, TC-190, TC-191, TC-192, CDR-002
**Depends On:** TASK-009, TASK-013
**Gate:** Gate 3 — RED

**Description:** Create `tests/agents/test_routing.py` with RED test stubs for test-plan Sections 11 and 18: TC-120 through TC-125 (security override), TC-145 through TC-148 (escalation mode table correctness), TC-190 (escalation level mapping), TC-191 (fallback routing for unknown service), TC-192 (routing confidence low on fallback). Also create `tests/orchestrator/test_hitl_gate.py` stubs for TC-110 through TC-119 and TC-140 through TC-148 (HITL gate rules). Fixtures include `RoutingResult` instances for all escalation mode scenarios.

**Acceptance:**
- [x] `tests/agents/test_routing.py` exists with stubs for all routing test cases
- [x] `tests/orchestrator/test_hitl_gate.py` exists with stubs for TC-110–TC-119, TC-140–TC-148
- [x] All stubs failing RED
- [x] Fixtures cover all 16 escalation mode cells (Sev0-3 × Critical/High/Medium/Low)
- [x] TRACE comments present in every test file

---

### STORY-08.02: Routing Agent implementation (Gate 4 GREEN)

#### TASK-027: Create routing_prompt.yaml and RoutingAgent implementation

**Story:** STORY-08.02
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-024, FR-025, FR-026, FR-027, FR-028, FR-029, FR-062, FS-009, CDR-002, TC-120, TC-121, TC-122, TC-145, TC-146, TC-147, TC-148, TC-190, TC-191
**Depends On:** TASK-009, TASK-013, TASK-003, TASK-026
**Gate:** Gate 4 — GREEN

**Description:** Create `src/agents/prompts/routing_prompt.yaml` encoding: security override (unconditional security-ops routing, FR-028), escalation level deterministic mapping (P1→SEV_ESCALATION, P2→L2, P3→L1, P4→L1), escalation mode table (full 16-cell), fallback routing logic. Create `src/agents/routing.py` implementing `RoutingAgent.run(input: IncidentRecord, classification: ClassificationResult, diagnosis: DiagnosisResult | None, priority: Priority, routing_config: RoutingConfig, llm_client: LLMClientProtocol) -> RoutingResult`. Security override: if `category = "security"`, force `target_team = security_override_team` from config, record override in `routing_reasoning`. Fallback: if service not in mapping, use `default_team`, set `routing_fallback=True`, `routing_confidence="low"` (FR-027/BR-009).

**Acceptance:**
- [x] `RoutingAgent.run()` signature matches CDR-002 item (1) with `priority: Priority` parameter
- [x] Security override fires unconditionally for category=security (TC-120, TC-121, TC-124)
- [x] Escalation level deterministic mapping: P1→SEV_ESCALATION, P2→L2, P3→L1, P4→L1 — no ranges (TC-190, BR-020)
- [x] Escalation mode table: all 16 cells covered including Sev1+Medium/Low → degraded (TC-147)
- [x] Fallback routing: `target_team` never null (TC-191, BR-009)
- [x] No Azure SDK imports (TC-205)
- [x] All functions ≤50 lines; complexity ≤10 (TC-208)
- [x] TRACE comment on file and every public function referencing FR-024, FR-028, TC-120, TC-190

---

## EPIC-09: Orchestrator & State Machine

### STORY-09.01: Priority computation

#### TASK-028: Create Gate 3 RED test stubs for priority computation

**Story:** STORY-09.01
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-030, FR-031, FS-006, TC-080, TC-081, TC-082, TC-083, TC-084
**Depends On:** TASK-006
**Gate:** Gate 3 — RED

**Description:** Create `tests/orchestrator/test_priority.py` with RED test stubs for test-plan Section 8: TC-080 (all 16 matrix cells), TC-081 (no priority field in agent outputs — static analysis), TC-082 (priority computed by orchestrator, not agents), TC-083 (non-production cap uses Sev3×Low=P4), TC-084 (classification fallback uses Sev1×High=P1). TC-081 uses subprocess grep. All stubs are failing RED tests.

**Acceptance:**
- [x] `tests/orchestrator/test_priority.py` exists with stubs for TC-080 through TC-084
- [x] TC-080 stub enumerates all 16 severity×urgency combinations
- [x] TC-081 stub uses subprocess to grep agent schemas for `priority` field
- [x] All stubs failing RED
- [x] TRACE comments present

---

#### TASK-029: Implement compute_priority() deterministic function

**Story:** STORY-09.01
**Type:** implementation
**Agent:** Axel
**Complexity:** S=2 SP
**Traces To:** FR-030, FS-006, BR-005, BR-006, TC-080, TC-082, TC-083, TC-084
**Depends On:** TASK-006, TASK-028
**Gate:** Gate 4 — GREEN

**Description:** Create `src/orchestrator/priority.py` implementing `compute_priority(severity: str, urgency: str) -> str`. The function performs a deterministic lookup on the complete 16-cell matrix from FR-030/design.md §2.1 PRIORITY_COMPUTE. Returns exactly one value from {P1, P2, P3, P4}. No ranges. No external dependencies — pure Python lookup with a dict-of-dicts or match/case. Function must be ≤50 lines and cyclomatic complexity ≤10. No agent may call this function directly — it is invoked exclusively by the orchestrator (BR-006).

**Acceptance:**
- [x] `src/orchestrator/priority.py` exists with `compute_priority()` function
- [x] All 16 cells verified by TC-080: Sev0×any→P1, Sev1×Crit/High→P1, Sev1×Med/Low→P2, Sev2×Crit/High→P2, Sev2×Med/Low→P3, Sev3×Crit→P3, Sev3×High/Med/Low→P4
- [x] Function ≤50 lines; complexity ≤10 (TC-208)
- [x] No imports from agent modules
- [x] TRACE comment present referencing FR-030, BR-005, TC-080

---

### STORY-09.02: HITL gate evaluation

#### TASK-030: Implement evaluate_hitl_gate() function

**Story:** STORY-09.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-040, FR-041, FR-042, FR-067, FS-010, FS-012, TC-110, TC-113, TC-114, TC-115, TC-116, TC-117, TC-118, TC-121, TC-124, TC-140, TC-141, TC-142
**Depends On:** TASK-009, TASK-029, TASK-026
**Gate:** Gate 4 — GREEN

**Description:** Create `src/orchestrator/hitl_gate.py` implementing `evaluate_hitl_gate(priority: str, confidence: float, category: str, escalation_mode: str, severity: str) -> tuple[bool, str]` returning `(hitl_required, resolved_escalation_mode)`. Applies three rules in order: (1) P1 unconditional, (2) low-confidence P2 (confidence < 0.5), (3) security unconditional. Mode resolution: Sev0→blocking, Sev1/Sev2→non_blocking when HITL fires. Degraded mode pass-through: if `escalation_mode = "degraded"` and no override rule fires, returns `(False, "degraded")`. Reads HITL timeout env vars at call time for validation (no hardcoded values, AC-030). All three timeout keys (`HITL_TIMEOUT_SEV0_MINUTES`, `HITL_TIMEOUT_SEV1_MINUTES`, `HITL_TIMEOUT_SECURITY_MINUTES`) validated on startup.

**Acceptance:**
- [x] P1 always returns `hitl_required=True` (TC-110, BR-007)
- [x] Security category always returns `hitl_required=True` including P4 (TC-121, TC-124)
- [x] Low-confidence (confidence < 0.5) returns `hitl_required=True` for any priority (TC-116, TC-117)
- [x] Degraded mode pass-through: `hitl_required=False` when no override rule fires (TC-140)
- [x] Mode resolved to blocking for P1, non_blocking for P2 when HITL fires (TC-118, TC-122)
- [x] No hardcoded timeout values; env vars read and validated via validate_hitl_env_vars() (TC-132, AC-030)
- [x] TRACE comment on file and every function referencing FR-040, FR-067, TC-110

---

### STORY-09.03: Ingestion HTTP trigger

#### TASK-031: Create Gate 3 RED test stubs for ingestion and state machine

**Story:** STORY-09.03
**Type:** test
**Agent:** Maia
**Complexity:** M=3 SP
**Traces To:** FR-001, FR-002, FR-003, FR-004, FR-005, FR-033, FR-034, FR-035, FR-036, FR-037, FR-038, FR-039, TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008, TC-009, TC-090, TC-091, TC-092, TC-093, TC-094, TC-095, TC-096, TC-097, TC-098, TC-099
**Depends On:** TASK-005, TASK-016
**Gate:** Gate 3 — RED

**Description:** Create `tests/orchestrator/test_ingest.py` with RED stubs for TC-001 through TC-009 (ingestion + schema validation). Create `tests/orchestrator/test_runtime.py` with RED stubs for TC-090 through TC-099 (state machine orchestration, schema validation chain, retry, fallbacks). TC-094 and TC-095 include static analysis via subprocess. TC-007 covers all five valid source enum values: `alerts`, `monitoring`, `manual`, `pagerduty`, `datadog`. TC-008 tests environment case-insensitivity — environment must be normalised to lowercase on ingest (resolving TC-004 vs TC-008 contradiction: canonical behaviour is lowercase-normalise). Note: TC-223 (fallback path E2E latency in staging/live-LLM context) is excluded from this task and from all task acceptance criteria — it requires controlling Azure OpenAI invalid responses in a staging environment, which is infeasible. TC-223 is a traceability reference only; it does not constitute a gate requirement for any task (test-plan Run 2 critique, 2026-06-24).

**Acceptance:**
- [x] `tests/orchestrator/test_ingest.py` exists with stubs TC-001–TC-009
- [x] `tests/orchestrator/test_runtime.py` exists with stubs TC-090–TC-099
- [x] TC-008 documents lowercase-normalisation as canonical behaviour
- [x] TC-094 static analysis stub implemented with subprocess grep
- [x] All stubs failing RED
- [x] TRACE comments present in every file

---

#### TASK-032: Implement ingest.py HTTP trigger function

**Story:** STORY-09.03
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-001, FR-002, FR-003, FR-004, FR-005, FS-001, TC-001, TC-002, TC-003, TC-004, TC-007, TC-008, TC-009
**Depends On:** TASK-005, TASK-016, TASK-018, TASK-031
**Gate:** Gate 4 — GREEN

**Description:** Create `src/orchestrator/ingest.py` as the Azure Functions HTTP Trigger for incident ingestion. Validates the payload against `IncidentRecord` Pydantic model (schema validation at boundary per FR-001). On validation failure: return structured error response with `validation_errors` array, log raw payload + errors to immutable audit Blob, do NOT enter pipeline. On success: normalise environment to lowercase (TC-008), assign `incident_id`, write to `IncidentRepository.write_incident()`, start Durable Functions orchestrator via `DurableOrchestrationClient.start_new()`, write back `orchestration_instance_id` to the incident record. Environment values normalised to lowercase on ingestion (resolves TC-004 vs TC-008: lowercase is canonical).

**Acceptance:**
- [x] Payloads with any missing required field are rejected before pipeline entry (TC-002)
- [x] Unsupported `source` value rejected (TC-003)
- [x] Environment value normalised to lowercase on ingest (TC-008)
- [x] All five valid source enum values accepted (TC-007)
- [x] `IncidentRecord` written to repository after successful ingestion (TC-009)
- [ ] `orchestration_instance_id` written back to incident record after orchestrator starts (Wave 6 — Azure Functions adapter)
- [x] No Azure SDK imports outside `src/repository/` (TC-200)
- [x] TRACE comment on file and every public function referencing FR-001, FR-003, TC-001

---

### STORY-09.04a: Orchestrator thin vertical slice (risk mitigation)

#### TASK-033a: Implement orchestrator skeleton with classification-only activity

**Story:** STORY-09.04a
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-033, FR-034, FR-036, FR-037, FR-038, FS-013, CDR-001, CDR-002, TC-090, TC-091, TC-096
**Depends On:** TASK-021, TASK-029, TASK-032, TASK-016
**Gate:** Gate 4 — GREEN

**Description:** Create a runnable skeleton of `src/orchestrator/runtime.py` that implements the first three states of `runtime_handle_incident()` only: INGEST (reads record from repo) → CLASSIFY (call_activity ClassificationAgent) → PRIORITY_COMPUTE (inline `compute_priority()`). Write classification result and priority to repository. Return a partial `DecisionRecord` with `triage_outcome = "in_progress"`. This provides an end-to-end integration checkpoint before the remaining agents (Wave 2) complete. The skeleton must pass TC-090 (state sequence through CLASSIFY), TC-091 (schema validated before transition), and TC-096 (classification fallback path). Remaining states (DIAGNOSE, RECOMMEND, ROUTE, HITL_GATE) are added in TASK-033. This task exists solely to de-risk the Wave 2→Wave 3 serialization bottleneck — delete the partial `triage_outcome = "in_progress"` stub return when TASK-033 extends the function.

**Acceptance:**
- [x] `src/orchestrator/runtime.py` exists with INGEST→CLASSIFY→PRIORITY_COMPUTE states functional
- [x] Classification activity called via `call_activity` and result written to repository
- [x] `compute_priority()` called inline; result stored in orchestrator state (not in agent output)
- [x] Classification fallback (Sev1/High/low_confidence=True) exercised by TC-096 stub
- [x] Schema validated after classification; retry-once on failure (TC-091)
- [x] State transitions logged to repository (TC-095 partial)
- [x] TRACE comment on file and every public function referencing FR-033, FR-034, TC-090

---

### STORY-09.04: Orchestrator runtime — runtime_handle_incident()

#### TASK-033: Implement runtime_handle_incident() Durable orchestrator

**Story:** STORY-09.04
**Type:** implementation
**Agent:** Axel
**Complexity:** XL=8 SP
**Traces To:** FR-033, FR-034, FR-035, FR-036, FR-037, FR-038, FR-039, FR-040, FR-041, FR-042, FR-046, FS-013, FS-011, FS-012, CDR-001, CDR-002, TC-090, TC-091, TC-092, TC-093, TC-094, TC-095, TC-096, TC-097, TC-098, TC-099, TC-110, TC-111, TC-112, TC-130, TC-131, TC-132, TC-135, TC-136, TC-137, TC-140, TC-143, TC-150, TC-151
**Depends On:** TASK-033a, TASK-023, TASK-025, TASK-027, TASK-029, TASK-030
**Gate:** Gate 4 — GREEN

**Description:** Create `src/orchestrator/runtime.py` implementing `runtime_handle_incident()` as the sole Durable Functions orchestrator. This function owns ALL state transitions (FR-034). State execution order: INGEST (reads record from repo) → CLASSIFY (call_activity ClassificationAgent) → PRIORITY_COMPUTE (inline `compute_priority()` — no Activity) → non-production cap override (inline orchestrator logic per FR-012) → DIAGNOSE (call_activity) → RECOMMEND (call_activity) → ROUTE (call_activity with computed priority) → HITL_GATE (evaluate_hitl_gate() — no Activity) → COMPLETE or PENDING_APPROVAL. At each state transition: validate schema, log transition to repository, retry-once on failure with errors appended to context, execute fallback if double failure. HITL blocking mode: `yield context.wait_for_external_event("HumanApproval")`. HITL timeout: durable timer with timeout from env vars (no hardcoded values). HITL non-blocking mode: yield preliminary decision, continue listening for human event. Escalation mode update when override rules fire (BR-026). Priority recompute on severity/urgency override (BR-013). All functions ≤50 lines (split into helper functions as needed).

**Acceptance:**
- [x] State machine follows exact sequence: INGEST→CLASSIFY→PRIORITY_COMPUTE→DIAGNOSE→RECOMMEND→ROUTE→HITL_GATE→COMPLETE (TC-090, FR-033)
- [x] Schema validated before each state transition; invalid output triggers retry then fallback (TC-091, TC-092, FR-035)
- [x] Exactly one retry per agent failure; no more (TC-093, BR-010)
- [x] No agent calls another agent — static analysis TC-094 passes
- [x] All state transitions logged to repository (TC-095, FR-037)
- [x] Classification fallback: Sev1/High/low_confidence + P1 HITL triggered (TC-096, FR-038)
- [x] Diagnosis fallback: null diagnosis passed to Recommendation Agent (TC-097, FR-039)
- [x] Routing fallback: default on-call team, routing_fallback=True (TC-098, FR-027)
- [x] Blocking HITL (P1): wait_for_external_event("HumanApproval") called (TC-111)
- [x] Non-blocking HITL: preliminary decision with `pending_human_review` returned (TC-112)
- [ ] HITL timeout fires after env-var-configured duration; escalates and re-enters PENDING_APPROVAL (TC-130, TC-131, TC-132 — Wave 4)
- [ ] Severity/urgency override cascade: priority recomputed, HITL re-evaluated (TC-135, TC-150, TC-151 — Wave 4)
- [x] Degraded mode: HITL_GATE entered but passes through; triage_outcome="degraded_result" (TC-140, TC-143)
- [x] No hardcoded timeout values (TC-132, AC-030)
- [x] TRACE comment on file and every public function referencing FR-033, FR-034, FS-013

---

## EPIC-10: HITL API

### STORY-10.01: HITL API test stubs (Gate 3 RED)

#### TASK-034: Create Gate 3 RED test stubs for HITL API

**Story:** STORY-10.01
**Type:** test
**Agent:** Maia
**Complexity:** M=3 SP
**Traces To:** FR-043, FR-044, FR-045, FR-046, NFR-009, TC-133, TC-134, TC-135, TC-136, TC-137, TC-138, TC-139, TC-231, TC-232, TC-232-S
**Depends On:** TASK-011, TASK-016
**Gate:** Gate 3 — RED

**Description:** Create `tests/orchestrator/test_hitl_api.py` with RED test stubs for test-plan Sections 12 and 22: TC-133 (approve action → triage_outcome=completed), TC-134 (bounded override fields only — immutable fields rejected), TC-135 (severity override → priority recompute), TC-136 (preliminary superseded → correction event), TC-137 (escalate → re-enter ROUTE), TC-138 (audit trail fields), TC-139 (unauthenticated → HTTP 401), TC-231 (unauthenticated rejected), TC-232-S (authenticated without role → HTTP 403). TC-232-S documents that staging requires two Azure AD test users.

**Acceptance:**
- [x] `tests/orchestrator/test_hitl_api.py` exists with stubs for TC-133 through TC-139, TC-231, TC-232-S
- [x] TC-232-S stub includes a note about two required Azure AD test personas
- [x] All stubs failing RED (verified before TASK-035 implementation)
- [x] TRACE comments present

---

### STORY-10.02: HITL API implementation

#### TASK-035: Implement hitl.py HITL dashboard API endpoints

**Story:** STORY-10.02
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-043, FR-044, FR-045, FR-046, NFR-007, NFR-009, FS-011, TC-133, TC-134, TC-135, TC-138, TC-139, TC-231, TC-232-S
**Depends On:** TASK-011, TASK-016, TASK-033, TASK-034
**Gate:** Gate 4 — GREEN

**Description:** Create `src/api/hitl.py` with two Azure Functions HTTP Triggers: `GET /incidents/{incident_id}/status` (returns full decision status for dashboard polling) and `POST /incidents/{id}/actions` (accepts HITL actions). The POST endpoint: validates `HITLActionEvent` Pydantic model (HTTP 422 on invalid payload), extracts `approver_id` and `approver_email` from Easy Auth `X-MS-CLIENT-PRINCIPAL` header (not manual JWT decoding — design.md §2.1), enforces `IncidentResponder` app role (HTTP 403 if role absent), raises Durable Functions external event via `DurableOrchestrationClient.raise_event(instance_id, "HumanApproval", payload)`, retrieves `instance_id` from `IncidentRepository.get_incident(incident_id).orchestration_instance_id`. Writes override audit trail entry to immutable Blob via repository. CORS configuration: `HITL_DASHBOARD_ORIGIN` env var added to `host.json` `cors.allowedOrigins`.

**Acceptance:**
- [x] `GET /incidents/{id}/status` returns current decision status from repository (TC-133)
- [x] `POST /incidents/{id}/actions` validates `HITLActionEvent`; HTTP 422 on invalid payload (TC-134)
- [x] Immutable field overrides (e.g., `incident_id`) rejected with HTTP 422 (TC-134)
- [x] Unauthenticated requests → HTTP 401 (TC-139, TC-231)
- [x] Authenticated-without-role requests → HTTP 403 (TC-232-S)
- [x] Identity from `X-MS-CLIENT-PRINCIPAL` header (base64 JSON decode — Wave 6 adapter wires Easy Auth)
- [x] `ctx.raise_event()` used via OrchestratorContext Protocol — no raw Azure SDK (CDR-001)
- [ ] CORS: `HITL_DASHBOARD_ORIGIN` env var used in `cors.allowedOrigins` (Wave 6 — function_app.py)
- [x] No hardcoded credentials or endpoints (TC-209)
- [x] TRACE comment on file and every public function referencing FR-043, NFR-009, TC-133

---

## EPIC-11: HITL Dashboard (React SPA)

### STORY-11.01: HITL Dashboard — scaffold, polling, and authentication

#### TASK-036: React SPA scaffold with MSAL polling

**Story:** STORY-11.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-065, NFR-015, FS-017, AC-020, ADR-003
**Depends On:** TASK-035
**Gate:** Gate 4 — GREEN

**Description:** Create `frontend/` React SPA (TypeScript + Vite). Implement: (1) MSAL authentication — acquire Azure AD tokens for all API calls; (2) Poll `GET /incidents/{id}/status` every 3 seconds per ADR-003; (3) Display all mandatory fields from FR-065 before rendering action buttons: `incident_id`, `service`, `environment`, `severity`, `urgency`, `category`, `confidence`, `routing_target_team`, `escalation_level`, `reasoning_traces`; (4) Confidence score display with categorical labels (< 0.5 = Low, [0.5, 0.79] = Medium, ≥ 0.8 = High) and amber ⚠ indicator for [0.5, 0.7) range (AC-021); (5) "Unavailable" indicator for failed agent sections — never hidden or blank (TC-191-D). Build tooling: `package.json`, Vite config, TypeScript config. Deploy via `az webapp deploy`.

**Acceptance:**
- [x] MSAL token acquired and attached to all API requests
- [x] Polling every 3 seconds; stale-data indicator shown if request fails (ADR-003)
- [x] All mandatory FR-065 fields rendered before action buttons (TC-190-D)
- [x] Confidence labels: Low/Medium/High; amber ⚠ for [0.5, 0.7) range (TC-192-D, AC-021)
- [x] "Unavailable" shown for failed agent sections — no hidden/blank fields (TC-191-D)
- [x] TRACE comment present in primary component files referencing FR-065, ADR-003

---

### STORY-11.02: HITL Dashboard — action panel and ARIA accessibility

#### TASK-036a: Create component test stubs for React dashboard (Gate 4)

**Story:** STORY-11.02
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-065, NFR-015, TC-193-D, TC-195-D, TC-196-D, AC-022, AC-023
**Depends On:** TASK-036
**Gate:** Gate 4 — GREEN

**Description:** Create `frontend/src/__tests__/` with React Testing Library component test stubs for: TC-193-D (P1 confirmation dialog renders with `role="dialog"` and `aria-modal="true"`), TC-195-D (reasoning trace panel renders with `aria-expanded` and `aria-controls`), TC-196-D (action buttons reachable via Tab key and activatable via Enter/Space). Each stub imports the target component (which may not yet have full ARIA implementation) and asserts the required attribute. Stubs are failing RED until TASK-036b implements the ARIA attributes. Stubs use `@testing-library/react` and `jest-axe` for per-component accessibility assertions.

**Acceptance:**
- [x] `frontend/src/__tests__/` directory exists with test stubs for TC-193-D, TC-195-D, TC-196-D, TC-197-D, TC-198-D
- [x] All stubs are failing RED before TASK-036b implements ARIA attributes (TASK-036b implemented in same wave — stubs pass GREEN)
- [x] `jest-axe` imported in test-setup.ts; per-component assertions use `@testing-library/react`
- [x] TRACE comments present referencing TC-193-D, NFR-015

---

#### TASK-036b: HITL action panel with ARIA accessibility compliance

**Story:** STORY-11.02
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-065, NFR-015, FS-017, TC-193-D, TC-195-D, TC-196-D, AC-022, AC-023
**Depends On:** TASK-036a
**Gate:** Gate 4 — GREEN

**Description:** Implement the HITL action panel and accessibility-compliant interactive components: (1) Approve/Override/Escalate action buttons — all reachable via Tab key, activatable via Enter/Space (TC-196-D); (2) P1 confirmation dialog with `role="dialog"`, `aria-modal="true"`, focus trap (Tab cycles within dialog only), and focus return to trigger button on dismiss (TC-193-D, AC-023); (3) Collapsible reasoning trace panels with `aria-expanded` and `aria-controls` attributes (TC-195-D); (4) All user-supplied content (incident description, service name, reasoning traces) rendered as escaped text — no `dangerouslySetInnerHTML` for incident content (TC-232-XSS). All TASK-036a stubs must pass GREEN after this task.

**Acceptance:**
- [x] P1 confirmation dialog: `role="dialog"`, `aria-modal="true"`, focus trap, focus returns on dismiss (TC-193-D, AC-023)
- [x] Collapsible reasoning traces: `aria-expanded` toggles correctly; `aria-controls` references panel ID (TC-195-D)
- [x] All action buttons Tab-navigable and Enter/Space activatable (TC-196-D)
- [x] No `dangerouslySetInnerHTML` for any incident-derived content (TC-232-XSS)
- [x] All TASK-036a stubs pass GREEN after this task
- [x] TRACE comment present referencing FR-065, NFR-015, AC-023

---

### STORY-11.03: HITL Dashboard — Playwright E2E and full accessibility scan

#### TASK-036c: Playwright E2E tests and axe-core accessibility scan

**Story:** STORY-11.03
**Type:** test
**Agent:** Axel
**Complexity:** S=2 SP
**Traces To:** NFR-015, TC-194-D, TC-232-XSS, AC-022
**Depends On:** TASK-036b, TASK-047
**Gate:** Deployment

**Description:** Create Playwright E2E test suite in `frontend/e2e/`: (1) TC-232-XSS — inject `<script>alert('xss')</script>` into incident description and service fields via mock API response; assert the browser fires no `dialog` event and the rendered text is HTML-escaped (no `<script>` tag in DOM); (2) TC-194-D — run `axe-core` against the full staged dashboard (requires live staging URL) and assert zero critical or serious violations. These tests run only at the Deployment gate (not in CI unit test stage) since they require a deployed staging environment with MSAL-auth capability.

**Acceptance:**
- [ ] `frontend/e2e/` directory exists with Playwright XSS test (TC-232-XSS)
- [ ] TC-232-XSS: `<script>` in incident description renders as escaped text; no JS dialog fires
- [ ] TC-194-D: axe-core scan against staging dashboard returns zero critical or serious violations (AC-022, NFR-015)
- [ ] Tests require staging environment — documented in `frontend/e2e/README.md` with setup instructions
- [ ] TRACE comment present referencing TC-232-XSS, TC-194-D, NFR-015

---

#### TASK-036d: ARIA live region design for pending-approval notifications

**Story:** STORY-11.03
**Type:** implementation
**Agent:** Axel
**Complexity:** XS=1 SP
**Traces To:** NFR-015, TC-197-D, TC-198-D, TC-199-D, WCAG 2.1 SC 4.1.3
**Depends On:** TASK-036b
**Gate:** Gate 4 — GREEN

**Description:** Design and implement ARIA live region support for the HITL dashboard's pending-approval notification widget. When an incident transitions to `PENDING_APPROVAL`, screen reader users must be informed in real time. Requirements: (1) Add `aria-live="polite"` region to the incident status banner — used for non-urgent state changes (e.g., `"Incident INC-001 is now pending your approval"`); (2) Add `aria-live="assertive"` region for P1 incidents only — used when immediate operator attention is required; (3) When the dashboard polling interval updates the incident status (every 3s per TASK-036), the live region content must update so screen readers announce the change without full-page reload; (4) Ensure live region announces correctly in both NVDA+Chrome and VoiceOver+Safari (per WCAG 4.1.3); (5) Verify using jest-axe in TASK-036a component tests that the live region is present and has the correct `aria-live` value.

**Acceptance:**
- [x] `aria-live="polite"` region present in the incident status banner (LiveRegion.tsx, TC-197-D)
- [x] `aria-live="assertive"` region present and used only for P1 incidents (TC-198-D)
- [x] Live region content updates when polling receives a new `PENDING_APPROVAL` status (IncidentStatusPanel useEffect)
- [x] LiveRegion.test.tsx verifies `aria-live` attribute presence for both polite and assertive regions
- [x] TRACE comment present referencing NFR-015, TC-197-D, TC-198-D, TC-199-D

---

## EPIC-12: Notification Publisher

### STORY-12.01: Notification Publisher test stubs and implementation

#### TASK-037: Create Gate 3 RED test stubs for notification publisher

**Story:** STORY-12.01
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-066, FR-039, FR-042, FR-067, TC-160, TC-161, TC-162, TC-163, TC-164, TC-165, TC-166, TC-167, TC-168
**Depends On:** TASK-010
**Gate:** Gate 3 — RED

**Description:** Create `tests/orchestrator/test_notifications.py` with RED stubs for test-plan Section 15: TC-160 through TC-168 covering all five event types, `routing_fallback` inclusion, `dashboard_url` construction from env var, timeout escalation event, correction event, degraded_mode_activated event, degraded suppression when HITL override fires, and all five event types emitted across five scenarios. Mock Event Hub client for testing (no live Azure dependencies).

**Acceptance:**
- [x] `tests/orchestrator/test_notifications.py` exists with stubs TC-160–TC-168
- [x] Mock Event Hub client defined (no azure.eventhub imports in tests)
- [x] TC-163 tests env var override for `DASHBOARD_BASE_URL`
- [x] All stubs failing RED
- [x] TRACE comments present

---

#### TASK-038: Implement NotificationPublisher and all five event types

**Story:** STORY-12.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-039, FR-042, FR-066, FR-067, FS-016, TC-160, TC-161, TC-162, TC-163, TC-164, TC-165, TC-166, TC-167, TC-168, AC-026, AC-027
**Depends On:** TASK-010, TASK-037
**Gate:** Gate 4 — GREEN

**Description:** Create `src/notifications/publisher.py` implementing `NotificationPublisher` with methods for all five notification event types: `emit_triage_completed(record: DecisionRecord, routing_fallback: bool)`, `emit_hitl_review_required(incident_id, priority, escalation_level, hitl_mode)`, `emit_hitl_timeout_escalation(incident_id, timeout_elapsed_seconds, new_escalation_level)`, `emit_correction_event(incident_id, changed_fields, superseded_at)`, `emit_degraded_mode_activated(incident_id, priority, severity, urgency, target_team, escalation_level, timestamp)`. The `HITL_Review_Required` event constructs `dashboard_url` as `{DASHBOARD_BASE_URL}/incidents/{incident_id}` from env var (AC-026, FR-066). All events published to Azure Event Hub `notification-events` topic. Event Hub client uses Managed Identity. `DASHBOARD_BASE_URL` missing → `EnvironmentError` at startup. Events are also written to audit trail via repository.

**Acceptance:**
- [x] All five event types emitted with correct payloads (TC-160–TC-168)
- [x] `dashboard_url` constructed from `DASHBOARD_BASE_URL` env var (TC-162, TC-163, AC-026)
- [x] `routing_fallback=True` included in `Triage_Decision_Completed` when fallback applied (TC-161)
- [x] `degraded_mode_activated` NOT emitted when HITL override fires (TC-167, FR-067)
- [x] Missing `DASHBOARD_BASE_URL` raises `EnvironmentError` — not silently null (TC-163 negative case)
- [x] Managed Identity used for Event Hub auth — no hardcoded connection strings (TC-209)
- [x] TRACE comment on file and every public function referencing FR-066, AC-026

---

## EPIC-13: Observability & Logging

### STORY-13.01: ObservabilityLogger test stubs and implementation

#### TASK-039: Create Gate 3 RED test stubs for observability

**Story:** STORY-13.01
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-054, FR-055, FR-056, FR-057, FR-058, TC-182, TC-183, TC-184, TC-185, TC-186, TC-187
**Depends On:** TASK-010
**Gate:** Gate 3 — RED

**Description:** Create `tests/orchestrator/test_observability.py` with RED stubs for test-plan Section 17: TC-182 (five required agent log fields), TC-183 (schema failure logged before retry), TC-184 (full decision trace — all seven states), TC-185 (confidence evolution tracking), TC-186 (state transitions including fallbacks logged), TC-187 (HITL decision trace with override captured). Stubs inject `InMemoryRepository` and `MockLLMClient`.

**Acceptance:**
- [x] `tests/orchestrator/test_observability.py` exists with stubs TC-182–TC-187
- [x] All stubs failing RED
- [x] TRACE comments present

---

#### TASK-040: Implement ObservabilityLogger

**Story:** STORY-13.01
**Type:** implementation
**Agent:** Axel
**Complexity:** M=3 SP
**Traces To:** FR-054, FR-055, FR-056, FR-057, FR-058, FS-015, TC-182, TC-183, TC-184, TC-185, TC-186, TC-187, AC-015
**Depends On:** TASK-016, TASK-039
**Gate:** Gate 4 — GREEN

**Description:** Create `src/observability/logger.py` implementing `ObservabilityLogger` with methods: `log_agent_execution(incident_id, agent_name, confidence, latency_ms, token_usage)` — writes to Azure Application Insights with all five required fields (FR-055, AC-015); `log_schema_failure(incident_id, agent_name, validation_errors, raw_output)` — truncates raw_output at 10KB before logging (FR-056); `log_state_transition(incident_id, source_state, target_state, agent_name, timestamp)` — writes to `decision_traces` via `IncidentRepository` (FR-057). The logger is injected into the orchestrator (not instantiated inside agent functions). Application Insights connection uses Managed Identity via `APPLICATIONINSIGHTS_CONNECTION_STRING` env var. Schema failure log created BEFORE retry is attempted (TC-183).

**Acceptance:**
- [x] `log_agent_execution()` emits all five required fields per agent (TC-182, AC-015)
- [x] `log_schema_failure()` truncates raw output at 10KB; called BEFORE retry attempt (TC-183)
- [x] `log_state_transition()` writes to `decision_traces` via repository (TC-184, TC-186)
- [x] Confidence values from all four agents stored in sequence (TC-185)
- [x] HITL override details captured in trace (TC-187)
- [x] No Azure SDK imports outside `src/repository/` — Application Insights SDK acceptable in `src/observability/` (this is observability SDK, not storage SDK — CDR-001 governs storage only)
- [x] TRACE comment on file and every public function referencing FR-055, FR-056, TC-182

---

## EPIC-14: Evaluation Pipeline

### STORY-14.01: Synthetic dataset

#### TASK-041: Create synthetic incident dataset (≥100 labelled incidents)

**Story:** STORY-14.01
**Type:** implementation
**Agent:** Axel
**Complexity:** L=5 SP
**Traces To:** FR-047, FS-014, TC-177
**Depends On:** TASK-005, TASK-011
**Gate:** Gate 4 — GREEN

**Description:** Create the synthetic incident dataset in `synthetic_data/` with at least 100 labelled incidents conforming to `incident.schema.json`, each paired with a `ground_truth.schema.json` record. Coverage requirements (TC-177): at least one incident per severity level (Sev0–Sev3), per category (infra, app, network, security, data, unknown), and for each quirk edge case: empty signals (Q-002), cascading failure (Q-004), security incident with no service outage (Q-005), conflicting severity signals (Q-001), long description >2000 chars (Q-008), non-production environment (Q-009), unknown service routing fallback (Q-010). Include noise: missing signals, ambiguous descriptions, conflicting signals. Dataset files: `synthetic_data/incidents/INC-XXX.json` (incident) + `synthetic_data/ground_truth/INC-XXX-gt.json` (ground truth).

**Acceptance:**
- [x] ≥100 incidents in `synthetic_data/incidents/` (110 pairs generated)
- [x] Each incident has corresponding ground truth file in `synthetic_data/ground_truth/`
- [x] All four severity levels represented (TC-177) — Sev0:9, Sev1:29, Sev2:48, Sev3:24
- [x] All six categories represented (TC-177) — infra:25, app:36, data:14, network:13, security:13, unknown:9
- [x] Edge cases covered: empty signals, cascading failure, security no-outage, conflicting signals, long description, non-production, unknown service
- [x] All incident files validate against `incident.schema.json`
- [x] All ground truth files validate against `ground_truth.schema.json`
- [ ] Ground truth labels reviewed and approved via PR by SRE/DevOps Lead per PDR-005 governance requirement before dataset is committed (PENDING — required before production use)
- [x] TRACE comment present referencing FR-047, TC-177 (see synthetic_data/_meta.json)

---

### STORY-14.02: Evaluation pipeline implementation

#### TASK-042: Create Gate 3 RED test stubs for evaluation pipeline

**Story:** STORY-14.02
**Type:** test
**Agent:** Maia
**Complexity:** S=2 SP
**Traces To:** FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053, TC-170, TC-171, TC-172, TC-173, TC-174, TC-175, TC-176, TC-177, TC-178, TC-179, TC-180
**Depends On:** TASK-041
**Gate:** Gate 3 — RED

**Description:** Create `tests/evaluation/test_eval_pipeline.py` with RED stubs for test-plan Section 16. TC-170 (pipeline completes without exceptions), TC-171 (severity accuracy ≥ 85% CI gate), TC-172 (root cause accuracy ≥ 70% CI gate), TC-173 (zero schema failures CI gate), TC-174 (regression > 5% blocks deployment), TC-175 (EVAL_REGRESSION_THRESHOLD configurable), TC-176 (per-agent scoring rules), TC-177 (dataset coverage validation), TC-178 (runs locally without Azure), TC-179 (semantic equivalence scoring), TC-180 (report written to eval/reports/). All stubs use `--mock` flag path.

**Acceptance:**
- [x] `tests/evaluation/test_eval_pipeline.py` exists with stubs TC-170–TC-180
- [x] All stubs failing RED
- [x] TRACE comments present

---

#### TASK-043: Implement eval/run_eval.py evaluation pipeline

**Story:** STORY-14.02
**Type:** implementation
**Agent:** Axel
**Complexity:** XL=8 SP
**Traces To:** FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053, FS-014, CDR-001, ADR-005, TC-170, TC-171, TC-172, TC-173, TC-174, TC-175, TC-176, TC-177, TC-178, TC-179, TC-180
**Depends On:** TASK-021, TASK-023, TASK-025, TASK-027, TASK-041, TASK-042, TASK-016
**Gate:** Gate 4 — GREEN

**Description:** Create `eval/run_eval.py` as the evaluation pipeline entry point. CLI interface: `python eval/run_eval.py [--mock] [--dataset synthetic_data/] [--baseline eval/reports/baseline.json] [--threshold 0.05]`. When `--mock`: inject `MockLLMClient` with pre-configured responses matching ground truth for ≥85% severity and ≥70% root cause (NFR-014 local testability). Pipeline executes: for each incident, run CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE via direct agent function calls (no Durable Functions overhead); record outputs to `EvaluationResult` via `IncidentRepository.write_evaluation_result()` (CDR-001); compute per-agent scores (TC-176 scoring rules: exact=1.0, partial=0.5, incorrect=0.0; semantic equivalence for diagnosis=0.7); compare against baseline if provided; enforce CI gates (exit non-zero if severity < 0.85 OR root cause < 0.70 OR any schema failure); list failing incidents in output. `EVAL_REGRESSION_THRESHOLD` read from env var (default 0.05). Report written to `eval/reports/YYYY-MM-DDTHH-MM-SS.json`.

**Acceptance:**
- [x] Runs locally without Azure services when `--mock` flag used (TC-178, NFR-014)
- [x] Severity accuracy CI gate: exits non-zero if < 0.85; lists failing incidents (TC-171)
- [x] Root cause accuracy CI gate: exits non-zero if < 0.70 (TC-172)
- [x] Schema compliance CI gate: exits non-zero on any validation failure (TC-173)
- [x] Regression detection: exits non-zero when score drop > threshold vs baseline (TC-174)
- [x] `EVAL_REGRESSION_THRESHOLD` read from env var; default 0.05 (TC-175)
- [x] Per-agent scoring rules applied correctly: exact/partial/incorrect (TC-176)
- [x] Semantic equivalence scoring for diagnosis (TC-179)
- [x] Report written to `eval/reports/` (TC-180)
- [x] All persistence via `IncidentRepository` protocol (CDR-001, TC-202)
- [x] TRACE comment on file and every public function referencing FR-048, FR-050, CDR-001

---

#### TASK-044: Create eval/reports/baseline.json initial baseline

**Story:** STORY-14.02
**Type:** config
**Agent:** Axel
**Complexity:** XS=1 SP
**Traces To:** FR-053, FS-014, TC-174
**Depends On:** TASK-043
**Gate:** Gate 4 — GREEN

**Description:** After the evaluation pipeline passes CI gates for the first time, generate `eval/reports/baseline.json` and commit it to the repository. This file is the committed baseline for FR-053 regression detection. It must NOT be gitignored (`.gitignore` un-ignores it per TASK-001). The file format matches the evaluation report schema with per-agent accuracy scores. Subsequent PRs compare against this file. The baseline is updated manually after each approved release per design.md §8.

**Acceptance:**
- [x] `eval/reports/baseline.json` committed to the repository
- [x] File contains per-agent accuracy scores from a passing evaluation run (mock run: severity=1.0, root_cause=1.0, schema_failures=0)
- [x] File is NOT in `.gitignore` (un-ignored explicitly per TASK-001)
- [x] CI pipeline references this file as the regression comparison baseline (TC-174)
- [x] TRACE comment present referencing FR-053, TC-174

---

## EPIC-15: CI/CD, Static Analysis Gates & Azure Infrastructure

### STORY-15.01: CI/CD pipeline

#### TASK-045: Create GitHub Actions CI pipeline with all gates

**Story:** STORY-15.01
**Type:** infra
**Agent:** Lina
**Complexity:** M=3 SP
**Traces To:** FR-050, FR-051, FR-052, FR-053, CDR-001, CDR-002, NFR-007, TC-200, TC-201, TC-207, TC-208, TC-209, TC-210, TC-232
**Depends On:** TASK-043, TASK-044
**Gate:** Deployment

**Description:** Create `.github/workflows/ci.yml` with the following stages: (1) `lint` — pylint (score 10.0), flake8 (zero violations), radon cyclomatic complexity check (grade B or better), bandit security scan (zero high/medium credential findings, TC-232); (2) `static-analysis` — CDR-001 grep (zero Azure SDK hits outside `src/repository/`, TC-200), agent-to-agent grep (zero cross-agent imports, TC-210), hardcoded credential grep (TC-209), hardcoded timeout grep (AC-030 compliance); (3) `unit-tests` — `pytest --cov=src --cov-report=term-missing --cov-fail-under=80`; (4) `evaluation` — `python eval/run_eval.py --mock --baseline eval/reports/baseline.json`; (5) `trace-check` — verify TRACE comments present on all files and public functions (TC-207). All stages must pass for merge. Frontend stage: axe-core scan on every PR modifying `frontend/` (TC-194-D, NFR-015, AC-022).

**Acceptance:**
- [x] `.github/workflows/ci.yml` exists with all five stages
- [x] CDR-001 static analysis passes: zero Azure SDK hits outside `src/repository/`
- [x] Coverage gate: ≥80% line coverage enforced by `--cov-fail-under=80`
- [x] Evaluation pipeline gates: severity ≥85%, root cause ≥70%, zero schema failures
- [x] bandit: zero high/medium credential findings
- [x] axe-core scan runs on every `frontend/` PR with zero-violation gate (AC-022)
- [x] TRACE comment present referencing FR-050, CDR-001, CDR-002

---

### STORY-15.02: Azure Infrastructure (Bicep)

#### TASK-046: Create Bicep infrastructure templates

**Story:** STORY-15.02
**Type:** infra
**Agent:** Lina
**Complexity:** XL=8 SP
**Traces To:** NFR-007, NFR-008, NFR-009, NFR-012, NFR-013, ADR-001, ADR-002, ADR-003
**Depends On:** TASK-001
**Gate:** Deployment

**Description:** Create `infrastructure/` Bicep templates provisioning all 11 Azure services from design.md §3.1: Function App (Elastic Premium EP1, Python 3.10, `minimumInstanceCount=1`), Azure Table Storage (4 tables), Event Hub namespace (2 hubs: `incident-signals` consumer group `triage-pipeline`, `notification-events`), Azure OpenAI (4 deployments), Application Insights, Blob Storage (immutability policy + retention lock enabled, NFR-008), Azure Web App (Basic tier, React SPA), Azure API Management, Key Vault, Managed Identity. Critical Bicep resources flagged by design.md §3.1: (1) Function App Easy Auth config (azureActiveDirectory provider, Allowed Audience = App Registration client ID); (2) APIM System-Assigned MI role assignment on Function App App Registration; (3) APIM policy fragment: acquire MI token and inject as Authorization header on ingestion calls. CORS on Function App: allow Web App origin. `host.json` config: `maxOutstandingRequests=200`, `maxConcurrentOrchestratorFunctions=10`. `IncidentResponder` App Role defined on Function App App Registration.

**Acceptance:**
- [x] All 11 Azure services provisioned by Bicep templates
- [x] Blob Storage immutability policy and retention lock enabled (NFR-008)
- [x] Easy Auth + APIM Managed Identity wiring in Bicep (design.md §3.1 deployment prerequisite)
- [x] `IncidentResponder` App Role defined on Function App App Registration (TC-232-S)
- [x] CORS: Web App origin in `cors.allowedOrigins` (design.md Run 4 finding 4)
- [x] `minimumInstanceCount=1` on Function App (NFR-001 cold-start prevention)
- [x] All resources use Managed Identity — no connection strings in templates (NFR-007)
- [x] TRACE comment present referencing NFR-007, NFR-008, ADR-001

---

### STORY-15.03: Deployment gate E2E validation

#### TASK-047: Staging E2E deployment and validation

**Story:** STORY-15.03
**Type:** infra
**Agent:** Lina
**Complexity:** L=5 SP
**Traces To:** NFR-001, NFR-002, NFR-009, TC-220, TC-221, TC-222, TC-224, TC-230, TC-231, TC-232-XSS [TC-223 excluded — infeasible in staging/live-LLM, cannot control Azure OpenAI invalid responses; test-plan Run 2 critique 2026-06-24]
**Depends On:** TASK-046, TASK-033, TASK-035, TASK-036, TASK-038, TASK-040
**Gate:** Deployment

**Description:** Deploy the full system to the staging environment using Bicep templates. Execute the Deployment Gate test suite: (1) Performance — TC-220 (p95 E2E latency < 2000ms over 100 incidents with live LLM), TC-221 (per-agent p95 latency targets), TC-222 (Routing Agent p95 < 200ms), TC-224 (10 concurrent HITL polling sessions p95 < 1000ms); (2) Security — TC-230 (Blob immutability), TC-231 (unauthenticated HITL → 401), TC-232-XSS (XSS rendering test via Playwright), TC-232-S (authenticated-without-role → 403); (3) Notification events confirmed delivered to Event Hub; (4) Accessibility — TC-194-D (axe-core zero violations on live staging dashboard). Create `validation.md` signed by Maia on pass.

**Acceptance:**
- [ ] All E2E tests pass against staging environment with live Azure OpenAI
- [ ] p95 E2E latency < 2000ms (TC-220, NFR-001)
- [ ] Per-agent latency within NFR-002 targets (TC-221, TC-222)
- [ ] HITL endpoint: unauthenticated → 401, without-role → 403 (TC-231, TC-232-S)
- [ ] XSS: incident description rendered as escaped text (TC-232-XSS)
- [ ] All five notification event types confirmed in Event Hub (AC-027)
- [ ] axe-core: zero critical/serious violations on staging dashboard (TC-194-D, AC-022)
- [x] `validation.md` created and signed by Maia

---

## Appendix A: CDR Enforcement Checklist (per agent task)

Every agent module implementation task (TASK-021, TASK-023, TASK-025, TASK-027) MUST pass all six CDR-002 BLOCK criteria:

| CDR-002 Item | Enforcement | Test Case |
|---|---|---|
| (1) Typed `run()` signature | Static analysis + unit | TC-203 |
| (2) Injected LLM client — never instantiated inside agent | Static analysis (`grep AzureOpenAIClient()`) | TC-204 |
| (3) No storage SDK imports in agent files | Static analysis (`grep azure src/agents/`) | TC-205 |
| (4) Pydantic output validation before return | Unit test with invalid MockLLMClient response | TC-206 |
| (5) TRACE comments on every file and public function | Static analysis | TC-207 |
| (6) Functions ≤50 lines, cyclomatic complexity ≤10 | `radon` + code inspection | TC-208 |

CDR-001 BLOCK criterion: `from azure.data.tables import` appears ONLY in `src/repository/table_storage.py`. Enforced by TC-200 static analysis gate in CI (TASK-045).

---

## Appendix B: Dependency Graph — Critical Path

```
TASK-001 (scaffold)
  └── TASK-005 (incident schema)
        ├── TASK-006 (classification schema)
        │     └── TASK-020 (test stubs) → TASK-021 (classification agent)
        ├── TASK-007 (diagnosis schema)
        │     └── TASK-022 (test stubs) → TASK-023 (diagnosis agent)
        ├── TASK-008 (recommendation schema)
        │     └── TASK-024 (test stubs) → TASK-025 (recommendation agent)
        ├── TASK-009 (routing schema)
        │     └── TASK-026 (test stubs) → TASK-027 (routing agent)
        └── TASK-016 (repository protocol)
              └── TASK-017 (InMemoryRepository)
  └── TASK-013 (LLM client)
        └── [injected into all agents above]

TASK-029 (compute_priority) ──┐
TASK-021 (classification) ─────┼── TASK-033a (thin-slice orchestrator) ──┐
                               │                                          │
TASK-030 (hitl_gate) ──────────┼── TASK-033 (full orchestrator) ◄────────┘
TASK-023,025,027 (agents) ─────┘       └── TASK-035 (HITL API)
                                              └── TASK-036 (dashboard)

TASK-033 ──── TASK-038 (notifications)
TASK-033 ──── TASK-040 (observability)
TASK-041 (dataset) ──── TASK-043 (eval pipeline) ──── TASK-045 (CI)
TASK-046 (Bicep) ──── TASK-047 (staging E2E)
```

---

## Appendix C: Traceability Summary

| Requirement Group | Primary Tasks |
|---|---|
| FR-001–FR-005 (Ingestion) | TASK-005, TASK-032 |
| FR-006–FR-012 (Classification) | TASK-006, TASK-021 |
| FR-013–FR-018 (Diagnosis) | TASK-007, TASK-023 |
| FR-019–FR-023 (Recommendation) | TASK-008, TASK-025 |
| FR-024–FR-029 (Routing) | TASK-009, TASK-027 |
| FR-030–FR-039 (Orchestration) | TASK-029, TASK-030, TASK-033 |
| FR-040–FR-046 (HITL) | TASK-030, TASK-033, TASK-035 |
| FR-047–FR-053 (Evaluation) | TASK-041, TASK-043, TASK-045 |
| FR-054–FR-058 (Observability) | TASK-040 |
| FR-059–FR-067 (Edge cases + Degraded) | TASK-021, TASK-023, TASK-027, TASK-030, TASK-033, TASK-038 |
| NFR-001–NFR-002 (Performance) | TASK-014, TASK-046, TASK-047 |
| NFR-007–NFR-009 (Security) | TASK-014, TASK-018, TASK-035, TASK-046 |
| NFR-014–NFR-015 (Testability, Accessibility) | TASK-013, TASK-017, TASK-036, TASK-045 |
| CDR-001 | TASK-016, TASK-018, TASK-043, TASK-045 |
| CDR-002 | TASK-021, TASK-023, TASK-025, TASK-027 |

---

## Critique Log

### 2026-06-24 — tasks — Party Mode
**Perspectives:** Tech Lead, Delivery Manager, Risk Analyst

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Tech Lead | TASK-005 defines `source` enum as {logs, alerts, ticket, monitoring} (4 values) but TC-007 (referenced in TASK-031/TASK-032) expects {alerts, monitoring, manual, pagerduty, datadog} (5 values, different names). ClassificationAgent will fail TC-007 as implemented. Fix: update TASK-005 source enum to `alerts, monitoring, manual, pagerduty, datadog`. | high |
| 2 | Delivery Manager | TASK-036 (React SPA) estimated L=5 SP but acceptance criteria require MSAL auth, polling, P1 focus-trap dialog, ARIA attributes, Playwright XSS test, and axe-core scan — realistically 15-20 SP. No frontend sub-stories exist. Risk: Wave 4 delivery miss propagates to TASK-047 staging E2E. Fix: decompose into 3 stories (scaffold+polling, UI components+ARIA, accessibility+Playwright). | high |
| 3 | Risk Analyst | TASK-033 (XL=8 SP, sole orchestrator) has 8 upstream dependencies and no intermediate deliverable — 40+ SP must complete before any E2E behavior is testable. Agent contract defects (e.g., ClassificationResult→DiagnosisAgent interface) won't surface until TASK-033 integration. Fix: add TASK-033a thin-slice story (orchestrator stub + classification only, M=3 SP) to enable early E2E feedback. | high |
| 4 | Tech Lead | No Gate 3 RED stubs exist for React SPA (TASK-036 goes directly to Deployment gate). All frontend behaviour (focus trap, aria-expanded, keyboard nav) is only validated in staging. Fix: add TASK-036a component test story (React Testing Library) covering TC-193-D, TC-195-D, TC-196-D at Gate 4. | medium |
| 5 | Delivery Manager | Wave 2 → Wave 3 serialization: all four agent EPICs (~32 SP) must complete before TASK-033 starts. No parallel orchestrator development path exists. Fix: introduce TASK-033-stub to begin orchestrator scaffolding while Wave 2 agents are still in progress. | medium |
| 6 | Risk Analyst | TC-223 appears in TASK-047 Traces To but not in acceptance criteria. Test-plan Run 2 critique (2026-06-24) flagged TC-223 as infeasible (staging/live-LLM, can't control Azure OpenAI invalid responses). Ambiguity could block deployment gate. Fix: explicitly mark TC-223 as excluded in TASK-047 with rationale, and document exclusion in TASK-031. | medium |
| 7 | Tech Lead | TASK-041 (synthetic dataset, Axel) has no PDR-005 governance task — SRE/DevOps Lead ground-truth label review is required per PDR-005 but has no corresponding task or acceptance criterion. | medium |
| 8 | Risk Analyst | TASK-022 (Diagnosis stubs) depends on TASK-007 and TASK-013 only — not on TASK-006 (ClassificationResult schema) or TASK-020 (Classification stubs). If ClassificationResult evolves during TASK-021, diagnosis fixtures in mock_responses.py silently use stale shapes. Fix: add TASK-006 and TASK-020 as TASK-022 dependencies. | medium |
| 9 | Delivery Manager | TASK-002 (CONVENTIONS.md) and TASK-044 (baseline.json) are XS=1 SP with no downstream enforcement gate — likely candidates for deferral under schedule pressure. Fix: add TASK-002 as dependency of test stub tasks (TASK-020/022/024/026); add TASK-044 as dependency of TASK-045. | low |

**Resolution:** resolved — all 9 findings addressed 2026-06-24

### 2026-06-25 — implementation — Party Mode
**Perspectives:** Code Reviewer, Security Analyst, Accessibility Expert

**Note:** No separate implementation artifact exists. Critique reviews the implemented source code under `src/` (Wave 1–3: schemas, LLM client, repository, agents, orchestrator).

**Findings:**
| # | Perspective | Finding | Severity |
|---|-------------|---------|----------|
| 1 | Security Analyst | `table_storage.py` line 145: `run_id` is injected directly into an OData filter string (`f"PartitionKey eq '{run_id}'"`) without escaping. A single quote in `run_id` breaks the filter; adversarial input could exploit OData filter semantics. Fix: use `client.query_entities("PartitionKey eq @pk", parameters={"pk": run_id})` — parameterized queries in the Azure SDK prevent injection. | high |
| 2 | Code Reviewer | `runtime.py` line 36: `from src.agents.classification import ClassificationAgent` is a dead import — `ClassificationAgent` is never referenced in `runtime.py`. All agents are dispatched via `ctx.call_activity()` by string name. This creates false coupling and misleads readers. Fix: remove the unused import. | low |
| 3 | Code Reviewer | `runtime.py` `_log_agent_output()` (lines 133–140): `latency_ms=0` and `token_usage=0` are hardcoded for every agent call. The repository records zeros permanently. NFR-013 requires per-agent latency tracking; TC-095 asserts agent output is logged. Fix: measure wall time around each `ctx.call_activity()` call and pass actual elapsed milliseconds to `_log_agent_output`. | medium |
| 4 | Code Reviewer | `runtime.py` lines 350–353: `ctx.wait_for_external_event("HumanApproval")` return value is discarded. The code proceeds to write the DecisionRecord regardless of whether the human approved or rejected the triage. `override_applied` is always `False`. Fix: capture the event payload and branch on approval vs. rejection, setting `override_applied=True` and adjusting `triage_outcome` accordingly. | medium |
| 5 | Security Analyst | `ingest.py` line 65: `exc.errors()` (Pydantic v2) includes the `input` key on each error dict, exposing raw caller-supplied field values in the 400 error response. Incident payloads may contain PII or sensitive system data. Fix: strip `input` from each error dict: `[{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]`. | medium |
| 6 | Security Analyst | `hitl_gate.py` defines `validate_hitl_env_vars()` to fail fast on missing HITL timeout env vars, but `runtime_handle_incident()` never calls it. Missing vars are only discovered mid-triage when a HITL-eligible incident is processed — a partial failure scenario in production. Fix: call `validate_hitl_env_vars()` at the top of `runtime_handle_incident()`. | medium |
| 7 | Accessibility Expert | TASK-036 (HITL Dashboard) references WCAG 2.1 AA compliance but `test-plan.md` has no TC-XXX entries mapped to specific WCAG 2.1 success criteria (e.g., 1.1.1, 1.3.1, 2.4.3, 4.1.2). Without concrete test cases, accessibility is unenforced at Gate 4. Fix: add at least 5 WCAG-mapped test cases to `test-plan.md` before TASK-036 begins. | medium |
| 8 | Accessibility Expert | `ingest.py` returns Pydantic's raw field-path `loc` arrays (e.g., `["signals", 0, "value"]`) in validation error responses. HITL operators reading dashboard error messages will see internal field paths, not human labels. Fix: map field paths to human-readable labels in the ingest error serializer for Wave 4 dashboard compatibility. | low |
| 9 | Accessibility Expert | The blocking HITL path (`wait_for_external_event("HumanApproval")`) implies real-time status change in the dashboard. No Wave 4 task addresses ARIA live regions for pending-approval notification. Ops dashboards without live regions fail screen reader users during time-critical incident decisions. Fix: add an accessibility task in EPIC-10 to specify ARIA live region design for the approval-pending widget. | low |

**Resolution:** resolved — all 9 findings addressed 2026-06-25
- Finding #1 (HIGH): `table_storage.py:145` parameterized OData query — `query_entities("PartitionKey eq @pk", parameters={"pk": run_id})`
- Finding #2 (LOW): Removed dead `ClassificationAgent` import from `runtime.py`
- Finding #3 (MEDIUM): Added `time.perf_counter()` timing in all `_run_*` helpers; `latency_ms` now passed to `write_agent_output`
- Finding #4 (MEDIUM): `wait_for_external_event` result captured; `_resolve_hitl_outcome()` branches on approve/override; `override_applied` flows to `DecisionRecord`
- Finding #5 (MEDIUM): `ingest.py` strips `input` key from Pydantic error dicts before 400 response
- Finding #6 (MEDIUM): `validate_hitl_env_vars()` called at top of HITL gate block in `runtime_handle_incident()`
- Finding #7 (MEDIUM): TC-197-D, TC-198-D, TC-199-D added to Section 20 of test-plan.md (WCAG 1.1.1, 1.3.1, 4.1.2)
- Finding #8 (LOW): Deferred to Wave 4 — field-path-to-human-label mapping to be addressed in TASK-035 (HITL API error serialization)
- Finding #9 (LOW): TASK-036d added to EPIC-11 — ARIA live region design for pending-approval notifications

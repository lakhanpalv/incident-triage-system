# TRACE: CDR-001, TC-240, TC-241, TASK-019
# RED test stubs for InMemoryRepository — Gate 3.
# Imports from tests.fixtures.in_memory_repository and src.repository.protocol.
# CDR-001 STRICT: No Azure SDK imports in this file.

import ast
from pathlib import Path


# TRACE: TC-240, CDR-001
def test_tc240_in_memory_repository_implements_all_protocol_methods():
    """TC-240: InMemoryRepository implements all required IncidentRepository methods.

    For each required method on IncidentRepository, asserts the method exists on
    InMemoryRepository and is callable.

    Required methods: write_incident, get_incident, write_agent_output, get_agent_output,
    write_decision_trace, write_evaluation_result, get_evaluation_results_by_run.

    TRACE: TC-240, CDR-001.
    """
    from tests.fixtures.in_memory_repository import InMemoryRepository

    required_methods = [
        "write_incident",
        "get_incident",
        "write_agent_output",
        "get_agent_output",
        "write_decision_trace",
        "write_evaluation_result",
        "get_evaluation_results_by_run",
    ]

    repo = InMemoryRepository()

    for method_name in required_methods:
        assert hasattr(repo, method_name), (
            f"InMemoryRepository is missing required method: {method_name}"
        )
        assert callable(getattr(repo, method_name)), (
            f"InMemoryRepository.{method_name} is not callable"
        )


# TRACE: TC-241, CDR-001
def test_tc241_idempotent_write_agent_output():
    """TC-241: Duplicate (incident_id, agent_name) writes overwrite cleanly.

    Calls write_agent_output() twice with the same (incident_id, agent_name).
    Asserts the second write succeeds without error (no KeyError, no duplicate).
    Asserts get_agent_output() returns the second write's data.

    TRACE: TC-241, CDR-001.
    """
    from tests.fixtures.in_memory_repository import InMemoryRepository

    repo = InMemoryRepository()
    incident_id = "INC-TC241"
    agent_name = "classification"

    # First write
    repo.write_agent_output(
        incident_id=incident_id,
        agent_name=agent_name,
        output_json='{"severity": "Sev2"}',
        confidence=0.80,
        latency_ms=120,
        schema_valid=True,
        token_usage=300,
        attempt_count=1,
    )

    # Second write — same key, different data; must overwrite without error
    repo.write_agent_output(
        incident_id=incident_id,
        agent_name=agent_name,
        output_json='{"severity": "Sev1"}',
        confidence=0.95,
        latency_ms=95,
        schema_valid=True,
        token_usage=280,
        attempt_count=1,
    )

    stored = repo.get_agent_output(incident_id=incident_id, agent_name=agent_name)

    assert stored["output_json"] == '{"severity": "Sev1"}', (
        "Second write must overwrite the first — idempotent write contract (TC-241)"
    )
    assert stored["confidence"] == 0.95, (
        "Stored confidence must reflect the second write (TC-241)"
    )
    assert stored["incident_id"] == incident_id
    assert stored["agent_name"] == agent_name


# TRACE: TC-200, CDR-001
def test_tc200_no_azure_sdk_in_test_files():
    """CDR-001 static analysis: zero Azure SDK imports in tests/repository/ files.

    Uses AST parsing to detect actual azure.data.tables import statements in every
    .py file under tests/repository/.  AST-based so the detector cannot accidentally
    flag its own source text.

    TRACE: TC-200, CDR-001.
    """
    tests_repository_dir = (Path(__file__).resolve().parent).resolve()

    violations: list[str] = []

    for py_file in tests_repository_dir.rglob("*.py"):
        resolved = py_file.resolve()
        try:
            source = resolved.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=str(resolved))
        except (SyntaxError, UnicodeDecodeError):
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if "azure.data.tables" in (node.module or ""):
                    violations.append(str(resolved))
                    break
            elif isinstance(node, ast.Import):
                if any("azure.data.tables" in (a.name or "") for a in node.names):
                    violations.append(str(resolved))
                    break

    assert violations == [], (
        f"CDR-001 violation — Azure SDK imports found in tests/repository/: {violations}"
    )

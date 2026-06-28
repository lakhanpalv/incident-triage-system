# TRACE: CDR-001, TC-200, TC-201, TC-202, TASK-019
# RED test stubs for IncidentRepository protocol — Gate 3.
# TC-201 and TC-202 import from src.repository.protocol and tests.fixtures.in_memory_repository.
# CDR-001 STRICT: No Azure SDK imports in this file.

import ast
from pathlib import Path


# TRACE: TC-200, CDR-001
def test_tc200_no_azure_sdk_outside_repository():
    """CDR-001 static analysis: zero Azure SDK imports outside src/repository/.

    Uses AST parsing to detect actual import statements (not string literals or comments)
    in all .py files across the project. Only src/repository/ is the permitted zone.
    Asserts zero azure.data.tables import statements outside that directory.

    TRACE: TC-200, CDR-001.
    """
    project_root = Path(__file__).resolve().parents[2]
    # The sole permitted location for azure.data.tables imports (CDR-001 STRICT).
    repository_dir = (project_root / "src" / "repository").resolve()

    violations: list[str] = []

    for py_file in project_root.rglob("*.py"):
        resolved = py_file.resolve()
        # Skip files that live inside src/repository/ — that zone is permitted.
        try:
            resolved.relative_to(repository_dir)
            continue
        except ValueError:
            pass  # outside permitted zone — must check

        try:
            source = resolved.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=str(resolved))
        except (SyntaxError, UnicodeDecodeError):
            continue  # skip unparseable / BOM-only __init__ files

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
        f"CDR-001 violation — Azure SDK imports found outside src/repository/: {violations}"
    )


# TRACE: TC-201, CDR-001
def test_tc201_incident_repository_protocol_importable():
    """TC-201: All persistence goes through IncidentRepository protocol.

    Imports IncidentRepository from src.repository.protocol and asserts it is a
    runtime-checkable Protocol (typing.Protocol decorated with @runtime_checkable).

    TRACE: TC-201, CDR-001.
    """
    from src.repository.protocol import IncidentRepository

    # A @runtime_checkable Protocol registers _is_protocol and supports isinstance()
    assert hasattr(IncidentRepository, "__protocol_attrs__") or hasattr(
        IncidentRepository, "_is_protocol"
    ), "IncidentRepository must be a typing.Protocol"

    # Verify runtime-checkable by attempting an isinstance() check — this raises
    # TypeError on non-runtime-checkable protocols, so if it succeeds the decorator is present.
    try:
        isinstance(object(), IncidentRepository)
    except TypeError as exc:
        raise AssertionError(
            f"IncidentRepository is not @runtime_checkable: {exc}"
        ) from exc


# TRACE: TC-202, CDR-001
def test_tc202_eval_pipeline_uses_repository_protocol():
    """TC-202: Eval pipeline uses protocol methods via InMemoryRepository.

    Imports InMemoryRepository from tests.fixtures.in_memory_repository and verifies
    it satisfies the IncidentRepository protocol via isinstance() check.

    TRACE: TC-202, CDR-001.
    """
    from src.repository.protocol import IncidentRepository
    from tests.fixtures.in_memory_repository import InMemoryRepository

    repo = InMemoryRepository()

    assert isinstance(repo, IncidentRepository), (
        "InMemoryRepository does not satisfy the IncidentRepository protocol. "
        "All required methods must be present with matching signatures."
    )

"""Rules for tests that ruff cannot express.

1. Every test has @allure.title, otherwise the report shows a raw function name.
2. Every test module sets an allure feature and a registered marker in pytestmark.
3. Tests do not use sleep or wait_for_timeout: waiting must be tied to a condition.
"""

import ast
import sys
from pathlib import Path

FORBIDDEN_WAITS = {"sleep", "wait_for_timeout"}


def dotted_name(node: ast.expr) -> str:
    """Name of a decorator or a call: @allure.title("...") -> "allure.title"."""
    if isinstance(node, ast.Call):
        return dotted_name(node.func)
    if isinstance(node, ast.Attribute):
        return f"{dotted_name(node.value)}.{node.attr}"
    return node.id if isinstance(node, ast.Name) else ""


def module_marks(tree: ast.Module) -> list[str]:
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(dotted_name(target) == "pytestmark" for target in node.targets):
            values = node.value.elts if isinstance(node.value, ast.List) else [node.value]
            return [dotted_name(value) for value in values]
    return []


def check_file(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    problems = []

    marks = module_marks(tree)
    if "allure.feature" not in marks:
        problems.append(f"{path}:1: pytestmark has no allure.feature")
    if not any(mark.startswith("pytest.mark.") for mark in marks):
        problems.append(f"{path}:1: pytestmark has no pytest marker")

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            if "allure.title" not in map(dotted_name, node.decorator_list):
                problems.append(f"{path}:{node.lineno}: {node.name} has no @allure.title")
        elif isinstance(node, ast.Call) and dotted_name(node).split(".")[-1] in FORBIDDEN_WAITS:
            problems.append(f"{path}:{node.lineno}: fixed pause, wait for a condition instead")
    return problems


def main() -> int:
    files = sorted(Path("tests").rglob("test_*.py"))
    problems = [problem for path in files for problem in check_file(path)]
    print("\n".join(problems) or f"{len(files)} test modules follow the rules")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

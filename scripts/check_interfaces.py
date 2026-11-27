"""Fail when a module's public surface drifts from its frozen Blueprint interface stub.

For every stub under ``docs/blueprint/interfaces/src/tally/``, the matching module under
``src/tally/`` must define the same public functions and classes, with identical signatures,
class bases, decorators, class-level fields, and docstrings. Bodies are not compared.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUBS = ROOT / "docs" / "blueprint" / "interfaces" / "src" / "tally"
SOURCES = ROOT / "src" / "tally"


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Return a function's decorators, name, arguments, and return annotation as text."""
    decorators = "".join(f"@{ast.unparse(d)} " for d in node.decorator_list)
    returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
    return f"{decorators}def {node.name}({ast.unparse(node.args)}){returns}"


def _surface(path: Path) -> dict[str, str]:
    """Return the public surface of a module, keyed by qualified name."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    surface = {"<module>": ast.get_docstring(tree) or ""}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            if not node.name.startswith("_"):
                surface[node.name] = f"{_signature(node)}\n{ast.get_docstring(node) or ''}"
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            bases = ", ".join(ast.unparse(b) for b in node.bases)
            decorators = "".join(f"@{ast.unparse(d)} " for d in node.decorator_list)
            docstring = ast.get_docstring(node) or ""
            surface[node.name] = f"{decorators}class {node.name}({bases})\n{docstring}"
            for item in node.body:
                if isinstance(item, ast.AnnAssign):
                    field = f"{node.name}.{ast.unparse(item.target)}"
                    surface[field] = ast.unparse(item.annotation)
                elif isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef) and (
                    not item.name.startswith("_") or item.name == "__init__"
                ):
                    key = f"{node.name}.{item.name}"
                    surface[key] = f"{_signature(item)}\n{ast.get_docstring(item) or ''}"
    return surface


def main() -> int:
    """Return 0 when every module matches its stub, 1 otherwise, printing each mismatch."""
    failures: list[str] = []
    for stub in sorted(STUBS.glob("*.py")):
        source = SOURCES / stub.name
        if not source.exists():
            failures.append(f"{stub.name}: missing src/tally/{stub.name}")
            continue
        expected, actual = _surface(stub), _surface(source)
        for name in sorted(expected.keys() | actual.keys()):
            if expected.get(name) != actual.get(name):
                failures.append(
                    f"{stub.name}: {name}\n"
                    f"  stub: {expected.get(name)!r}\n"
                    f"  src:  {actual.get(name)!r}"
                )
    for failure in failures:
        print(failure, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

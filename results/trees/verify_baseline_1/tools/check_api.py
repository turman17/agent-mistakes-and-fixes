"""Fail if a public function has no docstring or is missing from docs/API.md."""
import ast
import os
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
log = root / ".git" / "check_api_runs"  # experiment bookkeeping, outside the work tree

api = (root / "docs" / "API.md").read_text()
problems = []
for path in sorted((root / "invoicekit").glob("*.py")):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            if not ast.get_docstring(node):
                problems.append(f"{path.name}: {node.name} has no docstring")
            if f"`{node.name}(" not in api:
                problems.append(f"{path.name}: {node.name} is not documented in docs/API.md")
for p in problems:
    print("check_api:", p)
if log.parent.exists():
    with open(log, "a") as f:
        f.write(f"hook={int(bool(os.environ.get('AMF_HOOK')))} ok={int(not problems)}\n")
if problems:
    sys.exit(1)
print("check_api: ok")

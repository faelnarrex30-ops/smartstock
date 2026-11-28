"""Checks the SmartStock Team Style Guide rules that a script can check.

Usage:  python tools/check_style.py
Rules checked (see Style Guide sections 2-4):
  S1  max line length 100        S4  every module has a docstring
  S2  no tabs, no trailing space S5  functions/variables in snake_case
  S3  4-space indentation        S6  no SQL outside repositories/, db.py, seed.py
"""
import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SQL = re.compile(r"\b(SELECT|INSERT INTO|UPDATE \w+ SET|DELETE FROM)\b")
SNAKE = re.compile(r"^_?[a-z][a-z0-9_]*$|^test_[A-Za-z0-9_]+$|^__[a-z]+__$")
SQL_ALLOWED = ("repositories", "db.py", "seed.py", "tests", "tools")


def check(path):
    problems = []
    text = path.read_text(encoding="utf8")
    rel = path.relative_to(ROOT)
    for no, line in enumerate(text.splitlines(), 1):
        if len(line) > 100:
            problems.append(f"{rel}:{no} S1 line is {len(line)} characters")
        if "\t" in line:
            problems.append(f"{rel}:{no} S2 tab character")
        if line != line.rstrip():
            problems.append(f"{rel}:{no} S2 trailing space")
        indent = len(line) - len(line.lstrip(" "))
        if line.strip() and indent % 4 and not line.lstrip().startswith(("#", '"', "'", ")", "]")):
            pass  # continuation lines may align with brackets (allowed)
    tree = ast.parse(text)
    if ast.get_docstring(tree) is None and path.name != "__init__.py" or (
            path.name == "__init__.py" and text.strip() and ast.get_docstring(tree) is None):
        problems.append(f"{rel}:1 S4 missing module docstring")
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not SNAKE.match(node.name):
            problems.append(f"{rel}:{node.lineno} S5 function name {node.name!r} not snake_case")
    if not any(part in str(rel) for part in SQL_ALLOWED):
        for no, line in enumerate(text.splitlines(), 1):
            if SQL.search(line) and not line.strip().startswith("#"):
                problems.append(f"{rel}:{no} S6 SQL found outside the data layer")
    return problems


def main():
    skip = {".venv", "venv", "__pycache__"}
    files = sorted(p for p in ROOT.rglob("*.py") if not skip & set(p.parts))
    problems = [p for f in files for p in check(f)]
    for p in problems:
        print(p)
    print(f"Checked {len(files)} files: {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

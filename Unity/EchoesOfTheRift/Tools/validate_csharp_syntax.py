#!/usr/bin/env python3
"""Parse every authored Unity C# file and report syntax errors before cloud builds."""
from pathlib import Path
import sys

from tree_sitter import Language, Parser
import tree_sitter_c_sharp

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOTS = (
    PROJECT_ROOT / "Assets" / "Editor",
    PROJECT_ROOT / "Assets" / "Scripts",
)


def collect_diagnostics(node, source, path, errors):
    if node.type == "ERROR" or node.is_missing:
        row, column = node.start_point
        snippet = source.splitlines()[row].strip() if row < len(source.splitlines()) else ""
        errors.append(f"{path}:{row + 1}:{column + 1}: {node.type}: {snippet[:160]}")
    for child in node.children:
        collect_diagnostics(child, source, path, errors)


def main():
    parser = Parser(Language(tree_sitter_c_sharp.language()))
    files = sorted(
        file_path
        for root in SOURCE_ROOTS
        if root.is_dir()
        for file_path in root.rglob("*.cs")
    )
    if not files:
        print("ERROR: no authored C# files were found.", file=sys.stderr)
        return 2

    failures = []
    for file_path in files:
        source = file_path.read_text(encoding="utf-8")
        tree = parser.parse(source.encode("utf-8"))
        collect_diagnostics(tree.root_node, source, file_path.relative_to(PROJECT_ROOT), failures)

    if failures:
        print("UNITY_CSHARP_SYNTAX_FAILED")
        for diagnostic in failures:
            print(diagnostic)
        return 1

    print(f"UNITY_CSHARP_SYNTAX_OK files={len(files)} grammar=tree-sitter-c-sharp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

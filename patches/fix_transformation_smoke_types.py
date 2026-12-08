#!/usr/bin/env python3
"""Keep the cinematic-skip smoke-test result dynamic when its source is a Variant."""
from pathlib import Path
import re

path = Path("tests/godot_smoke.gd")
if not path.is_file():
    raise SystemExit("Godot smoke test is missing.")
source = path.read_text(encoding="utf-8")
pattern = re.compile(r"^(\s*var\s+skip_was_immediate)\s*:=\s*(.+)$", re.MULTILINE)
updated, count = pattern.subn(r"\1 = \2", source)
if count:
    path.write_text(updated, encoding="utf-8")
    print("TRANSFORMATION_SMOKE_TYPE_FIX_APPLIED")
elif re.search(r"^\s*var\s+skip_was_immediate\s*=", source, re.MULTILINE):
    print("TRANSFORMATION_SMOKE_TYPE_FIX_ALREADY_APPLIED")
else:
    raise SystemExit("Expected skip_was_immediate declaration was not found; refusing to alter unrelated code.")

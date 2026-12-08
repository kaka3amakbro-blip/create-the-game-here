"""Regression test for the cinematic-skip smoke-test Variant declaration."""
import unittest
from pathlib import Path
import re


class TransformationSmokeTypingTests(unittest.TestCase):
    def test_skip_result_is_not_forced_to_infer_a_static_type(self):
        source = Path("tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertRegex(
            source,
            re.compile(r"^\s*var\s+skip_was_immediate\s*=", re.MULTILINE),
        )
        self.assertNotRegex(
            source,
            re.compile(r"^\s*var\s+skip_was_immediate\s*:=", re.MULTILINE),
        )


if __name__ == "__main__":
    unittest.main()

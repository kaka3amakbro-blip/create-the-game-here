#!/usr/bin/env python3
"""Static checks for the quality-asset import gate."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class QualityAssetPipelineTests(unittest.TestCase):
    def test_workflow_builds_quality_branch(self):
        workflow = (ROOT / ".github" / "workflows" / "android-build.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("game-dev/quality-overhaul", workflow)
        self.assertIn("Fetch pinned Quaternius CC0 character and animation assets", workflow)
        self.assertIn("QUALITY_ASSET_PROBE_OK", workflow)

    def test_assets_are_pinned_and_license_checked(self):
        verifier = (ROOT / "ci" / "verify_quality_assets.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("14697e33502e41ddbc1b7fdbf56bbf0478027700", verifier)
        self.assertIn("4fccf561b9b2ef73f611efe21981ef8739080065", verifier)
        self.assertIn("CC0 1.0 Universal", verifier)

    def test_probe_requires_real_rig_and_animation_clips(self):
        probe = (ROOT / "ci" / "quality_asset_probe.gd").read_text(
            encoding="utf-8"
        )
        self.assertIn("Skeleton3D", probe)
        self.assertIn("get_bone_count()", probe)
        self.assertIn('"animations"', probe)
        self.assertIn("QUALITY_ASSET_PROBE_OK", probe)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Static checks for the Quaternius production forest pipeline."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProductionNaturePipelineTests(unittest.TestCase):
    def test_pinned_cc0_assets_and_license_are_verified(self):
        verifier = (ROOT / "ci" / "verify_nature_assets.py").read_text(encoding="utf-8")
        self.assertIn("1e8806a1263124a5985ccaed095b129a3435ff2d", verifier)
        self.assertIn("CC0 1.0 Universal", verifier)
        self.assertIn("TwistedTree_1.gltf", verifier)
        self.assertIn("Rock_Medium_1.gltf", verifier)

    def test_world_uses_mesh_batches_and_keeps_collision_fallbacks(self):
        patch = (ROOT / "patches" / "production_forest_asset_integration.py").read_text(encoding="utf-8")
        for token in (
            "MultiMesh.new()", "production_nature_batches", "_queue_nature_instance",
            "_add_nature_tree_collision", "_add_nature_rock_collision",
            "CommonTree_1.gltf", "Pine_1.gltf", "Fern_1.gltf",
            "_spawn_tree_procedural_fallback", "_spawn_rock_procedural_fallback",
        ):
            self.assertIn(token, patch)

    def test_godot_import_probe_and_runtime_smoke_are_required(self):
        probe = (ROOT / "ci" / "production_nature_probe.gd").read_text(encoding="utf-8")
        smoke = (ROOT / "ci" / "production_nature_smoke.gd").read_text(encoding="utf-8")
        self.assertIn("PRODUCTION_NATURE_ASSET_PROBE_OK", probe)
        self.assertIn("PRODUCTION_NATURE_RUNTIME_SMOKE_OK", smoke)
        self.assertIn("get_nodes_in_group", smoke)
        self.assertIn("MultiMeshInstance3D", smoke)

    def test_workflow_downloads_and_gates_the_nature_assets(self):
        workflow = (ROOT / ".github" / "workflows" / "android-build.yml").read_text(encoding="utf-8")
        self.assertIn("NATURE_BASE_URL=", workflow)
        self.assertIn("Stylized_Nature_MegaKit_Standard_LICENSE.txt", workflow)
        self.assertIn("python3 ci/verify_nature_assets.py", workflow)
        self.assertIn("python3 patches/production_forest_asset_integration.py", workflow)
        self.assertIn("production_nature_probe.gd", workflow)
        self.assertIn("production_nature_smoke.gd", workflow)
        self.assertIn("PRODUCTION_NATURE_RUNTIME_SMOKE_OK", workflow)


if __name__ == "__main__":
    unittest.main(verbosity=2)

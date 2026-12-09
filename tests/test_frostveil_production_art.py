"""Frostveil must use the project's verified production glTF nature kit."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FrostveilProductionArtTests(unittest.TestCase):
    def test_frost_forest_loads_original_nature_assets_and_keeps_them_mobile_friendly(self):
        region = (ROOT / "scripts/world/frostveil_region.gd").read_text(encoding="utf-8")
        for marker in (
            'const PRODUCTION_FROST_NATURE_ROOT: String = "res://assets/world/quaternius/nature/"',
            '"Pine_1.gltf"',
            '"Pine_2.gltf"',
            '"CommonTree_2.gltf"',
            '"TwistedTree_1.gltf"',
            '"DeadTree_1.gltf"',
            '"Rock_Medium_1.gltf"',
            '"Bush_Common.gltf"',
            '"Fern_1.gltf"',
            "func _add_frost_nature_asset",
            "set_surface_override_material(surface_index, frost_material)",
            "SHADOW_CASTING_SETTING_OFF",
            "FROSTVEIL_PRODUCTION_NATURE_READY",
        ):
            self.assertIn(marker, region)

    def test_frost_forest_keeps_collision_backed_tree_trunks_and_snow_caps(self):
        region = (ROOT / "scripts/world/frostveil_region.gd").read_text(encoding="utf-8")
        self.assertIn("FrostTreeTrunkCollision_", region)
        self.assertIn("trunk_shape.radius = 0.25", region)
        self.assertIn("func _add_snow_cap", region)
        self.assertIn("NaturalSnowCap", region)
        self.assertNotIn("FrostPine_%02d", region)


if __name__ == "__main__":
    unittest.main()

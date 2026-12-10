"""Regression tests ensure large lazy regions are inspected only after gate entry."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"


class LazyRegionSmokeOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SMOKE.read_text(encoding="utf-8")

    def _assert_after(self, entry_marker: str, content_marker: str):
        self.assertIn(entry_marker, self.source)
        self.assertIn(content_marker, self.source)
        self.assertLess(self.source.index(entry_marker), self.source.index(content_marker))

    def test_frostveil_content_is_checked_after_entering_gate(self):
        self._assert_after('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_frostveil"))',
                           "if frost_region.ice_hazard_count < 2")
        self._assert_after('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_frostveil"))',
                           'var frost_boss: Variant = frost_region.get("boss")')

    def test_drowned_mire_content_is_checked_after_entering_gate(self):
        self._assert_after('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_drowned_mire"))',
                           'if int(mire_region.get("hazard_count")) < 3')

    def test_hollow_citadel_content_is_checked_after_entering_gate(self):
        self._assert_after('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_hollow_citadel"))',
                           'if int(hollow_region.get("floating_island_count")) < 3')

    def test_final_ember_return_compares_the_saved_verdant_gate_position(self):
        self.assertIn('is_equal_approx(instance.get("ember_scar_return_position"))', self.source)
        self.assertNotIn("is_equal_approx(gate_return_position)", self.source)
        self.assertNotIn("EMBER_RETURN_STATE actual=", self.source)
        self.assertIn("The Ember Scar return portal did not restore Verdant Reach", self.source)
    def test_lazy_shells_remain_checked_before_region_content(self):
        self.assertIn("WORLD_REGION_LAZY_LOAD_SMOKE_OK", self.source)
        self.assertIn('var frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion', self.source)
        self.assertIn('var mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D', self.source)
        self.assertIn('var hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D', self.source)


if __name__ == "__main__":
    unittest.main()

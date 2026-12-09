"""Regression tests for procedural terrain texture bounds on mobile."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisualTerrainTextureTests(unittest.TestCase):
    def test_texture_pixel_loops_match_the_128_square_image(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        texture_fn = world.split("func _create_terrain_texture(dirt: bool) -> Texture2D:", 1)[1].split("\nfunc ", 1)[0]
        self.assertIn("Image.create(128, 128", texture_fn)
        self.assertIn("for y in range(128):", texture_fn)
        self.assertIn("for x in range(128):", texture_fn)
        self.assertNotIn("range(256)", texture_fn)


if __name__ == "__main__":
    unittest.main()

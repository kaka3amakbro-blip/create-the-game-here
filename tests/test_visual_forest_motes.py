"""Regression tests for forest atmospheric particle instantiation."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisualForestMotesTests(unittest.TestCase):
    def test_forest_build_calls_particle_spawner(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        build = world.split("func _build_forest_region() -> void:", 1)[1].split("\nfunc ", 1)[0]
        self.assertIn("_spawn_forest_motes()", build)

    def test_forest_motes_create_named_lightweight_gpu_particles(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        spawner = world.split("func _spawn_forest_motes() -> void:", 1)[1].split("\nfunc ", 1)[0]
        self.assertIn('particles.name = "ForestMotes"', spawner)
        self.assertIn("particles.amount = 48", spawner)
        self.assertIn("GPUParticles3D", world)


if __name__ == "__main__":
    unittest.main()

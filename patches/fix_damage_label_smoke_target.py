"""Use a fresh live 3D target for the floating-damage smoke test."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    if source.count(old) != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {source.count(old)}.")
    return source.replace(old, new, 1)


def patch_smoke() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    old_call = '\tplayer.call("_spawn_combat_hit_feedback", front_target, Vector3.RIGHT, true, 37.0)\n'
    new_call = (
        '\tvar damage_feedback_target := Node3D.new()\n'
        '\tdamage_feedback_target.name = "DamageFeedbackSmokeTarget"\n'
        '\tinstance.add_child(damage_feedback_target)\n'
        '\tdamage_feedback_target.global_position = player.global_position + Vector3(1.25, 0.0, -0.5)\n'
        '\tplayer.call("_spawn_combat_hit_feedback", damage_feedback_target, Vector3.RIGHT, true, 37.0)\n'
    )
    source = replace_once(source, old_call, new_call, "floating damage feedback smoke target")

    old_check = (
        '\tvar found_damage_number := false\n'
        '\tfor damage_node in instance.find_children("CombatDamageNumber", "Label3D", true, false):\n'
        '\t\tif str(damage_node.text) == "37":\n'
        '\t\t\tfound_damage_number = true\n'
        '\t\t\tbreak\n'
    )
    new_check = (
        '\tvar target_damage_label := damage_feedback_target.get_node_or_null("CombatDamageNumber") as Label3D\n'
        '\tvar found_damage_number: bool = target_damage_label != null and str(target_damage_label.text) == "37"\n'
    )
    source = replace_once(source, old_check, new_check, "floating damage label target assertion")
    path.write_text(source, encoding="utf-8")


def patch_regression_test() -> None:
    path = ROOT / "tests/test_verdant_world_quality_expansion.py"
    source = path.read_text(encoding="utf-8")
    if "test_damage_feedback_smoke_uses_a_fresh_live_target" in source:
        print("DAMAGE_LABEL_SMOKE_TARGET_REGRESSION_TEST_ALREADY_PRESENT")
        return
    anchor = "    def test_godot_smoke_tests_cover_expansion_discovery_and_impact_fx(self):\n"
    block = '''    def test_damage_feedback_smoke_uses_a_fresh_live_target(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        player = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn('var damage_feedback_target := Node3D.new()', smoke)
        self.assertIn('damage_feedback_target.get_node_or_null("CombatDamageNumber")', smoke)
        self.assertIn('target.add_child(damage_number)', player)
        self.assertNotIn('player.call("_spawn_combat_hit_feedback", front_target, Vector3.RIGHT, true, 37.0)', smoke)

'''
    source = replace_once(source, anchor, block + anchor, "damage label regression test insertion")
    path.write_text(source, encoding="utf-8")


def main() -> None:
    patch_smoke()
    patch_regression_test()
    print("FRESH_TARGET_DAMAGE_LABEL_SMOKE_FIX_APPLIED")


if __name__ == "__main__":
    main()

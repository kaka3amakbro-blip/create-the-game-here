#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def require_once(source: str, old: str, new: str, label: str) -> str:
    if new in source: return source
    if source.count(old) != 1: raise SystemExit(f"Expected one anchor for {label}; found {source.count(old)}.")
    return source.replace(old, new, 1)

def add_helper(source: str, anchor: str, label: str) -> str:
    if "func _locale_text(key: String) -> String:" in source: return source
    helper = ('func _locale_text(key: String) -> String:\n'
              '\tvar locale_node := get_node_or_null("/root/GameLocale")\n'
              '\tif locale_node == null:\n\t\treturn key\n'
              '\treturn str(locale_node.call("t", key))\n\n')
    if source.count(anchor) != 1: raise SystemExit(f"Could not locate {label} helper point.")
    return source.replace(anchor, helper + anchor, 1)

def patch_player() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    s = path.read_text(encoding="utf-8")
    s = require_once(s,
        '\tvar sensitivity: float = GameLocale.camera_sensitivity * CAMERA_DRAG_MULTIPLIER\n',
        '\tvar locale_node := get_node_or_null("/root/GameLocale")\n'
        '\tvar camera_sensitivity := 0.006\n'
        '\tif locale_node != null:\n'
        '\t\tcamera_sensitivity = float(locale_node.get("camera_sensitivity"))\n'
        '\tvar sensitivity: float = camera_sensitivity * CAMERA_DRAG_MULTIPLIER\n',
        "PlayerController camera sensitivity")
    s = add_helper(s, "func set_move_input(value: Vector2) -> void:\n", "PlayerController")
    path.write_text(s.replace("GameLocale.t(", "_locale_text("), encoding="utf-8")

def patch_discovery() -> None:
    path = ROOT / "scripts/world/verdant_discovery.gd"
    s = path.read_text(encoding="utf-8")
    s = require_once(s, '\tlabel.text = GameLocale.t(title_key)\n',
        '\tvar locale_node := get_node_or_null("/root/GameLocale")\n'
        '\tlabel.text = str(locale_node.call("t", title_key)) if locale_node != null else title_key\n',
        "discovery nameplate")
    path.write_text(s, encoding="utf-8")

def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    s = path.read_text(encoding="utf-8")
    s = add_helper(s, "func _ready() -> void:\n", "VerdantReach")
    path.write_text(s.replace("GameLocale.t(", "_locale_text("), encoding="utf-8")

def patch_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    s = path.read_text(encoding="utf-8")
    s = add_helper(s, "func _ready() -> void:\n", "MobileHUD")
    s = s.replace("GameLocale.t(", "_locale_text(")
    s = require_once(s,
        '\troot.layout_direction = Control.LAYOUT_DIRECTION_RTL if GameLocale.language == "ar" else Control.LAYOUT_DIRECTION_LTR\n',
        '\tvar active_locale := get_node_or_null("/root/GameLocale")\n'
        '\tvar is_arabic := active_locale != null and str(active_locale.get("language")) == "ar"\n'
        '\troot.layout_direction = Control.LAYOUT_DIRECTION_RTL if is_arabic else Control.LAYOUT_DIRECTION_LTR\n',
        "MobileHUD RTL")
    s = require_once(s,
        '\tif GameLocale.vibration_enabled and OS.has_feature("mobile"):\n',
        '\tvar active_locale := get_node_or_null("/root/GameLocale")\n'
        '\tif active_locale != null and bool(active_locale.get("vibration_enabled")) and OS.has_feature("mobile"):\n',
        "MobileHUD vibration")
    path.write_text(s, encoding="utf-8")

def patch_tests() -> None:
    boss = ROOT / "tests/test_verdant_warden_boss.py"
    s = boss.read_text(encoding="utf-8")
    old = 'self.assertIn(\'hud.update_enemy_health(current, maximum, GameLocale.t("boss_verdant_warden"))\', world)'
    new = 'self.assertIn(\'hud.update_enemy_health(current, maximum, _locale_text("boss_verdant_warden"))\', world)'
    boss.write_text(require_once(s, old, new, "boss locale test"), encoding="utf-8")
    target = ROOT / "tests/test_verdant_world_quality_expansion.py"
    s = target.read_text(encoding="utf-8")
    if "test_class_scripts_resolve_locale_through_the_live_scene_tree" not in s:
        anchor = "    def test_godot_smoke_tests_cover_expansion_discovery_and_impact_fx(self):\n"
        block = '''    def test_class_scripts_resolve_locale_through_the_live_scene_tree(self):
        targets = (
            "scripts/player/player_controller.gd",
            "scripts/world/verdant_reach.gd",
            "scripts/world/verdant_discovery.gd",
            "scripts/ui/mobile_hud.gd",
        )
        for relative in targets:
            source = (ROOT / relative).read_text(encoding="utf-8")
            self.assertNotIn("GameLocale.t(", source)
            self.assertIn('/root/GameLocale', source)
        player = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        hud = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertNotIn("GameLocale.camera_sensitivity", player)
        self.assertNotIn("GameLocale.language", hud)
        self.assertNotIn("GameLocale.vibration_enabled", hud)

'''
        if s.count(anchor) != 1: raise SystemExit("Could not insert runtime locale regression test.")
        s = s.replace(anchor, block + anchor, 1)
    target.write_text(s, encoding="utf-8")

def main() -> None:
    patch_player()
    patch_discovery()
    patch_world()
    patch_hud()
    patch_tests()
    print("RUNTIME_LOCALE_LOOKUP_FIX_APPLIED")

if __name__ == "__main__":
    main()

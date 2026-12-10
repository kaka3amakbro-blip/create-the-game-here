#!/usr/bin/env python3
"""Use owner-bound Callables instead of lambdas that outlive freed Godot nodes."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
PLAYER = ROOT / "scripts/player/player_controller.gd"

OLD_HUD = """\t\t\tvar timer := get_tree().create_timer(2.6)
\t\t\ttimer.timeout.connect(func() -> void:
\t\t\t\tif is_instance_valid(message_label) and message_label.text == value:
\t\t\t\t\tmessage_label.text = ""
\t\t\t)
"""
NEW_HUD = """\t\t\tvar timer := get_tree().create_timer(2.6)
\t\t\ttimer.timeout.connect(Callable(self, "_clear_message_if_matches").bind(value))

func _clear_message_if_matches(expected_text: String) -> void:
\tif is_instance_valid(message_label) and message_label.text == expected_text:
\t\tmessage_label.text = ""
"""

OLD_PLAYER = """\t\tget_tree().create_timer(particles.lifetime + 0.15, true, false, true).timeout.connect(func() -> void:
\t\t\tif is_instance_valid(particles):
\t\t\t\tparticles.queue_free()
\t\t)
"""
NEW_PLAYER = """\t\tvar cleanup_timer := get_tree().create_timer(particles.lifetime + 0.15, true, false, true)
\t\tcleanup_timer.timeout.connect(Callable(self, "_free_particle_if_valid").bind(particles))
"""

PLAYER_HELPER_ANCHOR = "func _spawn_transformation_light(form: int) -> void:\\n"
PLAYER_HELPER = """func _free_particle_if_valid(node: Node) -> void:
\tif is_instance_valid(node):
\t\tnode.queue_free()

"""

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor, found {count}; refusing an unsafe edit.")
    return source.replace(old, new, 1)

def main() -> None:
    hud = HUD.read_text(encoding="utf-8")
    hud = replace_once(hud, OLD_HUD, NEW_HUD, "HUD message timer lambda")
    HUD.write_text(hud, encoding="utf-8")

    player = PLAYER.read_text(encoding="utf-8")
    player = replace_once(player, OLD_PLAYER, NEW_PLAYER, "combat particle cleanup timer lambda")
    if PLAYER_HELPER not in player:
        if player.count("func _spawn_transformation_light(form: int) -> void:") != 1:
            raise SystemExit("Could not find the unique player helper insertion point.")
        player = player.replace("func _spawn_transformation_light(form: int) -> void:\\n", PLAYER_HELPER + "func _spawn_transformation_light(form: int) -> void:\\n", 1)
    PLAYER.write_text(player, encoding="utf-8")
    print("DEFERRED_LAMBDA_CLEANUP_USES_OWNER_BOUND_CALLABLES")

if __name__ == "__main__":
    main()

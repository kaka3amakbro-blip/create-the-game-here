#!/usr/bin/env python3
"""Replace teardown-sensitive timer lambdas with owner-bound Callables."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
PLAYER = ROOT / "scripts/player/player_controller.gd"

def replace_timer_lambda(path: Path, marker: str, replacement_lines: list[str], label: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    if any("Callable(self," in line and marker.split("(", 1)[0] in marker for line in lines):
        # The method-specific check below is the authoritative idempotency guard.
        pass
    if any(replacement_lines[0].strip() in line for line in lines):
        print(f"{label}_ALREADY_FIXED")
        return
    start = next((i for i, line in enumerate(lines) if marker in line), None)
    if start is None:
        raise SystemExit(f"Could not find {label} timer connection.")
    indent = lines[start][:len(lines[start]) - len(lines[start].lstrip())]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].strip() == ")" and lines[i].startswith(indent)), None)
    if end is None:
        raise SystemExit(f"Could not find the closing line for {label} timer lambda.")
    lines[start:end + 1] = [indent + item for item in replacement_lines]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{label}_OWNER_BOUND_CALLABLE_APPLIED")

def insert_before_function(path: Path, function_name: str, helper_lines: list[str], label: str) -> None:
    source = path.read_text(encoding="utf-8")
    if helper_lines[0] in source:
        return
    lines = source.splitlines()
    index = next((i for i, line in enumerate(lines) if line.startswith(f"func {function_name}")), None)
    if index is None:
        raise SystemExit(f"Could not find insertion point for {label}.")
    lines[index:index] = helper_lines + [""]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main() -> None:
    replace_timer_lambda(
        HUD,
        "timer.timeout.connect(func() -> void:",
        ['timer.timeout.connect(Callable(self, "_clear_message_if_matches").bind(value))'],
        "HUD_MESSAGE_TIMER",
    )
    insert_before_function(
        HUD,
        "_bar_background() -> StyleBoxFlat:",
        [
            "func _clear_message_if_matches(expected_text: String) -> void:",
            "\tif is_instance_valid(message_label) and message_label.text == expected_text:",
            '\t\tmessage_label.text = ""',
        ],
        "HUD_MESSAGE_CLEAR",
    )

    replace_timer_lambda(
        PLAYER,
        "get_tree().create_timer(particles.lifetime + 0.15, true, false, true).timeout.connect(func() -> void:",
        [
            "var cleanup_timer := get_tree().create_timer(particles.lifetime + 0.15, true, false, true)",
            'cleanup_timer.timeout.connect(Callable(self, "_free_particle_if_valid").bind(particles))',
        ],
        "COMBAT_PARTICLE_TIMER",
    )
    insert_before_function(
        PLAYER,
        "_spawn_transformation_light(form: int) -> void:",
        [
            "func _free_particle_if_valid(node: Node) -> void:",
            "\tif is_instance_valid(node):",
            "\t\tnode.queue_free()",
        ],
        "COMBAT_PARTICLE_FREE",
    )
    print("DEFERRED_LAMBDA_CLEANUP_USES_OWNER_BOUND_CALLABLES")

if __name__ == "__main__":
    main()

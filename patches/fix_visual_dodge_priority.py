"""Prioritize readable dodge poses over all lingering action states."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HERO = ROOT / "scripts/player/hero_visual.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    hero = HERO.read_text(encoding="utf-8")
    hero, count = re.subn(
        r"const DODGE_POSE_DURATION: float = [0-9]+(?:\.[0-9]+)?",
        "const DODGE_POSE_DURATION: float = 0.46",
        hero,
        count=1,
    )
    if count != 1:
        raise SystemExit("Dodge pose duration constant was not found.")

    start = hero.find("func play_dodge(")
    if start < 0:
        raise SystemExit("play_dodge() was not found.")
    end = hero.find("\nfunc ", start + 1)
    if end < 0:
        end = len(hero)
    dodge = hero[start:end]
    if "attack_time = 0.0" not in dodge:
        lines = dodge.splitlines()
        lines[1:1] = [
            "\t# Defensive cancel: dodge overrides attack, guard, hit and transformation poses.",
            "\tattack_time = 0.0",
            "\tblocking_pose = false",
            "\tparry_pose_time = 0.0",
            "\thit_flash_time = 0.0",
            "\ttransformation_time = 0.0",
            "\ttransformation_finish_time = 0.0",
        ]
        dodge = "\n".join(lines) + ("\n" if hero[end - 1:end] == "\n" else "")
        hero = hero[:start] + dodge + hero[end:]

    dodge_start = hero.find("func play_dodge(")
    dodge_end = hero.find("\nfunc ", dodge_start + 1)
    dodge_block = hero[dodge_start:dodge_end]
    if 'animation_state = "dodge"' not in dodge_block:
        raise SystemExit("Dodge pose state is not assigned.")

    HERO.write_text(hero, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    smoke = replace_once(
        smoke,
        '\thero_visual.call("play_dodge", Vector3.RIGHT)\n\tawait process_frame',
        '\t# Prove a defensive dodge interrupts a heavy swing in the same frame.\n'
        '\thero_visual.call("play_combo_attack", 2, true)\n'
        '\thero_visual.call("play_dodge", Vector3.RIGHT)\n'
        '\tawait process_frame',
        "heavy-attack to dodge smoke sequence",
    )
    SMOKE.write_text(smoke, encoding="utf-8")
    print("DODGE_ANIMATION_PRIORITY_FIX_OK")
    print("DODGE_HEAVY_ATTACK_CANCEL_SMOKE_APPLIED")


if __name__ == "__main__":
    main()

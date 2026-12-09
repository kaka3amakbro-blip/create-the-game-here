"""Prioritize readable dodge poses over lingering offensive/defensive actions."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HERO = ROOT / "scripts/player/hero_visual.gd"


def main() -> None:
    source = HERO.read_text(encoding="utf-8")

    duration_pattern = r"const DODGE_POSE_DURATION: float = [0-9]+(?:\.[0-9]+)?"
    source, duration_count = re.subn(
        duration_pattern,
        "const DODGE_POSE_DURATION: float = 0.46",
        source,
        count=1,
    )
    if duration_count != 1:
        raise SystemExit("Could not find exactly one dodge pose duration constant.")

    start = source.find("func play_dodge(")
    if start < 0:
        raise SystemExit("play_dodge() was not found in hero_visual.gd.")
    end = source.find("\nfunc ", start + 1)
    if end < 0:
        end = len(source)
    block = source[start:end]

    if "attack_time = 0.0" not in block:
        lines = block.splitlines()
        if not lines:
            raise SystemExit("play_dodge() has no function body.")
        lines.insert(1, "\t# Defensive cancel: stop older poses before entering the dodge.")
        lines.insert(2, "\tattack_time = 0.0")
        lines.insert(3, "\tblocking_pose = false")
        lines.insert(4, "\tparry_pose_time = 0.0")
        block = "\n".join(lines) + ("\n" if source[end - 1:end] == "\n" else "")
        source = source[:start] + block + source[end:]

    if 'animation_state = "dodge"' not in block and 'animation_state = "dodge"' not in source[start:end]:
        raise SystemExit("Dodge animation state assignment is missing; refusing a partial hotfix.")

    HERO.write_text(source, encoding="utf-8")
    print("DODGE_ANIMATION_PRIORITY_FIX_OK")


if __name__ == "__main__":
    main()

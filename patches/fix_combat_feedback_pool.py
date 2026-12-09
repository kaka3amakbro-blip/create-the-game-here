"""Keep the visual particle cap from suppressing damage labels and hit audio."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
FEEDBACK_TEST = ROOT / "tests/test_combat_hit_feedback.py"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    source = PLAYER.read_text(encoding="utf-8")
    old_cap = (
        '\t# Cap simultaneous impact bursts so multi-target Rift Burst stays mobile-friendly.\n'
        '\tif get_tree().get_nodes_in_group("combat_impact_feedback").size() >= 6:\n'
        '\t\treturn\n'
    )
    new_cap = (
        '\t# Cap only new GPU sparks; never skip damage numbers, hit audio or camera response.\n'
        '\tvar allow_impact_sparks: bool = get_tree().get_nodes_in_group("combat_impact_feedback").size() < 6\n'
    )
    if old_cap in source:
        source = replace_once(source, old_cap, new_cap, "particle-only feedback cap")
    elif new_cap not in source:
        raise SystemExit("Neither the old nor corrected impact-particle cap was found.")

    start = source.find('\t# A short one-shot GPU burst gives every confirmed hit a readable contact point.\n')
    end_anchor = '\tsparks.finished.connect(sparks.queue_free)\n'
    if start < 0:
        raise SystemExit("Could not find the impact spark block.")
    end = source.find(end_anchor, start)
    if end < 0:
        raise SystemExit("Could not find end of the impact spark block.")
    end += len(end_anchor)
    block = source[start:end]
    if 'if allow_impact_sparks:' not in block:
        indented = ''.join('\t' + line if line.strip() else line for line in block.splitlines(keepends=True))
        wrapped = '\tif allow_impact_sparks:\n' + indented
        source = source[:start] + wrapped + source[end:]
    PLAYER.write_text(source, encoding="utf-8")

    feedback_test = FEEDBACK_TEST.read_text(encoding="utf-8")
    old_line = next((line for line in feedback_test.splitlines() if 'size() >= 6' in line and 'self.assertIn' in line), None)
    new_line = '        self.assertIn("var allow_impact_sparks: bool = get_tree().get_nodes_in_group(\\"combat_impact_feedback\\").size() < 6", source)'
    if old_line is not None:
        feedback_test = replace_once(feedback_test, old_line, new_line, "particle-only VFX cap regression assertion")
    elif new_line not in feedback_test:
        raise SystemExit("Could not find current VFX cap assertion or its corrected form.")
    FEEDBACK_TEST.write_text(feedback_test, encoding="utf-8")
    print("COMBAT_FEEDBACK_POOL_SCOPE_FIX_OK")


if __name__ == "__main__":
    main()

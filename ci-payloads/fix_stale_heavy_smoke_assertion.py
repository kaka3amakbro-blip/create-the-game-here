#!/usr/bin/env python3
"""Update the legacy heavy-combo smoke assertion to the dedicated finisher clip."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "ci/production_hero_smoke.gd"

old = '''\tawait process_frame
\tif animation_player.current_animation != "Sword_Attack":
\t\tpush_error("Heavy combo did not select the imported Sword_Attack clip.")
\t\tquit(1)
\t\treturn
'''
new = '''\tif animation_player.current_animation != "CombatVariants/Sword_Attack_Finisher":
\t\tpush_error("Heavy combo did not preserve the dedicated finisher arc.")
\t\tquit(1)
\t\treturn
'''
def main() -> None:
    source = SMOKE.read_text(encoding="utf-8")
    if new in source:
        print("HEAVY_FINISHER_SMOKE_ASSERTION_ALREADY_UPDATED")
        return
    if source.count(old) != 1:
        raise SystemExit(f"Expected one stale heavy Sword_Attack assertion, found {source.count(old)}.")
    SMOKE.write_text(source.replace(old, new, 1), encoding="utf-8")
    print("HEAVY_FINISHER_SMOKE_ASSERTION_UPDATED")

if __name__ == "__main__":
    main()

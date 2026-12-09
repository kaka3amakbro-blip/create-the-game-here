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
    source = source.replace(old, new, 1)
    bow_anchor = '''\thero.call("set_equipped_weapon", "bow")
\thero.call("set_motion", 0.0)
\tawait process_frame
\tif animation_player.current_animation != "Pistol_Aim_Neutral":
'''
    bow_replacement = '''\thero.call("set_equipped_weapon", "bow")
\thero.call("set_motion", 0.0)
\t# Allow the intentional landing pose to finish before checking the bow-ready idle.
\tawait create_timer(0.40).timeout
\tif animation_player.current_animation != "Pistol_Aim_Neutral":
'''
    if bow_replacement not in source:
        if source.count(bow_anchor) != 1:
            raise SystemExit(f"Expected one bow-ready assertion after landing, found {source.count(bow_anchor)}.")
        source = source.replace(bow_anchor, bow_replacement, 1)
    SMOKE.write_text(source, encoding="utf-8")
    print("HEAVY_FINISHER_AND_WEAPON_READY_SMOKE_ASSERTIONS_UPDATED")

if __name__ == "__main__":
    main()

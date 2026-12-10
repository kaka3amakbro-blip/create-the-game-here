#!/usr/bin/env python3
"""Prioritize the heavy attack finisher over the numbered light-combo variants."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO = ROOT / "scripts/player/hero_visual.gd"

old = '''\t\t\tif _sword_combo_variants_ready:
\t\t\t\tif combo_pose_step == 2:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo2"
\t\t\t\telif combo_pose_step == 3:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo3"
\t\t\t\telif combo_pose_step >= 4 or attack_is_heavy:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Finisher"
'''
new = '''\t\t\tif _sword_combo_variants_ready:
\t\t\t\t# Heavy attacks always take the finisher arc, regardless of the combo index.
\t\t\t\tif attack_is_heavy or combo_pose_step >= 4:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Finisher"
\t\t\t\telif combo_pose_step == 2:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo2"
\t\t\t\telif combo_pose_step == 3:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo3"
'''

def main() -> None:
    source = HERO.read_text(encoding="utf-8")
    if new in source:
        print("HEAVY_FINISHER_PRIORITY_ALREADY_APPLIED")
        return
    if source.count(old) != 1:
        raise SystemExit(f"Expected one sword combo selection block, found {source.count(old)}.")
    HERO.write_text(source.replace(old, new, 1), encoding="utf-8")
    updated = HERO.read_text(encoding="utf-8")
    if updated.index('if attack_is_heavy or combo_pose_step >= 4:') > updated.index('elif combo_pose_step == 2:'):
        raise SystemExit("Heavy finisher priority is not ahead of numbered combo links.")
    print("HEAVY_ATTACK_FINISHER_PRIORITY_FIXED")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run lazy-region runtime assertions only after entering each region gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"


def replace_between(source: str, start_marker: str, end_marker: str, replacement: str, label: str) -> str:
    start = source.find(start_marker)
    if start < 0:
        raise SystemExit(f"Could not locate {label} start marker.")
    end = source.find(end_marker, start + len(start_marker))
    if end < 0:
        raise SystemExit(f"Could not locate {label} end marker.")
    return source[:start] + replacement + source[end:]


FROST_SHELL = '''\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion
\tvar frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
\tif frost_region == null or frost_gate == null:
\t\tpush_error("Frostveil lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

FROST_ENTRY_AND_CONTENT = '''\tif not bool(instance.get("in_frostveil")) or not frost_region.visible or ember_region.visible or ember_atmosphere.region_style != "frost" or player.global_position.distance_to(frost_region.global_position) > 50.0:
\t\tpush_error("The Frostveil gate did not transition from Ember Scar or apply the frozen biome palette.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar frost_boss: Variant = frost_region.get("boss")
\tif frost_region.ice_hazard_count < 2 or frost_region.chest == null or frost_region.return_portal == null or frost_region.castle_altar == null or frost_region.scout == null:
\t\tpush_error("Frostveil is missing its connected cracked ice, village scout, cache, return portal or citadel altar after gate entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif frost_region.get_node_or_null("FrozenLakeBridge/BridgeWalkableCollision") == null or frost_region.get_node_or_null("FrostveilSnowTerrain") == null or frost_region.get_node_or_null("FrozenVillageHut_01/HutFloorCollision") == null or frost_region.get_node_or_null("BlueglassIceCave/BlueglassCaveFloorCollision") == null or frost_region.get_node_or_null("IceboundCitadel/IceCitadelBackWallCollision") == null or frost_region.wraiths.size() < 2 or frost_region.archers.size() < 1:
\t\tpush_error("Frostveil needs a collision-backed snowfield, frozen bridge, ice cave, ice citadel and distinct frost enemies after gate entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not frost_region.wraiths[0].activated or not frost_region.archers[0].activated or frost_boss == null:
\t\tpush_error("Frostveil enemy activation or Glacial Sentinel spawning failed on region entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

MIRE_SHELL = '''\tvar mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D
\tvar mire_gate: Node3D = instance.get_node_or_null("DrownedMireGate") as Node3D
\tif mire_region == null or mire_gate == null:
\t\tpush_error("Drowned Mire lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

MIRE_ENTRY_AND_CONTENT = '''\tif not bool(instance.get("in_drowned_mire")) or not mire_region.visible or frost_region.visible or ember_atmosphere.region_style != "mire" or player.global_position.distance_to(mire_region.global_position) > 50.0:
\t\tpush_error("Drowned Mire gate did not transition from Frostveil or apply its biome atmosphere.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif int(mire_region.get("hazard_count")) < 3 or mire_region.get("guide") == null or mire_region.get("boss_altar") == null or mire_region.get("return_portal") == null:
\t\tpush_error("Drowned Mire lacks its bog pools, guide, altar or return portal after gate entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

HOLLOW_SHELL = '''\tvar hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D
\tvar hollow_gate: Node3D = instance.get_node_or_null("HollowCitadelGate") as Node3D
\tif hollow_region == null or hollow_gate == null:
\t\tpush_error("Hollow Citadel lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

HOLLOW_ENTRY_AND_CONTENT = '''\tif not bool(instance.get("in_hollow_citadel")) or not hollow_region.visible or mire_region.visible or ember_atmosphere.region_style != "citadel" or player.global_position.distance_to(hollow_region.global_position) > 50.0:
\t\tpush_error("Hollow Citadel gate did not transition from Drowned Mire or apply its rift atmosphere.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif int(hollow_region.get("floating_island_count")) < 3 or int(hollow_region.get("secret_chamber_count")) < 2 or hollow_region.get("guide") == null or hollow_region.get("boss_altar") == null or hollow_region.get("return_portal") == null:
\t\tpush_error("Hollow Citadel lacks its fortress, floating isles, secret chambers, guide, altar or return portal after gate entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''


def main() -> None:
    smoke = SMOKE.read_text(encoding="utf-8")

    smoke = replace_between(
        smoke,
        '\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion\n',
        '\tif not bool(instance.get("frostveil_unlocked"))',
        FROST_SHELL,
        "Frostveil lazy shell",
    )
    smoke = replace_between(
        smoke,
        '\tif not bool(instance.get("in_frostveil"))',
        '\tember_atmosphere.set_weather("blizzard")',
        FROST_ENTRY_AND_CONTENT,
        "Frostveil gate transition and content",
    )

    smoke = replace_between(
        smoke,
        '\tvar mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D\n',
        '\tif not bool(instance.get("drowned_mire_unlocked"))',
        MIRE_SHELL,
        "Drowned Mire lazy shell",
    )
    smoke = replace_between(
        smoke,
        '\tif not bool(instance.get("in_drowned_mire"))',
        '\tvar mire_boss: Variant = mire_region.get("boss")',
        MIRE_ENTRY_AND_CONTENT,
        "Drowned Mire gate transition and content",
    )

    smoke = replace_between(
        smoke,
        '\tvar hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D\n',
        '\tif not bool(instance.get("hollow_citadel_unlocked"))',
        HOLLOW_SHELL,
        "Hollow Citadel lazy shell",
    )
    smoke = replace_between(
        smoke,
        '\tif not bool(instance.get("in_hollow_citadel"))',
        '\tvar citadel_enemies: Array = hollow_region.get("enemies")',
        HOLLOW_ENTRY_AND_CONTENT,
        "Hollow Citadel gate transition and content",
    )

    SMOKE.write_text(smoke, encoding="utf-8")

    # Verify the final portal against the exact position recorded before entering Ember Scar.
    # The old smoke test captured its comparison point after teleporting into Ember (190, 0.14, 36),
    # while the gameplay correctly stores the Verdant-side gate position before that teleport.
    return_error_text = "The Ember Scar return portal did not restore Verdant Reach after leaving Frostveil."
    smoke = "\n".join(line for line in smoke.splitlines() if "EMBER_RETURN_STATE actual=" not in line) + "\n"
    marker_index = smoke.rfind(return_error_text)
    if marker_index < 0:
        raise SystemExit("Could not find the final Ember return assertion.")
    assertion_start = smoke.rfind("\tif ", 0, marker_index)
    assertion_end = smoke.find("\n", assertion_start)
    if assertion_start < 0 or assertion_end < 0:
        raise SystemExit("Could not locate the final Ember return condition.")
    assertion = smoke[assertion_start:assertion_end]
    saved_return = 'instance.get("ember_scar_return_position")'
    if "gate_return_position" in assertion:
        assertion = assertion.replace("gate_return_position", saved_return)
        smoke = smoke[:assertion_start] + assertion + smoke[assertion_end:]
    elif saved_return not in assertion:
        raise SystemExit("Final Ember return check does not compare a known saved return position.")
    if "EMBER_RETURN_STATE actual=" in smoke:
        raise SystemExit("Temporary Ember return diagnostic was not removed.")
    SMOKE.write_text(smoke, encoding="utf-8")

    # The final return must be compared with the position captured when Ember was entered.
    # gate_return_position is a different earlier checkpoint and is not the Ember return target.
    old_leave = '\\tinstance.call("_leave_ember_scar")\\n'
    new_leave = (
        '\\tvar expected_ember_return_position: Vector3 = instance.get("ember_scar_return_position")\\n'
        + old_leave
    )
    if "var expected_ember_return_position: Vector3" not in smoke:
        if smoke.count(old_leave) != 1:
            raise SystemExit("Could not locate the final Ember return call.")
        smoke = smoke.replace(old_leave, new_leave, 1)

    old_return_check = 'if bool(instance.get("in_ember_scar")) or ember_region.visible or ember_atmosphere.region_style != "verdant" or not player.global_position.is_equal_approx(gate_return_position):'
    new_return_check = 'if bool(instance.get("in_ember_scar")) or ember_region.visible or ember_atmosphere.region_style != "verdant" or not player.global_position.is_equal_approx(expected_ember_return_position):'
    if new_return_check not in smoke:
        if smoke.count(old_return_check) != 1:
            raise SystemExit("Could not locate the final Ember return-position assertion.")
        smoke = smoke.replace(old_return_check, new_return_check, 1)
        SMOKE.write_text(smoke, encoding="utf-8")

    # The older Frostveil regression expected a boss reference before the gate
    # was entered. Keep its coverage, but assert the dynamic lookup happens after entry.
    frost_test = ROOT / "tests/test_frostveil_region.py"
    frost_test_source = frost_test.read_text(encoding="utf-8")
    old_boss_assertion = '        self.assertIn("var frost_boss: Variant = null", smoke)\n'
    new_boss_assertion = (
        '        self.assertIn(\'var frost_boss: Variant = frost_region.get("boss")\', smoke)\n'
        '        self.assertGreater(smoke.index(\'var frost_boss: Variant = frost_region.get("boss")\'), smoke.index(\'if not bool(instance.get("in_frostveil"))\'))\n'
        '        self.assertNotIn("var frost_boss: Variant = null", smoke)\n'
    )
    if new_boss_assertion not in frost_test_source:
        if frost_test_source.count(old_boss_assertion) != 1:
            raise SystemExit("Could not locate the legacy Frostveil boss-reference regression assertion.")
        frost_test_source = frost_test_source.replace(old_boss_assertion, new_boss_assertion, 1)
        frost_test.write_text(frost_test_source, encoding="utf-8")

    verify = SMOKE.read_text(encoding="utf-8")
    assertions = (
        ('var frost_boss: Variant = frost_region.get("boss")', "Frostveil"),
        ('if frost_region.ice_hazard_count < 2', "Frostveil"),
        ('if int(mire_region.get("hazard_count")) < 3', "Drowned Mire"),
        ('if int(hollow_region.get("floating_island_count")) < 3', "Hollow Citadel"),
    )
    for marker, label in assertions:
        if marker not in verify:
            raise SystemExit(f"Missing {label} post-entry assertion: {marker}")
    for entry, check, label in (
        ('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_frostveil"))', "if frost_region.ice_hazard_count < 2", "Frostveil"),
        ('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_drowned_mire"))', 'if int(mire_region.get("hazard_count")) < 3', "Drowned Mire"),
        ('instance.call("_handle_interaction")\n\tif not bool(instance.get("in_hollow_citadel"))', 'if int(hollow_region.get("floating_island_count")) < 3', "Hollow Citadel"),
    ):
        if verify.find(entry) < 0 or verify.find(check) < verify.find(entry):
            raise SystemExit(f"{label} content is checked before its gate entry.")
    print("ALL_LAZY_REGION_SMOKE_ASSERTIONS_RUN_AFTER_GATE_ENTRY")


if __name__ == "__main__":
    main()

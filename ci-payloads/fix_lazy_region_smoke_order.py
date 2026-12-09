#!/usr/bin/env python3
"""Run lazy-region runtime assertions only after entering each region gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"

OLD_FROST = '''\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion
\tvar frost_boss: Variant = null
\tif frost_region != null:
\t\tfrost_boss = frost_region.get("boss")
\tvar frost_boss: Variant = null
\tif frost_region != null:
\t\tfrost_boss = frost_region.get("boss")
\tvar frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
\tif frost_region == null or frost_gate == null or frost_region.ice_hazard_count < 2 or frost_region.chest == null or frost_region.return_portal == null or frost_region.castle_altar == null or frost_region.scout == null:
\t\tpush_error("Frostveil is missing its connected gate, cracked ice, village scout, cache, return portal or citadel altar.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif frost_region.get_node_or_null("FrozenLakeBridge/BridgeWalkableCollision") == null or frost_region.get_node_or_null("FrostveilSnowTerrain") == null or frost_region.get_node_or_null("FrozenVillageHut_01/HutFloorCollision") == null or frost_region.get_node_or_null("BlueglassIceCave/BlueglassCaveFloorCollision") == null or frost_region.get_node_or_null("IceboundCitadel/IceCitadelBackWallCollision") == null or frost_region.wraiths.size() < 2 or frost_region.archers.size() < 1:
\t\tpush_error("Frostveil needs a collision-backed snowfield, frozen bridge, ice cave, ice citadel and distinct frost enemies.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("frostveil_unlocked")) or not bool(instance.get("ember_scar_boss_defeated")) or player.rift_power.highest_unlocked_form < 2:
\t\tpush_error("The Cinder Warden victory did not unlock the next connected world region.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = frost_gate.global_position
\tvar frost_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_frostveil")) or not frost_region.visible or ember_region.visible or ember_atmosphere.region_style != "frost" or player.global_position.distance_to(frost_region.global_position) > 50.0:
\t\tpush_error("The Frostveil gate did not transition from Ember Scar or apply the frozen biome palette.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not frost_region.wraiths[0].activated or not frost_region.archers[0].activated or frost_boss == null:
\t\tpush_error("Frostveil enemy activation or Glacial Sentinel spawning failed on region entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
NEW_FROST = '''\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion
\tvar frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
\tif frost_region == null or frost_gate == null:
\t\tpush_error("Frostveil lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("frostveil_unlocked")) or not bool(instance.get("ember_scar_boss_defeated")) or player.rift_power.highest_unlocked_form < 2:
\t\tpush_error("The Cinder Warden victory did not unlock the next connected world region.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = frost_gate.global_position
\tvar frost_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_frostveil")) or not frost_region.visible or ember_region.visible or ember_atmosphere.region_style != "frost" or player.global_position.distance_to(frost_region.global_position) > 50.0:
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
\tif frost_region.wraiths.size() < 2 or frost_region.archers.is_empty() or not frost_region.wraiths[0].activated or not frost_region.archers[0].activated or frost_boss == null:
\t\tpush_error("Frostveil enemy activation or Glacial Sentinel spawning failed on region entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''

OLD_MIRE = '''\tvar mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D
\tvar mire_gate: Node3D = instance.get_node_or_null("DrownedMireGate") as Node3D
\tif mire_region == null or mire_gate == null or int(mire_region.get("hazard_count")) < 3 or mire_region.get("guide") == null or mire_region.get("boss_altar") == null or mire_region.get("return_portal") == null:
\t\tpush_error("Drowned Mire lacks its gate, bog pools, guide, altar or return portal.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("drowned_mire_unlocked")) or not bool(instance.get("frostveil_boss_defeated")) or player.rift_power.highest_unlocked_form < 3:
\t\tpush_error("The Glacial Sentinel victory did not unlock Drowned Mire.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = mire_gate.global_position
\tvar mire_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_drowned_mire")) or not mire_region.visible or frost_region.visible or ember_atmosphere.region_style != "mire" or player.global_position.distance_to(mire_region.global_position) > 50.0:
\t\tpush_error("Drowned Mire gate did not transition from Frostveil or apply its biome atmosphere.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar mire_boss: Variant = mire_region.get("boss")
'''
NEW_MIRE = '''\tvar mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D
\tvar mire_gate: Node3D = instance.get_node_or_null("DrownedMireGate") as Node3D
\tif mire_region == null or mire_gate == null:
\t\tpush_error("Drowned Mire lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("drowned_mire_unlocked")) or not bool(instance.get("frostveil_boss_defeated")) or player.rift_power.highest_unlocked_form < 3:
\t\tpush_error("The Glacial Sentinel victory did not unlock Drowned Mire.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = mire_gate.global_position
\tvar mire_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_drowned_mire")) or not mire_region.visible or frost_region.visible or ember_atmosphere.region_style != "mire" or player.global_position.distance_to(mire_region.global_position) > 50.0:
\t\tpush_error("Drowned Mire gate did not transition from Frostveil or apply its biome atmosphere.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif int(mire_region.get("hazard_count")) < 3 or mire_region.get("guide") == null or mire_region.get("boss_altar") == null or mire_region.get("return_portal") == null:
\t\tpush_error("Drowned Mire lacks its bog pools, guide, altar or return portal after gate entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar mire_boss: Variant = mire_region.get("boss")
'''

OLD_HOLLOW = '''\tvar hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D
\tvar hollow_gate: Node3D = instance.get_node_or_null("HollowCitadelGate") as Node3D
\tif hollow_region == null or hollow_gate == null or int(hollow_region.get("floating_island_count")) < 3 or int(hollow_region.get("secret_chamber_count")) < 2 or hollow_region.get("guide") == null or hollow_region.get("boss_altar") == null or hollow_region.get("return_portal") == null:
\t\tpush_error("Hollow Citadel lacks its fortress, floating isles, secret chambers, guide, altar or return portal.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("hollow_citadel_unlocked")) or player.rift_power.highest_unlocked_form != 3:
\t\tpush_error("Drowned Warden should unlock Hollow Citadel but keep the final form locked.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = hollow_gate.global_position
\tvar hollow_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_hollow_citadel")) or not hollow_region.visible or mire_region.visible or ember_atmosphere.region_style != "citadel" or player.global_position.distance_to(hollow_region.global_position) > 50.0:
\t\tpush_error("Hollow Citadel gate did not transition from Drowned Mire or apply its rift atmosphere.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
NEW_HOLLOW = '''\tvar hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D
\tvar hollow_gate: Node3D = instance.get_node_or_null("HollowCitadelGate") as Node3D
\tif hollow_region == null or hollow_gate == null:
\t\tpush_error("Hollow Citadel lazy region shell or connected gate is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("hollow_citadel_unlocked")) or player.rift_power.highest_unlocked_form != 3:
\t\tpush_error("Drowned Warden should unlock Hollow Citadel but keep the final form locked.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = hollow_gate.global_position
\tvar hollow_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_hollow_citadel")) or not hollow_region.visible or mire_region.visible or ember_atmosphere.region_style != "citadel" or player.global_position.distance_to(hollow_region.global_position) > 50.0:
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

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} block; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    source = SMOKE.read_text(encoding="utf-8")
    source = replace_once(source, OLD_FROST, NEW_FROST, "Frostveil lazy-entry smoke")
    source = replace_once(source, OLD_MIRE, NEW_MIRE, "Drowned Mire lazy-entry smoke")
    source = replace_once(source, OLD_HOLLOW, NEW_HOLLOW, "Hollow Citadel lazy-entry smoke")
    SMOKE.write_text(source, encoding="utf-8")
    verify = SMOKE.read_text(encoding="utf-8")
    for marker in (
        'var frost_boss: Variant = frost_region.get("boss")',
        'if frost_region.ice_hazard_count < 2',
        'if int(mire_region.get("hazard_count")) < 3',
        'if int(hollow_region.get("floating_island_count")) < 3',
    ):
        if marker not in verify:
            raise SystemExit(f"Missing post-entry assertion: {marker}")
    print("ALL_LAZY_REGION_SMOKE_ASSERTIONS_RUN_AFTER_GATE_ENTRY")


if __name__ == "__main__":
    main()

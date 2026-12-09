"""Regression checks for the Verdant Hamlet and Ancient Root Vault vertical-slice expansion."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VerdantHamletDungeonTests(unittest.TestCase):
    def test_village_npcs_are_original_localized_world_interactables(self):
        npc = (ROOT / "scripts/world/verdant_village_npc.gd").read_text(encoding="utf-8")
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        self.assertIn("class_name VerdantVillageNPC", npc)
        self.assertIn('add_to_group("world_interactables")', npc)
        self.assertIn('nameplate.text = display_name', npc)
        self.assertIn('"npc_hamlet_elder": "حارسة القرية نارا"', locale)
        self.assertIn('"npc_hamlet_smith": "Bram the Smith"', locale)

    def test_hamlet_has_walkable_buildings_well_forge_and_lanterns(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn("func _build_verdant_hamlet() -> void:", world)
        for name in ("HamletHouse_01", "HamletHouse_02", "HamletHouse_03", "HamletHouse_04"):
            self.assertIn(name, world)
        self.assertIn('well.name = "HamletStoneWell"', world)
        self.assertIn('forge.name = "HamletBlacksmithForge"', world)
        self.assertIn("_spawn_hamlet_lantern", world)

    def test_root_vault_is_a_real_3d_room_with_combat_and_portals(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        progression = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        hud = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        self.assertIn('"root_sigil"]', progression)
        self.assertIn('items.get("root_sigil", 0)', hud)
        self.assertIn('"root_sigil": "ختم الجذر القديم"', locale)
        self.assertIn('"root_sigil": "Ancient Root Sigil"', locale)
        self.assertIn('room.name = "AncientRootVault"', world)
        self.assertIn('structure.name = "RootVaultArchitecture"', world)
        self.assertIn('"RootVaultEntrance"', world)
        self.assertIn('"RootVaultExit"', world)
        self.assertIn('"root_dungeon_enemies"', world)
        self.assertIn('load("res://scenes/world/rift_stalker.tscn")', world)
        self.assertIn('load("res://scenes/world/thorn_archer.tscn")', world)

    def test_nara_quest_and_bram_reward_are_one_time_and_persistent(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn('root_dungeon_quest_state = "active"', world)
        self.assertIn('root_dungeon_quest_state = "relic_found"', world)
        self.assertIn('root_dungeon_quest_state = "completed"', world)
        self.assertIn('remove_item("root_sigil", 1)', world)
        self.assertIn('grant_progression_reward(120, {"rift_shard": 4, "verdant_essence": 5})', world)
        self.assertIn('"root_dungeon_return_position": root_dungeon_return_position', world)
        self.assertIn('"smith_supply_claimed": smith_supply_claimed', world)

    def test_godot_smoke_test_covers_full_village_dungeon_quest_loop(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn("VERDANT_HAMLET_DUNGEON_SMOKE_OK", smoke)
        self.assertIn('get_node_or_null("ElderNara")', smoke)
        self.assertIn('get_node_or_null("SmithBram")', smoke)
        self.assertIn('get_node_or_null("RootVaultRelicChest")', smoke)
        self.assertIn('root_quest_data.get("root_dungeon_quest", "")', smoke)
        self.assertIn("treasure_chests.size() != 3", smoke)


if __name__ == "__main__":
    unittest.main()
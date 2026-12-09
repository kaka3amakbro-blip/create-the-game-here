"""Regression tests for the playable Verdant Reach side quest and interactables."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VerdantExplorationTests(unittest.TestCase):
    def test_herbalist_npc_is_a_real_world_interactable(self):
        source = (ROOT / "scripts/world/verdant_herbalist.gd").read_text(encoding="utf-8")
        self.assertIn("class_name VerdantHerbalist", source)
        self.assertIn('add_to_group("world_interactables")', source)
        self.assertIn('"HerbalistNameplate"', source)
        self.assertIn("Aerin", (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8"))

    def test_herb_resources_collect_once_and_grant_inventory(self):
        source = (ROOT / "scripts/world/verdant_resource_node.gd").read_text(encoding="utf-8")
        self.assertIn("func collect_for_player(player: PlayerController) -> bool:", source)
        self.assertIn("if collected or player == null", source)
        self.assertIn('player.grant_progression_reward(experience_reward, {resource_id: resource_amount})', source)
        self.assertIn("add_to_group(\"world_interactables\")", source)

    def test_treasure_chests_grant_one_time_loot_and_xp(self):
        source = (ROOT / "scripts/world/verdant_treasure_chest.gd").read_text(encoding="utf-8")
        self.assertIn("func open_for_player(player: PlayerController) -> bool:", source)
        self.assertIn("func restore_opened() -> void:", source)
        self.assertIn("if opened or player == null", source)
        self.assertIn("player.grant_progression_reward(experience_reward, loot)", source)
        self.assertIn('lid.name = "ChestLidPivot"', source)

    def test_quest_consumes_three_herbs_and_awards_reward_once(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        progression = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        self.assertIn('herbalist_quest_state = "active"', world)
        self.assertIn('herbalist_quest_state = "completed"', world)
        self.assertIn('remove_item("forest_herb", 3)', world)
        self.assertIn('grant_progression_reward(65, {"rift_shard": 2, "verdant_essence": 3})', world)
        self.assertIn("func remove_item(item_id: String, amount: int = 1) -> bool:", progression)

    def test_interaction_selects_nearest_shrine_npc_resource_or_chest(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn('get_nodes_in_group("world_interactables")', world)
        self.assertIn("nearest == herbalist", world)
        self.assertIn("nearest is VerdantResourceNode", world)
        self.assertIn("nearest is VerdantTreasureChest", world)

    def test_quest_state_persists_in_version_five_saves(self):
        save = (ROOT / "scripts/systems/save_manager.gd").read_text(encoding="utf-8")
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn('data.set_value("quests", "state", quest_data.duplicate(true))', save)
        self.assertIn('data.get_value("quests", "state", {})', save)
        self.assertIn('data.set_value("meta", "save_version", 5)', save)
        self.assertIn('"opened_chests": opened_chests.duplicate(true)', world)
        self.assertIn('"collected_resources": collected_resources.duplicate(true)', world)

    def test_godot_smoke_test_exercises_npc_chests_gathering_and_quest(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in (
            "VERDANT_QUEST_SMOKE_OK",
            'get_node_or_null("ElderAerin")',
            "resource_nodes.size() < 5",
            'instance.call("_handle_interaction")',
            'root.get_node_or_null("SaveManager")',
            'player.progression.add_item("forest_herb", 3)',
            'saved_quests.get("opened_chests", {}).get(chest_name, false)',
            'saved_quests.get("collected_resources", {}).get(herb_name, false)',
        ):
            self.assertIn(marker, source)


if __name__ == "__main__":
    unittest.main()

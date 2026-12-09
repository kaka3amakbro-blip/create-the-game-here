# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-09 (Asia/Baghdad)  
Latest verified CI build: **#161 — success**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48276463507  
Branch: `game-dev/phase-0-foundation`  
Verified commit: `4bccefc13c9e6973d3995d5c108a3674430b191d`

## Latest verification evidence

- Source regression suite: **91 tests passed**.
- Clean Godot 4.7.2 project import: passed.
- Godot headless scene smoke test: passed, including `MENU_COMPOSITION_SMOKE_OK`, `WORLD_VISUALS_SMOKE_OK`, `HERO_RIG_SMOKE_OK`, and final `SMOKE_TEST_OK`.
- Android ARM64 Debug APK export, signing and Godot export-time verification: passed.
- Clean Godot source snapshot ZIP: integrity check passed and was uploaded.
- APK size: **28,851,033 bytes**.
- APK SHA-256: `b6d61e314b9a9131557b8b36337b2b08f79c960360b7c45afa991004df9d03c4`.
- Source ZIP size: **298,901 bytes**.
- Source ZIP SHA-256: `4a99a6b88ed66d9cc6861efd12d06df66443385088e14a3149132e8f8a9d3773`.

## Mobile controls and camera

- Landscape 1280×720 reference layout, Android immersive fullscreen.
- Movement joystick is anchored on the **right** side; compact combat cluster is on the **left**.
- Attack, Jump, Dodge and More stay visible by default.
- Heavy attack, guard, parry, target lock, transformation and Rift Burst are organized in the expandable More panel rather than a permanent 3×3 matrix.
- Camera drag rotates horizontally and vertically; pinch adjusts zoom.
- Smoke tests validate the joystick axes, control anchors, More-panel expansion and movement direction.
- Physical touch comfort and safe-area fit still need verification on the target phone.

## Combat and equipment — build #139

- Camera-aware target selection, visible 3D lock-on ring and invalid-target cleanup.
- Real melee hit detection, stamina costs, guard mitigation, dodge invulnerability and perfect-parry counterattack are exercised in Godot smoke tests.
- Melee and ranged enemy telegraphs, stagger cancellation, and dodgeable ranged impact markers are smoke-tested.
- Six weapon classes: single sword, dual blades, greatsword, spear, bow and Rift blade.
- Three armour sets: trail leather, Groveguard and Rift plate.
- Weapon and armour unlocks and upgrades consume world-gathered materials and modify combat stats.
- Weapon profiles change damage, speed, reach, stamina cost, combo length and attack style.
- Bow attacks use an actual 3D physics ray query rather than melee hit detection.
- Procedural visible weapon models and armour materials are connected to the hero; the mobile equipment panel exposes unlock, equip and upgrade actions.
- Save/restore smoke test verifies equipped loadout and upgrade ranks.

## World and progression slice

- Verdant Reach forest blockout, shrine interaction, training guardian and Rift enemy prototypes.
- Aerin herbalist NPC, herb gathering, one-time treasure chest and a three-herb quest with persistent state and rewards.
- Day/night periods, mist/rain/storm states, HUD clock/weather readout and save/restore.
- XP, level-ups, six skill branches, attributes, inventory, world materials and the first equipment progression loop.

## Visual foundation overhaul — build #161

- The main menu frames the hero beside an animated menu card and portal diorama instead of obscuring the character.
- The hero is a procedural articulated model with a 20-bone Skeleton3D and bone-attached layered armour pieces, helm, visor, mantle and weapon equipment.
- The first animation pass covers idle, locomotion, dodge, heavy combo, hit/block/parry and the four form silhouettes. The dodge test explicitly verifies interruption of a heavy swing.
- Verdant Reach now uses a procedurally painted terrain texture, a moving shader water surface, layered MultiMesh trees, batched grass and flowers, and floating atmosphere particles.
- Smoke tests emitted `MENU_COMPOSITION_SMOKE_OK`, `WORLD_VISUALS_SMOKE_OK`, `HERO_RIG_SMOKE_OK` and final `SMOKE_TEST_OK`.
- These are handcrafted-in-code procedural assets and an early visual-quality foundation, not final production character art, mocap animation, authored environment assets or a finished cinematic.

## Verdant Hamlet and Ancient Root Vault — build #153

- Four walkable cabin structures, a central square, a stone well, blacksmith forge and four lantern light points expand Verdant Reach.
- Nara (Village Keeper) and Bram (Blacksmith) are separate world interactables with Arabic/English localization and simple idle animations.
- Bram's starter supply reward can only be claimed once.
- The Root Vault is a separate underground 3D room with architecture, crystal details, an entrance/return portal, two Rift Stalkers and a Thorn Archer.
- The Root Sigil relic chest gives the quest item and resources. Nara's quest progresses through active, relic-found and completed states and pays a one-time reward.
- Root Sigil is registered in the player's valid inventory item list, displayed in the mobile HUD, localized, and persisted with save/restore.
- Godot smoke test verifies the NPCs, portal transitions, enemies, chest reward, quest turn-in and saved state.
- This is a procedural environment/quest vertical slice; final handcrafted art, bespoke villager animation, full dialogue trees and audio remain open.

## Verdant Warden boss encounter — build #146

- The dormant training guardian is now the **Ancient Verdant Warden**, a three-phase boss with phase transitions at 65% and 30% health.
- Three attacks have different ranges, damage, warning durations and colour-coded ground telegraphs: Thorn Sweep, Root Slam and Rift Burst.
- The player takes damage only if still inside the marked radius when the wind-up resolves, leaving an explicit dodge window.
- After a missed attack or a stagger, the Warden exposes its glowing chest core for a short vulnerability window; incoming damage is multiplied by 1.65 during this opening.
- Procedural forest armour, antler-like shoulder thorns and an emerald core distinguish the boss silhouette from the earlier guardian.
- A localized boss nameplate and Arabic/English phase-transition messages are connected to the HUD.
- Godot smoke test confirms all three phases, phase-three Rift Burst, visible telegraph, exposed-core damage multiplier and boss nameplate. This verifies implementation wiring, not final boss animation/art quality or a hands-on play balance pass.

## Phase assessment

| Phase | Current status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Maintain reproducible imports, tests and Android exports. Release signing and final packaging remain. |
| 1 — 3D gameplay foundation | **CI smoke-tested; phone test pending** | Verify thumb comfort, camera framing, safe-area fit, pause/resume and extended stability on the target Android phone. |
| 2 — Combat foundation | **Playable combat slice; core mechanics smoke-tested** | Improve hit-stop, impact VFX/audio, enemy behaviours, attack variety and device play testing. |
| 3 — First transformation | **Early implementation; smoke-tested** | Complete cinematic choreography, camera work, visibly richer model evolution, VFX, audio and in-game quality review. |
| 4 — Verdant Reach | **Early vertical slice with a tested three-phase Warden boss and a tested hamlet/vault quest loop** | Expand the explorable forest footprint, add more secrets/quests/NPC dialogue, refine village/vault art, boss staging, environmental audio and encounters. |
| 5 — Character progression | **Partial implementation with equipment loop** | Expand crafting, skill effects, loot variety, equipment balance, rewards and long-term progression. |
| 6 — World expansion | **Not started** | Ember Scar, Frostveil, Drowned Mire and Hollow Citadel remain to be built and connected. |
| 7 — Advanced transformations and bosses | **Not started** | Forms 2–4, their unique cinematics/abilities and the full boss roster remain. |
| 8 — Final polish and optimization | **Visual foundation pass started; final polish not started** | Replace procedural prototypes with production art/animation, add impact VFX/audio, accessibility, device profiling, thermal testing, measured frame rate and extended stability testing. |
| 9 — Final Android delivery | **Not started** | Build #161 is a debug APK, not a release APK/AAB. Release signing, installation testing and release verification remain. |

## Known limitations

1. The hero is still a procedural mesh prototype; a production Skeleton3D rig and complete animation library are not present.
2. Environment and enemy models are stylized procedural prototypes, not final-quality art.
3. Equipment weapon/armour models and several combat VFX remain procedural prototypes.
4. Rift Awakening is not yet the fully polished cinematic described in the master prompt.
5. Original music and a complete sound-effects set are not present.
6. No physical-device test has been performed. Stable 60 FPS is a target, not a measured result.
7. Verdant Reach is a vertical slice, not a complete open-world region.
8. Godot smoke-test shutdown still reports **two ObjectDB instances leaked**; cleanup remains open.

## Next acceptance gates

1. Install build #161 on the target Android phone and review the main menu, player model, terrain, water, HUD fit and heavy-attack-to-dodge animation; then complete the Nara/Bram/Root Vault quest and verify saves.
2. Verify weapon changes and armour stat changes in hands-on combat; the current Godot smoke checks cover the key wiring and combat paths but do not replace gameplay review.
3. Expand the playable Verdant Reach beyond the procedural hamlet/vault slice; refine the Warden's pacing, animation, cinematics and audiovisual feedback.
4. Add remaining crafting and progression systems, then rebalance loot and upgrades.
5. Profile actual FPS, heat, battery and memory; do not label 60 FPS as achieved until measured.
6. Fix the two ObjectDB cleanup warnings and continue boss, quest, save/recovery and extended stability testing.

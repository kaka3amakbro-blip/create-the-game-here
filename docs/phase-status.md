# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-09 (Asia/Baghdad)  
Latest successful CI build: **#197**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48290536503  
Branch: `game-dev/phase-0-foundation`  
Verified commit: `0ff849bd7e430473e28a1dd80542013dd1138c1f`

## Build #197 — verification evidence

- Python source regression suite: **118 tests passed**.
- Clean Godot 4.7.2 import: passed with no import errors.
- Godot headless gameplay smoke test: passed; final marker `SMOKE_TEST_OK`.
- Landscape/3D menu and articulated hero: passed.
- Verdant Reach expansion: traversable river bridge, Whispering Grove, animated Riftfall Cascade, Canopy Watchtower and three persistent discovery rewards: passed.
- Ancient Verdant Warden: three phases, telegraphed attacks and exposed-core damage window: passed.
- Combat: lock-on, melee, ranged bow, guard, dodge, parry, damage labels, sparks, impact ring, seven synthesized sound profiles, camera shake and hit-stop: passed.
- Progression: XP carry-over, levels, six skill branches, attributes, inventory, equipment unlocks/upgrades and save/restore: passed.
- Verdant Hamlet, Nara/Bram, Ancient Root Vault, relic quest, reward and save/restore: passed.
- Day/night clock and mist/rain/storm states: passed.
- Four transformation forms: distinct articulated charge/recovery poses, different timing, time dilation, camera zoom/orbit and sound/particle profiles: passed.
- Ember Scar connected region: gate from Verdant Reach, volcanic collision terrain, separate lava hazards, traversable safe bridge, cave, Ashen Fire Temple, two fire enemies and temple-triggered boss: passed.
- Cinder Warden encounter: boss defeat, one-time Ember Core/fragment reward, persistent victory state and second-form unlock: passed.
- Android ARM64 Debug APK export and artifact upload: passed.

### Android artifact

- APK: **28,925,835 bytes** (about 28.9 MB).
- SHA-256: `83d1b833d2c50be74535c1e2042a9de299d055625e4072dce07464345d78e5f2`.
- Source ZIP: **366,488 bytes**.
- Source ZIP SHA-256: `a4f884f638b6fca5e1c90caa4568708f9b76c8ec8932edfcca3e4d24588663c6`.
- This is a **debug APK**, not a production-signed release package.

## Controls and camera

- Landscape 1280×720 reference layout and immersive Android fullscreen.
- Movement joystick is on the **right**; compact combat cluster is on the **left**.
- Attack, Jump, Dodge and More remain available by default.
- Heavy attack, guard, parry, target lock, transformation and Rift Burst are grouped in the expandable More panel.
- Camera drag rotates horizontally/vertically; pinch adjusts zoom.
- Control anchors, joystick axes and movement direction are smoke-tested.
- Thumb comfort, safe-area fit, resume behaviour and long-session stability still need hands-on testing on the target phone.

## Current implemented gameplay slice

### Combat and equipment

- Camera-aware target selection with a visible 3D lock-on ring.
- Melee hit detection, stamina, guard mitigation, dodge invulnerability, perfect-parry counter and telegraphed melee/ranged enemy attacks.
- Six weapon classes: sword, dual blades, greatsword, spear, bow and Rift blade.
- Three armour sets with unlocks, stat changes and upgrade ranks.
- Weapon and armour upgrades consume gathered materials.
- Bow attacks use a real 3D physics ray query.
- Procedural weapon/armour appearance is connected to the equipped loadout; the loadout persists in saves.
- Hit feedback includes floating applied-damage numbers, mobile-capped GPU sparks, an expanding emissive ring, synthesized combat sounds, camera shake and guarded micro hit-stop.

### Verdant Reach, Hamlet and Root Vault

- The forest region now has a traversable river bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower and three one-time discoveries.
- Day/night periods, clock, mist, rain/storm states and save/restore are connected.
- Aerin the herbalist, herb gathering, one-time treasure and a three-herb quest are implemented.
- Verdant Hamlet has four walkable procedural houses, a central square, well, forge and lanterns.
- Nara (Village Keeper) and Bram (Blacksmith) are interactable localized villagers; Bram's supplies are one-time.
- Ancient Root Vault is a separate underground room with entry/return portals, two Rift Stalkers, a Thorn Archer and the Root Sigil relic chest.
- Nara's Root Sigil quest has active/relic-found/completed states and a one-time reward.
- Discovery flags, quest state, chest, materials and equipment are persisted.

### Ember Scar — connected volcanic region

- A route gate connects Verdant Reach to Ember Scar and returns the player to the forest.
- Volcanic basalt terrain, a collision-backed raised causeway, two separate lava hazard zones and a traversable Molten River Bridge create the traversal loop.
- Cinder Cave and the Ashen Fire Temple provide distinct landmarks and the boss arena.
- Two Ember Wisp enemies populate the route; entering the temple activates the Cinder Warden encounter.
- Defeating Cinder Warden awards a one-time Ember Core and fragments, persists the victory state and unlocks transformation form two.
- Godot emits `EMBER_SCAR_SMOKE_OK` and `EMBER_BOSS_REWARD_SMOKE_OK`, then the connected-world final `SMOKE_TEST_OK`.
- This is the first connected volcanic vertical slice, not a finished full region; authored assets, wider routes, quests and more encounters remain.

### Progression

- XP, levels, carry-over, skill/attribute points and save/restore are connected.
- Six skill branches: Combat Flow, Weapon Edge, Rift Resonance, Awakening Surge, Iron Guard and Swift Step.
- Four attributes: Might, Vitality, Agility and Focus.
- Inventory contains world materials and quest relics; the mobile HUD exposes skill, attribute, equipment and inventory interactions.

### Hero and transformation cinematics

- Procedural articulated hero prototype with a 20-bone Skeleton3D, bone-attached armour, helm/visor/mantle and weapon models.
- Initial animation pass includes idle, locomotion, dodge, heavy combo, hit/block/parry and four transformation silhouettes.
- Each transformation now has a distinct charge pose and finish pose with different timing, time dilation, camera zoom/orbit and synthesized sound/particle profile.
- This is a stronger first cinematic pass, not final handcrafted character art, mocap animation or a finished narrative cinematic.

## Phase assessment

| Phase | Status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Keep builds reproducible; production signing/package remains. |
| 1 — 3D gameplay foundation | **CI smoke-tested; phone test pending** | Verify thumb comfort, safe areas, pause/resume, thermals and extended play on the target Android device. |
| 2 — Combat foundation | **Playable combat slice; core paths smoke-tested** | Improve enemy variety/AI, hit feel, sound/VFX quality and device balance. |
| 3 — First transformation | **Four distinct form cinematics smoke-tested** | Review on-device presentation; refine model evolution, choreography, ability differences, story staging and authored audio/VFX. |
| 4 — Verdant Reach | **Expanded vertical slice with Warden boss and Hamlet/Vault quest loop; connected to Ember Scar** | Enlarge the forest footprint; add secrets, quests, NPC dialogue, more enemies and finished environment art/audio. |
| 5 — Character progression | **Core progression/equipment loop implemented** | Expand crafting, loot variety, skill effects, long-term balance and content rewards. |
| 6 — World expansion | **First connected region Ember Scar implemented and smoke-tested** | Frostveil, Drowned Mire and Hollow Citadel still need to be built and connected; Ember Scar needs more quests, routes and art polish. |
| 7 — Advanced transformations and bosses | **Partial foundation only** | Unique combat abilities for each form, later transformation evolution and remaining boss roster/cinematics remain. |
| 8 — Final polish and optimization | **Foundation pass started; production polish not done** | Replace procedural prototypes with production assets, accessibility, measured performance, thermal/memory profiling and stability passes. |
| 9 — Final Android delivery | **Debug APK builds are reproducible; release delivery not started** | Build #197 is debug-signed, not a release-signed APK/AAB; release QA and distribution remain. |

## Known limitations

1. The hero, equipment, villagers, environments and many effects remain procedural prototypes rather than final production art.
2. Verdant Reach and Ember Scar are connected vertical slices, not a complete open world; Frostveil, Drowned Mire and Hollow Citadel remain unbuilt.
3. The four transformations have distinct cinematic motion profiles, but their complete separate ability trees/combat identities are not finished.
4. A full authored soundtrack, complete recorded voice/audio set, bespoke NPC dialogue trees and cinematic narrative sequences remain incomplete.
5. No physical-device test has been performed. Stable 60 FPS is a target, **not a measured result**.
6. Godot headless smoke-test shutdown still reports **two ObjectDB instances leaked**; cleanup remains open.
7. This build has not been certified for Play Store release or production signing.

## Next acceptance gates

1. Install build #197 on the target Android phone; inspect controls, camera, menus, combat feel, all four transformations, Ember hazards and boss pacing, and safe-area fit.
2. Test the full Verdant Reach → Hamlet → Root Vault quest and verify save/reload on the phone.
3. Profile FPS, heat, battery and memory on the actual device; do not claim 60 FPS until measured.
4. Build Frostveil as the next connected playable slice with its own traversal identity, enemies, quest and boss; then continue with Drowned Mire and Hollow Citadel.
5. Continue production art/audio, ability differentiation, cleanup of the two ObjectDB leaks and release QA.

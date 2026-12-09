# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-09 (Asia/Baghdad)  
Latest successful CI build: **#191**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48286040126  
Branch: `game-dev/phase-0-foundation`  
Verified commit: `e00ddf3ae1c0432290a1b0083011b8b3b2d51dea`

## Build #191 — verification evidence

- Python source regression suite: **113 tests passed**.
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
- Android ARM64 Debug APK export and artifact upload: passed.

### Android artifact

- APK: **28,892,546 bytes** (about 28.9 MB).
- SHA-256: `ccdd53750de95853badd86d580f912a0afdac79f58b4aa98e5c8455c99d8cfd5`.
- Source ZIP: **352,828 bytes**.
- Source ZIP SHA-256: `c9cbf5f30f5a76cb65b88d27e60402d656524124a398c672223a99ef74eaf540`.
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
| 4 — Verdant Reach | **Expanded vertical slice with Warden boss and Hamlet/Vault quest loop** | Enlarge the forest footprint; add secrets, quests, NPC dialogue, more enemies and finished environment art/audio. |
| 5 — Character progression | **Core progression/equipment loop implemented** | Expand crafting, loot variety, skill effects, long-term balance and content rewards. |
| 6 — World expansion | **Not started** | Ember Scar, Frostveil, Drowned Mire and Hollow Citadel still need to be built and connected. |
| 7 — Advanced transformations and bosses | **Partial foundation only** | Unique combat abilities for each form, later transformation evolution and remaining boss roster/cinematics remain. |
| 8 — Final polish and optimization | **Foundation pass started; production polish not done** | Replace procedural prototypes with production assets, accessibility, measured performance, thermal/memory profiling and stability passes. |
| 9 — Final Android delivery | **Not started** | Build #191 is debug-signed, not a release-signed APK/AAB; release QA and distribution remain. |

## Known limitations

1. The hero, equipment, villagers, environments and many effects remain procedural prototypes rather than final production art.
2. Verdant Reach is one expanded vertical slice, not a complete open world; the other four regions remain unbuilt.
3. The four transformations have distinct cinematic motion profiles, but their complete separate ability trees/combat identities are not finished.
4. A full authored soundtrack, complete recorded voice/audio set, bespoke NPC dialogue trees and cinematic narrative sequences remain incomplete.
5. No physical-device test has been performed. Stable 60 FPS is a target, **not a measured result**.
6. Godot headless smoke-test shutdown still reports **two ObjectDB instances leaked**; cleanup remains open.
7. This build has not been certified for Play Store release or production signing.

## Next acceptance gates

1. Install build #191 on the target Android phone; inspect controls, camera, menus, combat feel, all four transformations and safe-area fit.
2. Test the full Verdant Reach → Hamlet → Root Vault quest and verify save/reload on the phone.
3. Profile FPS, heat, battery and memory on the actual device; do not claim 60 FPS until measured.
4. Expand the next world region (Ember Scar) as a connected playable slice, then add its enemies, quest and boss rather than declaring the whole world complete.
5. Continue production art/audio, ability differentiation, cleanup of the two ObjectDB leaks and release QA.

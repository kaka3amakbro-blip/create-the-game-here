# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-08  
Latest verified CI build: **#25 — success**  
Branch: `game-dev/phase-0-foundation`

## Latest verification evidence

- Source structure/regression suite: **24 tests passed**.
- Clean Godot 4.7.2 import: passed.
- Godot headless smoke test: passed.
- Android ARM64 Debug APK export: passed.
- GitHub artifact upload: passed (artifact `echoes-of-the-rift-android-arm64-25`, approximately 28.4 MB compressed).
- Landscape presentation: configured at 1280×720, locked to landscape, `canvas_items` stretch with `expand` aspect, immersive Android fullscreen, and global GUI theme scale 1.35.

The smoke test reports successful initialization of the 3D menu, Verdant Reach, player, guardian, Rift Stalkers, Thorn Archer, Rift Bolt, touch HUD, combo combat, cinematic Rift Awakening and Rift Burst. It also exercises selected transformation skip/progression paths. Two ObjectDB instances are reported as leaked during headless test shutdown; this is a cleanup warning, not a failed smoke test, and should be investigated before release.

## Phase assessment

| Phase | Current status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Keep source reconstruction, import, tests and Android export green. Final release signing and packaging remain. |
| 1 — 3D gameplay foundation | **CI smoke-tested; device test pending** | Verify touch movement, camera collision, safe-area behavior, orientation and long-session stability on the Realme X2 Pro. |
| 2 — Combat foundation | **Early playable combat slice** | More weapon classes, enemy behaviors, air attacks, hit-stop, polished hitboxes/animations/VFX and actual play testing are still required. |
| 3 — First transformation | **Early implementation; smoke-tested** | The first Rift Awakening and Rift Burst code paths instantiate and selected skip/progression checks pass. Final animation choreography, camera work, VFX, audio and in-game quality review remain. |
| 4 — Verdant Reach | **Early vertical-slice blockout** | More NPCs, village, caves, chests, secrets, weather, environmental audio and a fully designed boss/quest chain remain. |
| 5 — Character progression | **Partial groundwork** | XP, health/stamina, saving and first transformation unlock groundwork exist. Skill trees, inventory, equipment, crafting/resources and upgrades remain. |
| 6 — World expansion | **Not started** | Ember Scar, Frostveil, Drowned Mire and Hollow Citadel remain to be built and connected. |
| 7 — Advanced transformations and bosses | **Not started** | Forms 2–4, their unique cinematics/abilities and the full boss roster remain. |
| 8 — Final polish and optimization | **Not started** | Final art/animation/audio, accessibility, device profiling, thermal testing, measured frame rate and extended stability testing remain. |
| 9 — Final Android delivery | **Not started** | Build #25 is a debug artifact, not a release APK/AAB. Final signing, installation testing and release verification remain. |

## Mobile presentation

- Android orientation: landscape.
- Immersive fullscreen: enabled.
- Reference viewport: 1280×720.
- Stretch: `canvas_items`, aspect `expand`.
- Default GUI theme scale: 1.35.

These settings are verified in the CI source/config checks and the APK export. Visual readability, aspect-ratio behavior and touch reachability still need confirmation on the physical phone.

## Known limitations

1. The hero is still assembled from procedural mesh parts; a production Skeleton3D rig and complete animation library are not present.
2. Environment and enemy models are stylized procedural prototypes, not final-quality art.
3. The first transformation is not yet the fully polished cinematic required by the master prompt.
4. Original music and a complete sound-effects set are not present.
5. No physical-device test has been performed. Stable 60 FPS is a target, not a measured result.
6. Verdant Reach is a vertical slice, not a complete open-world region.

## Next acceptance gates

1. Install and inspect build #25 on the Realme X2 Pro: landscape orientation, immersive fullscreen, HUD readability, button reachability and pause/resume.
2. Profile actual FPS, heat, battery and memory use; do not label 60 FPS as achieved until measured.
3. Strengthen gameplay tests for combo hit registration, dodge windows, guard/perfect parry, lock-on, enemy AI/projectiles and save recovery.
4. Finish and visually review the first transformation cinematic and Rift Burst before expanding to forms 2–4.
5. Complete Verdant Reach's quest/NPC/exploration content before moving to the next region.

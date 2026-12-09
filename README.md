# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 Android action-RPG in active development on `game-dev/phase-0-foundation`.

## Latest successful build — #197

[Open the successful GitHub Actions run](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48290536503).

- 118 source regression tests passed.
- Clean Godot 4.7.2 import and full headless gameplay smoke test passed, ending with `SMOKE_TEST_OK`.
- Android ARM64 Debug APK export, signing check and artifact upload passed.
- APK size: **28,925,835 bytes**.
- APK SHA-256: `83d1b833d2c50be74535c1e2042a9de299d055625e4072dce07464345d78e5f2`.
- Source ZIP SHA-256: `a4f884f638b6fca5e1c90caa4568708f9b76c8ec8932edfcca3e4d24588663c6`.

Automated smoke tests validate the listed game systems and scene wiring. They do not replace installing and playing on the target Android phone. Stable 60 FPS, heat, battery and long-session memory use are not measured. Godot still reports two ObjectDB instances leaked at headless shutdown.

## Implemented gameplay slice

- Genuine 3D third-person player, follow camera, free look and pinch zoom.
- Landscape Android HUD, right-side movement joystick, left-side combat cluster and expandable More panel.
- Camera-aware target lock-on, melee/ranged enemies, telegraphs, guard, dodge invulnerability and parry counter.
- Six weapon classes, three armour sets, unlocks/upgrades and persistent equipment; bow uses a real 3D ray query.
- Floating damage numbers, mobile-capped sparks, emissive impact ring, seven synthesized combat sounds, camera shake and guarded hit-stop.
- Verdant Reach bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower and three persistent discovery rewards.
- Ember Scar is connected through a gate from Verdant Reach, with volcanic collision terrain, separate lava hazards, a safe raised bridge, Cinder Cave, Ashen Fire Temple and two Ember Wisps.
- The Cinder Warden is triggered by the fire temple; defeating it gives a one-time Ember Core/fragment reward, stores the victory and unlocks transformation form two.
- Three-phase Ancient Verdant Warden boss with attack telegraphs and exposed-core damage window.
- Day/night cycle, mist/rain/storm states and persisted clock/weather.
- Aerin herbalist, gathering, treasure and herb quest.
- Verdant Hamlet with four walkable procedural houses, well, forge, Nara and Bram; Ancient Root Vault with enemies, portal, Root Sigil chest and Nara's quest.
- XP, level-ups, six skill branches, four attributes, inventory, materials, loot, save/restore and mobile progression UI.
- Procedural articulated hero prototype with 20-bone Skeleton3D, bone-attached armour and first animation pass.
- Four transformation forms with distinct charge/recovery poses, timing, time dilation, zoom/orbit and audio/particle profiles; these are initial cinematic prototypes, not final authored cinematics.

## Controls and platform

- Android landscape fullscreen; Android ARM64 debug export is automated through GitHub Actions.
- Right joystick for movement; left-side combat controls; expandable panel for advanced actions.
- Target phone touch comfort, safe-area layout, pause/resume and extended stability still need hands-on testing.

## Roadmap status

- Phase 0 foundation: CI accepted.
- Phase 1 third-person foundation: smoke-tested, device test pending.
- Phase 2 combat: core slice implemented and smoke-tested.
- Phase 3 transformations: four distinct first-pass cinematics smoke-tested; unique abilities and final cinematic polish remain.
- Phase 4 Verdant Reach: expanded vertical slice, Hamlet/Vault quest loop and Verdant Warden smoke-tested; connected to Ember Scar, while the forest itself remains incomplete.
- Phase 6 world expansion: first connected volcanic Ember Scar slice smoke-tested, including Cinder Warden reward and second-form unlock; Frostveil, Drowned Mire and Hollow Citadel remain unbuilt.
- Phase 5 progression: core XP/skills/attributes/equipment implemented; more crafting/content/balance remain.
- Phase 7 advanced forms and remaining bosses: not complete.
- Phase 8 final art, audio, optimization and QA: not complete.
- Phase 9 production release signing and distribution: not started.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. GitHub Actions reconstructs the source, applies the tracked patches, downloads the pinned Godot engine and export templates, runs Python/Godot tests, exports an Android ARM64 Debug APK and uploads diagnostics plus a source snapshot.

## Honest status

This is a growing playable foundation and several tested vertical slices, **not the complete open-world game described in the master prompt**. Frostveil, Drowned Mire and Hollow Citadel, the full quest roster, remaining boss encounters, complete form-specific combat abilities, production art/animation, full soundtrack/voice set, measured 60 FPS certification, on-device QA and release-signed APK/AAB remain incomplete.
# ECHOES OF THE RIFT — Verified development status

Updated: 9 December 2026 (Asia/Baghdad)
Latest successful CI build: **#234**
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48311773278
Branch: game-dev/quality-overhaul
Verified commit: 607d6011c8db261015aa95fc38fc15afd45f0e04

## Build #234 — verification evidence

- Python source regression suite: **125 tests passed**.
- Quality asset pipeline tests: **3 tests passed**.
- Production nature pipeline tests: **4 tests passed**.
- Clean Godot 4.7.2 import: passed.
- All 18 original Quaternius Standard glTF models imported with renderable mesh surfaces.
- Production hero asset probe: 3 mesh nodes, one skinned humanoid skeleton, 65 bones; animation library shares the same 65-bone hierarchy and supplies 43 clips.
- Production hero runtime smoke: passed; actual skeleton animation changes during Idle/Sprint, light/heavy combo states, dodge, hit reaction, jump/land and transformation states. Dual-blade weapon mounts were verified on both hand bones.
- Production nature runtime smoke: passed; 70 spatial MultiMesh batches, 575 instances across 18 unique assets, 127 tree placements, 42 rock placements and 169 collision shapes. Procedural tree/rock fallback count: **0**.
- Existing landscape, world, combat, progression, equipment, quests, save/restore, boss and transformation gameplay smoke: passed, ending in SMOKE_TEST_OK.
- Android ARM64 Debug APK export, signing verification and artifact upload: passed.

### Android artifact

- GitHub Actions artifact: echoes-of-the-rift-android-arm64-234.
- Artifact ID: 16291440761.
- Artifact archive size: 114,330,411 bytes (this is the combined artifact archive, not the APK size).
- Artifact archive SHA-256: 897ec8d233ab45d495a183e16863da45e4094e7b1fbae90858c7dca35054a108.
- Download: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48311773278/artifacts/16291440761
- Contains the debug APK, source snapshot and build diagnostics.
- GitHub artifact expiration: 23 December 2026.
- This remains a **debug APK**, not a production-signed release package.

## Quality pipeline and actual content

### Engine

Godot 4.7.2 Stable with the Mobile renderer remains selected. The project has a reproducible Android ARM64 GitHub Actions export pipeline. Switching to another engine without a working phone-only build replacement would add risk without solving the real issue: production content, visual direction, animation and optimization.

### Hero and animation

- Imported Quaternius humanoid model with 65-bone skinned skeleton and 3 mesh nodes.
- Imported animation library contains 43 clips sharing the same 65-bone ordering.
- Runtime animation binding covers Idle, Walk, Jog_Fwd, Sprint, Jump, Jump_Land, Roll, Sword_Attack, Punch_Jab, Punch_Cross, Hit_Chest, Sword_Idle and spell-casting clips.
- Existing weapon/armor/combat-facing API is preserved; the old procedural rig remains a hidden fallback.
- Weapon attachment points are now bone-attached to both hands; chest armour/core detail is attached to the upper torso.
- Four existing transformation silhouettes are parented to the imported hero and pass visibility smoke checks.
- This is a real imported and animated hero foundation, not the final original hero design. Bespoke armor, silhouette customization, retargeted weapon-specific choreography and final form art remain.

### Verdant Reach production nature

- 18 original Quaternius Stylized Nature MegaKit Standard glTF models are fetched from a pinned source commit.
- Original .gltf files, .bin geometry and referenced PNG textures are verified against pinned Git blob hashes.
- CC0 1.0 license text is included and checked.
- Tree, pine, twisted tree, dead tree, bush, flowering bush, fern, flowers, grass clump, mushroom and rock models are loaded as real scenes.
- Repeated meshes are combined into **70 spatially partitioned MultiMesh batches** across the tested forest.
- The smoke test verified **575 instances**, **18 unique assets**, **127 tree placements**, **42 rock placements**, **169 collision shapes**, and **zero procedural tree/rock fallbacks**.
- Existing lightweight instanced ground grass and flower layers are retained for density; they supplement rather than replace the original textured GLB models.
- This first environment-art pass covers Verdant Reach. It does not mean all forests, settlements, regions or interiors have production art.

### Existing tested gameplay slice

- Landscape Android presentation, third-person camera, movement and touch-control foundation.
- Camera-aware lock-on, melee and ranged attacks, enemy telegraphs, guard, dodge invulnerability and parry counter.
- Six weapon classes, armor sets, upgrades, materials, XP, skills, attributes and save/restore.
- Verdant Reach river bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower, Hamlet, NPCs, Root Vault and quest loop.
- Three-phase Ancient Verdant Warden boss with telegraphed attacks and an exposed-core damage window.
- Connected Ember Scar vertical slice with volcanic collision terrain, bridge, cave, temple, fire enemies and Cinder Warden boss reward.
- Day/night, weather states, exploration discoveries, inventory and four first-pass transformation cinematics.

## Controls and platform

- Android landscape fullscreen, ARM64 debug export via GitHub Actions.
- Right-side movement joystick; left-side combat controls with expandable advanced-action panel.
- Camera drag and pinch zoom are connected.
- The target phone's touch comfort, safe areas, pause/resume, installation, visual quality and extended session stability still require hands-on testing.

## Phase assessment

| Phase | Status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Reproducible builds retained; production signing remains. |
| 1 — 3D gameplay foundation | **CI smoke-tested; phone test pending** | Verify touch layout, camera, pause/resume, safe areas, thermals and long-session stability on the actual device. |
| 2 — Combat foundation | **Playable slice; core paths smoke-tested** | Refine timing, animation blending, enemy variety/AI, impact quality and device balance. |
| 3 — Transformations | **Four first-pass forms integrated with imported hero** | Final unique form-specific abilities, bespoke transformation animations, armor evolution, VFX and authored audio remain. |
| 4 — Verdant Reach | **Expanded playable slice with production nature asset pass** | Expand forest footprint, add quests/secrets/NPC dialogue, replace remaining procedural props and complete art/audio. |
| 5 — Character progression | **Core progression/equipment loop implemented** | Expand loot/crafting, skill effects, balance and long-term progression content. |
| 6 — World expansion | **Ember Scar vertical slice connected; 3 regions not complete** | Build Frostveil, Drowned Mire and Hollow Citadel and expand Ember Scar into full regions. |
| 7 — Advanced forms and bosses | **Partial foundation** | Form-specific ability trees, remaining regional bosses, boss choreography and narrative rewards remain. |
| 8 — Final art, polish and optimization | **Production asset pipeline started; not complete** | Bespoke art/audio, combat polish, LOD/visibility tuning, measured FPS/frame time, memory/thermal tests and leak cleanup remain. |
| 9 — Final Android delivery | **Not started** | Production signing, release APK/AAB, on-device QA and distribution remain. |

## Known limitations

1. The imported hero is a licensed base model with added original project details, not the final bespoke hero/armor design.
2. The environment asset integration currently targets Verdant Reach. Other regions and many houses, props, enemies and interiors still use prototypes or are not built.
3. The forest smoke reports **four ObjectDB instances leaked at headless exit**. Cleanup remains open.
4. No physical-device test has been performed by CI. Stable 60 FPS, thermal behavior, battery use and memory use are **not measured**.
5. The four transformations have first-pass form silhouettes/cinematics, not complete unique skill trees or final authored cinematics/audio.
6. Full soundtrack, voice, authored SFX library, narrative cutscenes and full NPC dialogue systems remain incomplete.
7. The build is debug-signed and is not Play Store or production-release certified.

## Next acceptance gates

1. Install Build #234 on the target Android phone and review character proportions, animation feel, forest appearance, controls, combat and transformation presentation.
2. Measure frame time/FPS, RAM, temperature, battery and extended-play stability on the device; tune MultiMesh cell size, shadows and texture budgets from measurements.
3. Replace remaining forest and settlement placeholders with coherent licensed/original environment assets; preserve the spatial batching and collision gates.
4. Add bespoke hero armor and distinct form identities, then improve weapon-specific combo choreography, attack windows and combat feedback.
5. Expand the connected Ember Scar slice and create Frostveil, Drowned Mire and Hollow Citadel only after the current quality gates remain stable.
6. Resolve the four ObjectDB leak warnings, complete release signing and run full device QA before any production-release claim.
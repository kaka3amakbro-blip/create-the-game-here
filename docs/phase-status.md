# ECHOES OF THE RIFT — Verified development status

Updated: 9 December 2026 (Asia/Baghdad)  
Latest successful five-region gameplay validation: **GitHub Actions Build #358**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48393787152  
Active gameplay overhaul: PR #6, branch `game-dev/core-feel-overhaul` (open)  
Validated commit: `b7cd116638610ca936c1bc4f9cb296061e7bb4a1`

## Build #358 — verification evidence

- Python source regression suite: **204 tests passed**.
- Quality asset pipeline: **3 tests passed**.
- Production nature pipeline: **4 tests passed**.
- Godot 4.7.2 clean import: passed.
- Production hero probe and runtime animation/weapon-attachment smoke: passed.
- Production nature asset probe and batching/collision smoke: passed.
- Mobile graphics runtime smoke: supported bilinear render scale, real particle budgets including dynamic emitters, 30/60 FPS cap, and average/P95 frame-time overlay passed.
- Combat audio lifecycle runtime smoke: active WAV playback stopped, streams detached, playback pool and bank cleared.
- No Godot warnings, ObjectDB leak warnings, or leaked-instance lines were present in the Build #358 job log.
- Full five-region gameplay scene smoke: passed; final marker `SMOKE_TEST_OK`.
- All five regions, five regional boss encounters, transformation unlock path, save/restore and fast-travel smoke checks passed.
- Android ARM64 Debug APK export and APK archive integrity check: passed.

### Android artifact

GitHub Actions artifact: `echoes-of-the-rift-android-arm64-256`  
Artifact ID: `16302837447`  
Download: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48340732864/artifacts/16302837447  
Artifact expiry: **23 December 2026**.

- Artifact archive size: **114,573,975 bytes**.
- Artifact archive SHA-256: `2d8ddac759c2c0f24eac74c22e8ae9008f5de0526ac4c5949f307068295d5318`.
- Android APK size: **63,525,271 bytes**.
- APK SHA-256: `8b6b3c3fc865db6d7114e8a037c6149b12edcd1f3caf5805717386ee1042a808`.
- Source ZIP size: **51,706,265 bytes**.
- Source ZIP SHA-256: `012138f14a6afaeb57768ecde874fe4a62f0d55e1176be20c14c1c785a94a997`.

This is a **debug-signed test APK**, not a production-signed release package or Play Store build.

## Gameplay currently implemented and smoke-tested

### Engine and platform
- Godot **4.7.2 Stable**, Mobile renderer.
- Android ARM64 export, landscape fullscreen, Android 11+ target.
- Reproducible cloud build through GitHub Actions.
- Target reference device: Realme X2 Pro / Android 11.
- No physical-device test has been performed by CI.

### Hero, animation and combat
- Imported Quaternius humanoid with skinned **65-bone** skeleton.
- Shared animation library with **43 clips**.
- Runtime checks for locomotion, attacks, dodge, hit reaction, jump/land, dual weapon hand mounts and four transformation silhouettes.
- Camera-aware lock-on, melee/ranged attacks, readable telegraphs, guard, dodge invulnerability, parry counter, impact VFX, synthesized combat audio, true-damage labels, camera shake and guarded hit-stop.
- Weapon-specific combo animation families, unique melee hit widths/knockback profiles and heavy finishers are runtime-smoke-tested.
- Aetherwing Caster is a hovering enemy in the Ancient Root Vault, with animated wings, orbiting crystals, a three-lane projectile volley and a telegraphed dodgeable ground nova; its spawn and combat signals are covered by the live dungeon smoke.
- Six weapon classes, armour sets, upgrades, XP, skills, attributes, inventory and persistent loadout.

### Verdant Reach
- 18 pinned Quaternius Stylized Nature MegaKit Standard glTF assets, CC0 1.0, with binary geometry and texture dependencies hash-verified.
- 70 spatial MultiMesh batches, 575 instances across 18 unique assets, 127 tree placements, 42 rock placements and 169 collision shapes.
- Zero procedural fallback trees/rocks in the production nature smoke.
- River bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower, Hamlet, NPCs, Ancient Root Vault, quests, discoveries and Ancient Verdant Warden boss.

### Ember Scar
- Connected gate, volcanic terrain with collision, separate lava hazards, traversable bridge, cave and Ashen Fire Temple.
- Ember Wisp enemies and multi-phase Cinder Warden boss.
- Boss reward and persistent victory unlock the second transformation and Frostveil.

### Frostveil
- Snowfield and region-specific snow/blizzard weather palette and particle system.
- Mirrorfrost frozen lake, cracked-ice hazard zones and marked safe bridge.
- Whisperpine snow forest with pinned Quaternius nature assets: **22 tree placements and 12 natural detail placements**, snow-tinted materials, snow caps and trunk collision.
- Frozen village, Blueglass Ice Cave and Icebound Citadel.
- Ilara scout quest, Frost Shards/materials, cache and persistent exploration discoveries.
- Frost Wraith and Frost Archer enemies.
- Three-phase Glacial Sentinel boss with ice lance, frost wave and glacial burst telegraphed attacks.
- Boss reward and saved victory unlock transformation form three and Drowned Mire.

### Drowned Mire
- Peat terrain, four toxic bog-pool hazard zones and collision-backed wooden boardwalk paths.
- Blackwater Cypress Fen with **18 production Quaternius tree placements and 9 natural detail placements**, wet-biome materials and trunk collisions.
- Rotwood stilt village, Sunken Reliquary, Drowned Reliquary Ruins and Drowned Warden altar.
- Reina guide NPC and persistent Bog Reed gathering quest; Mire Amber discoveries and Mireheart cache.
- Mire Stalker and Marsh Archer enemies use their correct existing combat base classes.
- Three-phase Drowned Warden with venom spit, brackish wave and undertow attacks.
- Mire Fog and Spore Drift atmosphere with mobile-capped particle system.
- Gate remains locked until Glacial Sentinel is defeated; return portal restores Frostveil position and weather.
- Drowned Warden reward grants Drowned Core and unlocks Hollow Citadel, while keeping the ultimate form locked.

### Hollow Citadel — final region
- Obsidian riftstone ground, processional causeway, large traversable fortress keep, sanctum hall and final open boss arena.
- Three reachable floating rift ruins with collision-backed stairs and supports.
- Two walkable secret chambers, rift obelisks, banners and floating architectural shards.
- Saela the Rift Archivist starts the persistent three-seal quest.
- Western, Eastern and Broken Sky Rift Seals are individually discoverable and saved; final altar remains locked until all three seals and Saela's quest are complete.
- Citadel Guards and Rift Lancers.
- Riftglass Cache, Rift Steel, Void Sigils and Rift Signet rewards.
- Region-specific Rift Storm and Void Ash atmosphere/particles.
- Three-phase Rift Sovereign with telegraphed Rift Cleave, Void Lances and Singularity attacks.
- Defeating Rift Sovereign grants the Rift Signet and unlocks transformation form four.
- Return portal, final boss victory, seal quest and cache/save state are checked by the Godot smoke test.

### Story unlock order
1. Cinder Warden unlocks Frostveil and form two.
2. Glacial Sentinel unlocks Drowned Mire and form three.
3. Drowned Warden unlocks Hollow Citadel; it does **not** unlock form four.
4. Restoring all three Citadel Seals and completing Saela's quest enables the final boss.
5. Rift Sovereign's defeat unlocks ultimate transformation form four.

## Phase assessment

| Phase | Current status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Maintain reproducibility; production signing remains. |
| 1 — 3D gameplay foundation | **Godot smoke-tested; phone test pending** | Physical-device controls, safe areas, pause/resume, installation and extended-session stability. |
| 2 — Combat foundation | **Core playable slice smoke-tested** | More enemy variety, bespoke attack animations, timing, hit feel and balance. |
| 3 — Transformations | **Four first-pass forms and unlock order integrated** | Unique form ability trees, bespoke final animations, armour evolution, VFX/audio and narrative choreography. |
| 4 — Verdant Reach | **Expanded playable slice with production nature assets** | Broader authored interiors, NPC dialogue, quests, secrets, props and audio. |
| 5 — Character progression | **Core progression/equipment loop implemented** | Expand loot/crafting, skill effects, balancing and long-term rewards. |
| 6 — World expansion | **5/5 planned regions connected and smoke-tested** | Expand all five slices into broader authored areas, quests, secrets and settlements. |
| 7 — Advanced forms and bosses | **Four transformation unlocks and five regional boss encounters smoke-tested** | Full form-specific abilities, final choreography, story scenes and boss variety. |
| 8 — Final art, polish and optimization | **Mobile quality controls and audio teardown smoke-tested; not complete** | Bespoke art/audio, LOD/visibility tuning, physical-device frame-time/FPS, memory/thermal profiling and performance tuning. |
| 9 — Final Android delivery | **Debug APK built for testing; release not started** | Physical-device QA, production signing, release APK/AAB and distribution. |

## Known limitations

1. The protagonist is an imported licensed base model with project-specific additions, not the final bespoke hero/armor design.
2. All five regions now have playable slices, but their full open-world scale, authored content density and final art are still incomplete.
3. The six-ObjectDB warning seen in older builds was traced to generated WAV playback resources. Build #358 explicitly stops and detaches combat/transformation audio streams at teardown; the latest Godot log contains no ObjectDB leak or warning lines. Repeat-load/session testing on device is still required.
4. No physical-device test has been performed. The quality menu exposes Performance/Balanced/High presets, a 30/60 FPS cap and an opt-in average/P95 frame-time overlay; stable **60 FPS**, temperature, battery and memory use remain **unmeasured**.
5. The four transformations have first-pass silhouettes/cinematic timing and unlocks, not complete unique ability trees or final authored cinematics/audio.
6. Full soundtrack, voice, authored SFX library, narrative cutscenes and full NPC dialogue breadth remain incomplete.
7. The APK is debug-signed and is not Play Store or production-release certified.

## Next acceptance gates

1. Install Build #358 on the Realme X2 Pro and review installation, Arabic rendering, character model/animations, touch controls, all five regions, combat, bosses and final transformation.
2. Measure frame time/FPS, RAM, temperature, battery and extended-play stability on the actual device; do not claim 60 FPS until measured.
3. Validate the audio teardown fix over repeated region transitions and long sessions on the physical device; add repeated region-load/unload stability coverage.
4. Continue bespoke hero/armor/enemy art, form-specific abilities, final animation choreography, soundtrack/SFX and narrative dialogue.
5. Complete accessibility/balance work, production signing, release APK/AAB configuration and full Android QA.

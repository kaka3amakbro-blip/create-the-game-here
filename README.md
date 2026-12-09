# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person action RPG for Android, developed on `game-dev/quality-overhaul` with Godot 4.7.2 Stable and the Mobile renderer.

## Latest successful validation — Build #358

GitHub Actions run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48393787152  
Active overhaul PR #6: https://github.com/kaka3amakbro-blip/create-the-game-here/pull/6  
Validated commit: `b7cd116638610ca936c1bc4f9cb296061e7bb4a1`

- Python source regression suite: **204 tests passed**.
- Quality asset pipeline: **3 tests passed**.
- Production nature pipeline: **4 tests passed**.
- Godot 4.7.2 clean import: passed.
- Imported 65-bone hero and 43-clip animation library: probe and runtime smoke passed.
- Production nature asset probe and batching/collision smoke: passed.
- Mobile graphics runtime smoke: mobile-supported bilinear scaling, particle budgets, 30/60 FPS cap and average/P95 frame-time overlay passed.
- Weapon-specific combos/finishers and Aetherwing flying enemy were tested in the full Godot scene.
- Combat audio lifecycle test passed: WAV playback stops and streams detach before shutdown.
- No warning/ObjectDB leak lines were present in the latest Godot job log.
- Full five-region gameplay smoke passed with final marker `SMOKE_TEST_OK`.
- Android ARM64 Debug APK export and source ZIP packaging: passed.

### Android test build

GitHub Actions artifact:  
https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48393787152/artifacts/16327719722

Artifact: `echoes-of-the-rift-android-arm64-358`  
Artifact ID: `16327719722`  
Available until **23 December 2026**.

Verified build files:
- APK size: **63,570,870 bytes**.
- APK SHA-256: `96f48074417c77b35b327b1abc762d22afa711982638e366c89513c5c901ebb3`.
- Source ZIP size: **51,819,900 bytes**.
- Source ZIP SHA-256: `3c5d6ede568cdfb82cad6296946d9f2e122cb0e47e2c0e0625a4e4604b3555b9`.
- GitHub artifact archive size: **114,731,389 bytes**.
- Artifact archive SHA-256: `231c5d59ae5cb56d50bcd6f70f678341ccec533a2c96585fcd760088e90527e8`.

The APK is a **debug-signed test build**, not a production-signed release or Play Store package.

## Hero, animation and combat

- Imported Quaternius humanoid model with a skinned **65-bone** skeleton.
- Shared animation library with **43 clips**.
- Runtime checks for locomotion, attacks, dodge, hit reaction, jump/land, dual weapon hand mounts and four transformation silhouettes.
- Camera-aware target lock-on, melee and ranged attacks, telegraphs, guard, dodge invulnerability and parry counter.
- Six weapon classes, armour sets, upgrades, XP, skills, attributes, inventory and persistent equipment.
- Weapon-family combo animations, varied melee sweep/knockback profiles and heavy finishers.
- Flying Aetherwing Caster enemy with orbiting aerial movement, animated wings, multi-lane projectiles and a telegraphed ground nova in the Ancient Root Vault.
- Impact VFX, synthesized combat audio, floating true-damage numbers, camera shake and guarded hit-stop; WAV streams are explicitly released at player teardown.
- Mobile graphics presets (Performance/Balanced/High), real particle-count budgeting, 30/60 FPS cap and optional average/P95 frame-time overlay. The Android Mobile renderer uses its supported bilinear scaling mode; a 60 FPS cap is not a guarantee.

## Five connected regions

All **five planned regions now have connected, smoke-tested gameplay slices**:

1. **Verdant Reach** — forest, bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower, Hamlet, NPCs, Ancient Root Vault, quests, discoveries and Ancient Verdant Warden.
2. **Ember Scar** — volcanic terrain, lava hazards, safe bridge, cave, fire temple, Ember Wisps and Cinder Warden.
3. **Frostveil** — snowfield, Mirrorfrost Lake, safe bridge, snow forest/village, cave, citadel, Ilara's shard quest, Frost Wraiths, Frost Archers and Glacial Sentinel.
4. **Drowned Mire** — peat swamp, toxic bog pools, safe boardwalks, cypress fen, stilt village, Sunken Reliquary, drowned ruins, Reina's Bog Reed quest, Mire Stalkers, Marsh Archers and Drowned Warden.
5. **Hollow Citadel** — obsidian fortress keep, processional causeway, three reachable floating rift islands, two secret chambers, obelisks, Saela's three-seal quest, Citadel Guards, Rift Lancers and the final Rift Sovereign.

Hollow Citadel has its own rift-storm/void-ash atmosphere. The three restored seals reveal the final boss. Rift Sovereign has three phases with Rift Cleave, Void Lances and Singularity attacks; defeating it awards the Rift Signet and unlocks the ultimate fourth transformation form.

### Story and unlock order

- Cinder Warden unlocks Frostveil and transformation form two.
- Glacial Sentinel unlocks Drowned Mire and transformation form three.
- Drowned Warden unlocks Hollow Citadel; it does **not** grant the ultimate transformation.
- Restoring all three Citadel seals enables the final boss.
- Rift Sovereign's defeat unlocks transformation form four.

## Production environment assets

- Verdant Reach uses 18 pinned Quaternius Stylized Nature MegaKit Standard glTF assets under CC0 1.0 with verified geometry, texture dependencies and license.
- Verdant Reach forest smoke: 70 spatial MultiMesh batches, 575 instances, 18 unique assets, 127 trees, 42 rocks and 169 collision shapes; zero procedural tree/rock fallbacks.
- Frostveil snow forest uses the same kit with 22 tree placements and 12 natural detail placements, snow-tinted materials, snow caps and trunk collision.
- Drowned Mire cypress fen uses 18 production tree placements and 9 natural details, with wet-biome material treatment and trunk collisions.

The fifth region adds bespoke procedural architecture and traversal structures; not every prop or environment surface is yet final production art.

## Engine and platform

- Godot **4.7.2 Stable**, Mobile renderer.
- Android ARM64, landscape fullscreen, Android 11+ target.
- Target reference device: Realme X2 Pro / Android 11.
- Repository, tests and cloud APK builds run through GitHub Actions; no desktop development setup is required from the owner.

## Honest status and remaining work

The five-region playable story path and its major bosses/quests are now represented in the source and pass the automated Godot smoke test. This is a major development milestone, **not yet a production-ready or fully polished world-scale release**.

Still required:
- Physical-device installation/play testing on the Realme X2 Pro: touch comfort, safe areas, pause/resume, actual visual presentation, frame time/FPS, temperature, battery and extended sessions.
- Measured frame-time/FPS, RAM, temperature and battery profiling. **60 FPS remains a target, not a measured result.**
- The previous ObjectDB warning from generated audio streams is absent in Build #358 after explicit playback/resource teardown. Repeat-load and long-session testing is still needed.
- More bespoke hero/armor/enemy art, region dressing, authored animation choreography, form-specific ability trees and final transformation cinematics.
- Full soundtrack, authored SFX, voice and broader NPC dialogue/cutscenes.
- Accessibility and final balance/polish.
- Production signing, release APK/AAB configuration and final Android QA.

CI smoke tests do not substitute for playing the APK on the actual phone.

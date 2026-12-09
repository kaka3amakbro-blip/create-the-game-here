# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person action RPG for Android, developed on `game-dev/quality-overhaul` with Godot 4.7.2 Stable and the Mobile renderer.

## Latest successful validation — Build #256

GitHub Actions run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48340732864  
Final-region PR #5 (merged): https://github.com/kaka3amakbro-blip/create-the-game-here/pull/5  
Merge commit: `d4a3dd04c7c5baee455e6e62ef45e9e7301da892`

- Python source regression suite: **150 tests passed**.
- Quality asset pipeline: **3 tests passed**.
- Production nature pipeline: **4 tests passed**.
- Godot 4.7.2 clean import: passed.
- Imported 65-bone hero and 43-clip animation library: probe and runtime smoke passed.
- Production nature asset probe and batching/collision smoke: passed.
- Full five-region gameplay smoke test passed with final marker `SMOKE_TEST_OK`.
- Hollow Citadel gate, floating islands, secret chambers, Saela's seal quest, all three seals, final boss phases, Rift Signet reward, ultimate-form unlock, cache, return and save/restore: passed.
- Android ARM64 Debug APK export and source ZIP packaging: passed.

### Android test build

GitHub Actions artifact:  
https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48340732864/artifacts/16302837447

Artifact: `echoes-of-the-rift-android-arm64-256`  
Artifact ID: `16302837447`  
Available until **23 December 2026**.

Verified local build files:
- APK size: **63,525,271 bytes**.
- APK SHA-256: `8b6b3c3fc865db6d7114e8a037c6149b12edcd1f3caf5805717386ee1042a808`.
- Source ZIP size: **51,706,265 bytes**.
- Source ZIP SHA-256: `012138f14a6afaeb57768ecde874fe4a62f0d55e1176be20c14c1c785a94a997`.
- GitHub artifact archive size: **114,573,975 bytes**.
- Artifact archive SHA-256: `2d8ddac759c2c0f24eac74c22e8ae9008f5de0526ac4c5949f307068295d5318`.

The APK is a **debug-signed test build**, not a production-signed release or Play Store package.

## Hero, animation and combat

- Imported Quaternius humanoid model with a skinned **65-bone** skeleton.
- Shared animation library with **43 clips**.
- Runtime checks for locomotion, attacks, dodge, hit reaction, jump/land, dual weapon hand mounts and four transformation silhouettes.
- Camera-aware target lock-on, melee and ranged attacks, telegraphs, guard, dodge invulnerability and parry counter.
- Six weapon classes, armour sets, upgrades, XP, skills, attributes, inventory and persistent equipment.
- Impact VFX, synthesized combat audio, floating damage numbers, camera shake and guarded hit-stop.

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
- Physical-device installation/play testing on the Realme X2 Pro: touch comfort, safe areas, pause/resume, actual visual presentation and extended sessions.
- Measured frame-time/FPS, RAM, temperature and battery profiling. **60 FPS remains a target, not a measured result.**
- Investigate the **six ObjectDB instances reported as leaked at Godot headless smoke-test shutdown**.
- More bespoke hero/armor/enemy art, region dressing, authored animation choreography, form-specific ability trees and final transformation cinematics.
- Full soundtrack, authored SFX, voice and broader NPC dialogue/cutscenes.
- Accessibility and final balance/polish.
- Production signing, release APK/AAB configuration and final Android QA.

CI smoke tests do not substitute for playing the APK on the actual phone.

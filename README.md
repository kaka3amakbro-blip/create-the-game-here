# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person action RPG for Android, developed on `game-dev/quality-overhaul` with Godot 4.7.2 Stable and the Mobile renderer.

## Latest successful gameplay validation — Build #248

GitHub Actions run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48335606984  
Validated PR: https://github.com/kaka3amakbro-blip/create-the-game-here/pull/4  
Merged into `game-dev/quality-overhaul`: `5e93df3f602a4e913fd2250bfe4014558cfa561c`

- Python source regression suite: **141 tests passed**.
- Quality asset pipeline: **3 tests passed**.
- Production nature pipeline: **4 tests passed**.
- Godot 4.7.2 clean project import: passed.
- Production hero probe and runtime animation/attachment smoke: passed.
- Production nature asset probe and batching/collision smoke: passed.
- Full gameplay scene smoke: passed, ending with `SMOKE_TEST_OK`.
- Drowned Mire gate, quest, hazards, boardwalks, spore weather, boss phases, reward, fourth-form unlock, return and save checks: passed.
- Android ARM64 Debug APK export, package integrity checks and artifact upload: passed.

### Android test build

GitHub Actions artifact (APK + source snapshot + diagnostics):  
https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48335606984/artifacts/16301570366

Artifact expiry: **23 December 2026**.

- APK size: **63,479,509 bytes**.
- APK SHA-256: `e2d6f99cbb59baf1f81856049a9affaba733d11df2af0a304e8a79002de0892e`.
- Source ZIP size: **51,666,747 bytes**.
- Source ZIP SHA-256: `c62481939025885e49dfb1b8186b1bcc980302926c436eafc41fc581929e01f7`.
- Artifact archive size: **114,494,091 bytes**.
- Artifact archive SHA-256: `2e50e3eeb84b4c81714f656f38fa238d6b894625399be91d02bf3f8e14e56293`.

This is a **debug-signed test APK**, not a production-signed release or Play Store build.

## Verified gameplay and quality

### Hero and animation
- Imported Quaternius humanoid model with a skinned 65-bone skeleton.
- Imported animation library with 43 clips sharing the humanoid rig.
- Runtime checks for locomotion, attacks, dodge, hit reaction, jump/land and transformation silhouettes.
- Weapon attachments to both hand bones.

### Environment art
- Verdant Reach uses 18 pinned Quaternius Stylized Nature MegaKit Standard glTF assets under CC0 1.0, with verified geometry/texture dependencies and license.
- Verdant Reach forest: 70 spatial MultiMesh batches, 575 instances, 18 unique assets, 127 trees, 42 rocks and 169 collision shapes; zero procedural tree/rock fallbacks in its smoke test.
- Frostveil uses the same production kit for its snow forest: 22 tree placements and 12 additional natural details, snow-tinted materials, snow caps and trunk collision.
- Drowned Mire uses the production kit for its cypress fen: **18 tree placements and 9 natural detail placements**, material treatment for the wet biome and collision-backed trunks.

## Connected world

**Four of the five planned regions** now have connected playable slices:

1. **Verdant Reach** — forest, bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower, Hamlet, NPCs, Root Vault, quests, discoveries and Ancient Verdant Warden.
2. **Ember Scar** — volcanic terrain, lava hazards, safe bridge, cave, fire temple, Ember Wisps and Cinder Warden.
3. **Frostveil** — snowfield, Mirrorfrost Lake, safe bridge, frozen forest/village, cave, citadel, Ilara's shard quest, Frost Wraiths, Frost Archers and Glacial Sentinel.
4. **Drowned Mire** — peat swamp, toxic bog pools, safe boardwalk network, production cypress fen, stilt village, Sunken Reliquary, drowned ruins, Reina's Bog Reed quest, Mire Stalkers, Marsh Archers and Drowned Warden.

Drowned Mire has its own mire-fog/spore-drift atmosphere. Its three-phase Drowned Warden uses venom spit, brackish wave and undertow attacks. Defeating it grants the Drowned Core and unlocks transformation form four. The smoke test also verifies that the Mire gate stays locked until Glacial Sentinel is defeated and that the return position and quest/boss state are saved.

**Hollow Citadel is the one remaining planned region** and is not represented as complete.

## Combat, progression and systems

- Camera-aware target lock-on, melee and ranged combat, enemy telegraphs, guard, dodge invulnerability and parry counter.
- Six weapon classes, armour sets, upgrades and persistent equipment.
- XP, levels, six skill branches, attributes, inventory, materials, rewards and save/restore.
- Day/night and biome-specific weather.
- Four first-pass transformation silhouettes/cinematic timing profiles. Full unique form-specific ability trees and bespoke final choreography remain incomplete.

## Engine and target platform

- Godot **4.7.2 Stable**, Mobile renderer.
- Android ARM64, landscape fullscreen, Android 11+ target.
- Target reference device: Realme X2 Pro / Android 11.
- Build and tests run through GitHub Actions; no desktop development setup is required from the owner.

## Honest status and remaining work

This is a tested and growing 3D gameplay foundation with four connected regional slices, **not yet the complete five-region open-world RPG in the master prompt**.

Still required:
- Hollow Citadel, including its traversal, quests, enemies, boss and story progression.
- More bespoke original hero armour, enemy/boss models, animation choreography and form-specific abilities.
- Larger authored environments, richer NPC dialogue/quest content and production audio/music.
- Physical-device testing on the Realme X2 Pro: installation, touch comfort, safe areas, pause/resume, thermals, memory, battery and extended sessions.
- Measured frame-time/FPS profiling; 60 FPS remains a target, not a measured result.
- Investigate the **two ObjectDB instances reported as leaked at Godot headless smoke-test shutdown**.
- Release signing, production APK/AAB configuration and final Android QA.

CI smoke tests do not substitute for playing the APK on the actual phone.

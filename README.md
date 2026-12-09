# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person action RPG for Android, developed on `game-dev/quality-overhaul` with Godot 4.7.2 Stable and the Mobile renderer.

## Latest successful gameplay validation — Build #239

GitHub Actions run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48331862381

- Validated PR source commit: `1e6d41e60f9d8e73f27fb21bbb1d89737bbd95f6`
- Merged into `game-dev/quality-overhaul` by commit: `8c4151337eaa0478981e3bd588d996c1abdc4c11`
- Python source regression tests: **133 passed**.
- Quality asset pipeline: **3 passed**.
- Production nature pipeline: **4 passed**.
- Godot 4.7.2 clean import, production hero probe, production nature probe, hero runtime smoke, nature runtime smoke and full gameplay smoke: passed.
- The full scene smoke ended with `SMOKE_TEST_OK`.
- Android ARM64 Debug APK export, package validation and artifact upload: passed.

### Android test build

GitHub Actions artifact (APK + source snapshot + diagnostics):
https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48331862381/artifacts/16299127229

Direct APK and source snapshot are included in the same artifact. GitHub artifact expiry: **23 December 2026**.

- APK size: **63,441,943 bytes**.
- APK SHA-256: `c908ac658db54565f939524205493d812d160ed059cc4b142e4113b0fc09efb7`.
- Source ZIP size: **51,630,403 bytes**.
- Source ZIP SHA-256: `9f38daab33ef7018ae46c8f38ee13cce94519a055d995d13863ecd9c2214a959`.
- Artifact archive size: **114,421,763 bytes**.
- Artifact archive SHA-256: `052dd6b45c80f3c8440291c44e680a989e0a6e5023a947de37a5e5a6fc36a987`.

This is a **debug-signed test APK**, not a production-signed release or Play Store build.

## Verified gameplay and quality

### Hero and animation
- Imported Quaternius humanoid model with a skinned 65-bone skeleton.
- Imported animation library with 43 clips sharing the humanoid rig.
- Runtime animation checks for locomotion, attacks, dodge, hit reaction, jump/land and transformation silhouettes.
- Weapon attachments to both hand bones.

### Environment art
- Verdant Reach uses 18 pinned, original Quaternius Stylized Nature MegaKit Standard glTF assets under CC0 1.0, with verified geometry/texture dependencies and license.
- Verdant Reach forest: 70 spatial MultiMesh batches, 575 instances, 18 unique assets, 127 trees, 42 rocks and 169 collision shapes; zero procedural tree/rock fallbacks in the smoke test.
- Frostveil now uses the same licensed nature kit for its snow forest: 22 production tree placements and 12 additional natural details, with snowy material treatment, snow caps and trunk collision.
- Frostveil also contains a frozen lake, cracked-ice hazard zones, a traversable safe bridge, frozen village, Blueglass cave, Icebound Citadel and region-specific snow/blizzard atmosphere.

### Connected world
Three of the five planned regions are now connected playable slices:
1. **Verdant Reach** — forest, bridge, Whispering Grove, Riftfall Cascade, Canopy Watchtower, Hamlet, NPCs, Root Vault, quests and the Ancient Verdant Warden.
2. **Ember Scar** — volcanic terrain, lava hazards, safe bridge, cave, fire temple, Ember Wisps and Cinder Warden.
3. **Frostveil** — snowfield, lake, frozen forest/village, cave, citadel, Ilara's shard quest, Frost Wraiths, Frost Archers and the Glacial Sentinel.

Frostveil's Glacial Sentinel has three phases and three distinct telegraphed ice attacks. Defeating it grants the Frost Core, stores the victory and unlocks transformation form three.

Drowned Mire and Hollow Citadel are still outstanding and are not represented as completed regions.

### Combat, progression and systems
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

This is a tested and growing 3D gameplay foundation with three connected regional slices, **not yet the complete five-region open-world RPG in the master prompt**.

Still required:
- Drowned Mire and Hollow Citadel, with their own traversal, quests, enemies, bosses and story progression.
- More bespoke original hero armour, enemy/boss models, animation choreography and form-specific abilities.
- Larger authored environments, richer NPC dialogue/quest content and production audio/music.
- Physical-device testing on the Realme X2 Pro: installation, touch comfort, safe areas, pause/resume, thermals, memory, battery and extended sessions.
- Measured frame-time/FPS profiling; 60 FPS remains a target, not a measured result.
- Investigate the **six ObjectDB instances reported as leaked at Godot headless smoke-test shutdown**.
- Release signing, production APK/AAB configuration and final Android QA.

CI smoke tests do not substitute for playing the APK on the actual phone.
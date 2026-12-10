# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person fantasy action RPG for Android, built with Godot 4.7.2 Stable and the Mobile renderer.

## Latest verified build — #416

- GitHub Actions: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48473762916
- Open development PR: https://github.com/kaka3amakbro-blip/create-the-game-here/pull/6
- Validated commit: 676921f8ed0991bf4711566cd39d3985fc301ff7
- Android artifact: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48473762916/artifacts/16368030485
- Artifact ID: 16368030485; retained until 24 December 2026, subject to GitHub availability.

### Verification evidence

- 231 Python source/regression tests passed.
- Quality asset pipeline: 3 tests passed.
- Production nature pipeline: 4 tests passed.
- Godot 4.7.2 project import and production asset probes passed.
- Production hero runtime smoke passed: skinned 65-bone hero, weapon-family combo clips, locomotion, dodge, hit, jump/land, weapon mounts and four form silhouettes.
- Production nature runtime smoke passed: 70 batches, 575 instances, 18 unique assets and 169 collision shapes.
- Godot scene smoke passed, covering five connected regions, five regional bosses, final three-seal quest, weather, progression, equipment, save flow and four transformation cinematics.
- Five-region map and shrine-gated travel passed.
- Left-handed touch layout and adjustable touch-control size passed runtime tests in both physical layouts.
- Combat audio teardown passed. The latest Godot smoke log contains no ObjectDB leak, lambda-capture, ERROR or WARNING lines.
- Android ARM64 Debug APK export and archive integrity checks passed.

### Android test APK

- File: echoes-of-the-rift-debug-416.apk
- Size: 64,718,176 bytes
- SHA-256: 0f1f2ca5927ce2cf87cc05a2b7d5d217dc6eaf7637d3b9f3be74929c5b3d0920

This is a debug-signed test build, not a production-signed release or Play Store package. The Realme X2 Pro has not yet been physically tested. Stable 60 FPS, RAM, temperature, battery and long-session behaviour remain unmeasured.

## Currently implemented and smoke-tested

- Genuine 3D third-person movement, camera control, target lock-on and mobile touch combat.
- Skinned 65-bone imported hero and weapon-specific combat animation families.
- Six weapon categories, equipment/armour, progression, inventory, skills and saved loadouts.
- Four first-pass transformation forms with distinct signatures: Rift Burst, Earthbreaker, Astral Spear and Void Impact.
- Five connected regional gameplay slices: Verdant Reach, Ember Scar, Frostveil, Drowned Mire and Hollow Citadel.
- Five regional boss encounters, quest gating, discoveries, shrines and world-map fast travel.
- Day/night and region-specific weather systems with mobile-budgeted particles.
- Performance/Balanced/High settings, render-scale and particle budgets, 30/60 FPS cap and frame-time overlay.
- Arabic and English text, camera sensitivity, vibration, saved left-handed layout and touch-control scale from 0.85x to 1.20x.

## Work still required

The five-region playable path is a major milestone, not a completed AAA or production-ready game. The full original prompt is retained in docs/complete-master-game-prompt.txt. Every requirement is tracked in docs/master-prompt-acceptance.md.

Highest-priority remaining work:

1. Install and play the APK on the Realme X2 Pro; check controls, safe areas, Arabic layout, pause/resume, heat, battery, memory and frame time.
2. Expand all five regional slices into broader, denser authored open-world areas with more NPC dialogue, missions, interiors, secrets and exploration.
3. Replace/augment the imported base hero with a bespoke protagonist and complete original armour, enemy and boss art; finish the authored animation choreography.
4. Deepen all four transformations and add the remaining distinct special techniques and final cinematic/audio direction.
5. Create a full licensed soundtrack, region ambience, authored SFX and broader dialogue/voice content; add separate music/effects/ambience controls.
6. Complete accessibility polish, Arabic RTL/text review, HUD safe-area review and combat/progression balance.
7. Complete LOD/HLOD/visibility and memory profiling; measure FPS/frame time, RAM, temperature and battery on the target phone.
8. Configure secure production signing, a release APK and Android App Bundle (AAB), followed by final Android QA.

See docs/phase-status.md for the latest factual milestone summary. No physical-device performance result is claimed until measured.

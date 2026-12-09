# ECHOES OF THE RIFT — أصداء الصدع

An original 3D third-person action RPG for Android, developed on the quality-overhaul branch with a Godot 4.7.2 Mobile-renderer pipeline.

## Latest verified build — #234

Build: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48311773278

- Branch: game-dev/quality-overhaul
- Commit: 607d6011c8db261015aa95fc38fc15afd45f0e04
- 125 source regression tests, 3 quality-pipeline tests and 4 production-nature tests passed.
- Godot 4.7.2 clean import and 18 original Quaternius Standard glTF nature assets imported successfully.
- Production hero smoke passed: skinned 65-bone humanoid, 43 imported animation clips, locomotion, attacks, dodge, hit, jump/land, weapon hand mounts and four transformation silhouettes.
- Forest runtime smoke passed: 70 spatial MultiMesh batches, 575 instances across 18 unique models, 127 tree instances, 42 rock instances, 169 collision shapes and zero procedural tree/rock fallbacks.
- Full gameplay smoke passed, including connected Verdant Reach and Ember Scar, Cinder Warden, combat, equipment, quests, progression, save flow and four transformation cinematics.
- Android ARM64 Debug APK exported, verified and uploaded with a source snapshot.

### Download the Android build

GitHub Actions artifact (APK + source snapshot + diagnostics):
https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48311773278/artifacts/16291440761

The artifact is a debug build, not a production-signed release. GitHub keeps it until 23 December 2026.

## Quality improvements now integrated

- Production hero source: Quaternius rigged humanoid with 65 bones and a shared skeleton matching the animation library.
- Animation source: 43 imported humanoid clips. The playable hero is wired to locomotion, attacks, dodge, hit reaction, jump/land and transformation animation states.
- Original CC0 nature kit: 18 standard glTF models with their original binary geometry and texture dependencies, all pinned and hash-verified.
- Forest rendering: spatial MultiMesh batches group repeated models into 70 tested draw batches rather than spawning hundreds of separate visible mesh nodes.
- Collision: tree trunks and rocks receive collision shapes; the smoke test verified 169 shapes and zero procedural fallback trees/rocks.
- Existing mobile gameplay, touch controls, landscape presentation, combat, progression and save systems remain part of the tested build.

## Engine and platform

Godot 4.7.2 Stable with the Mobile renderer remains the selected production engine. The deciding criteria are the working Android ARM64 cloud-export pipeline, reliable import/test/export automation and the ability to target the Adreno 640-class Android device. The quality bottleneck is now production content and optimization, not the engine's name.

Target device: Realme X2 Pro, Android 11. The owner has no desktop development machine; repository work and builds are automated through GitHub Actions.

## Current scope and remaining work

The current playable slice includes Verdant Reach and a connected Ember Scar vertical slice. Frostveil, Drowned Mire and Hollow Citadel are not complete. The four transformation cinematics have first-pass distinct silhouettes and timing, but their full form-specific ability trees and bespoke choreography remain in progress.

Still required: more authored armor and character customization, unique enemy and boss models/animations, larger region content, quest and NPC breadth, authored audio/music, deeper combat animation and hit timing, device-side visual review, performance/thermal/memory measurements, cleanup of four ObjectDB leaks, release signing and final Android QA.

CI smoke tests do not replace playing the APK on the actual phone. Stable 60 FPS is a target, not a measured result. This is not yet the complete open-world game in the master prompt.
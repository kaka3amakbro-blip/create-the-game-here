# Quality overhaul — production asset pipeline

Status: asset acquisition and import gate. This document is not a claim that the production hero or final art has shipped.

## Engine decision

Keep Godot 4.7.2 stable with the Mobile renderer for this delivery path. The current bottleneck is not that the engine is old: the tested Android ARM64 export pipeline exists, while the project still needs real rigged characters, authored animations, materials, sound and environment assets. A large engine migration before proving a replacement Android build pipeline would add risk without fixing the missing content. Do not move production to a release candidate.

The reference device is an Adreno 640-class Android phone. All quality work must be profiled on the actual device; 60 FPS remains a target, not a promise.

## First production character sources

The first import gate uses these Quaternius assets:

- Universal Base Characters — six game-ready humanoid base models with animation-friendly topology and a humanoid rig, approximately 13k triangles per model, CC0 license: https://quaternius.com/packs/universalbasecharacters.html
- Universal Animation Library — 120+ humanoid animation clips, including multi-direction locomotion, tested in Godot, CC0 license: https://quaternius.com/packs/universalanimationlibrary.html

The CI mirror is pinned to commit aa02a4e6d8337a0604d2da131bcbbeb1f01badf0 in Seyamalam/blood-league-kickoff. Exact Git blob identifiers are checked before import. The corresponding CC0 license texts are bundled beside the assets under assets/vendor/quaternius/.

## What this gate proves — and what it does not

The workflow downloads the actual GLB files, verifies their bytes and license files, imports them with the pinned Godot version, then checks that the hero model has renderable mesh data and a humanoid skeleton and that the animation GLB contains a usable skeleton and at least 20 animation clips.

This is a verified content-import foundation. It does not yet mean the current playable hero has been replaced, that the animation library has been retargeted to the player controller, or that the character has passed visual review on the phone.

## Next acceptance gates

1. Inspect the imported skeleton, node names, bone map, scale, facing direction and full animation names from the Godot probe.
2. Retarget idle, 8-way locomotion, sprint, jump/land, dodge, weapon attacks, guard, hit and death clips to the production hero.
3. Integrate the imported hero behind a reversible feature switch; keep the previous playable build intact until the new model passes combat smoke tests.
4. Add authored armor and form-specific silhouette changes, then transformation choreography, particles, camera and audio.
5. Replace procedural forest props with a curated, coherent environment kit and optimize repeated meshes, texture sizes, LOD and visibility.
6. Run visual, input, frame-time, memory and thermal acceptance on the real Android device before expanding the world further.

No region is considered complete merely because a script or headless smoke test passes.

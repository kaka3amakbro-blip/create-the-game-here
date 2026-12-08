# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #37

[GitHub Actions build #37 completed successfully on 2026-12-08](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48156282367).

- 34 source regression tests passed.
- Clean Godot 4.7.2 import and headless scene smoke test passed.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- The mobile HUD now has the movement joystick at left and a grouped 3×3 combat pad at right.
- Camera drag rotates horizontally and vertically; pinch-to-zoom remains connected.
- Landscape lock, immersive fullscreen, 1280×720 reference viewport and 1.35 GUI theme scale are retained.
- APK SHA-256: `6e997a41bcc6387236b0bd570580da8333ff95c95156f0ab10305570b3c214a8`.

The smoke test checks the new HUD structure, active player camera and horizontal/vertical camera rotation logic. It does not prove the final touch experience on a physical device. Two ObjectDB instances are still reported as leaked during headless smoke-test shutdown and remain an open cleanup item.

## Current implemented slice

- 3D third-person player and follow camera.
- Mesh-built articulated hero prototype.
- Verdant Reach forest-region blockout, shrine interaction, training guardian and a small quest loop.
- Landscape mobile HUD with left analogue joystick, right 3×3 combat pad and separate contextual interaction.
- Touch camera orbit, vertical look and pinch zoom.
- Enemy prototypes: Rift Stalker, Thorn Archer and Rift Bolt projectile.
- Early combat foundation: light combo chain, heavy attack, dodge, guard/parry, target lock-on and Rift Burst groundwork.
- First Rift Awakening transformation code path, progression and cinematic/skip groundwork.
- Arabic-first UI scaffolding and local save/settings foundation.
- Android ARM64 export preset and GitHub Actions workflow.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, restores the full master prompt, downloads the pinned Godot engine and matching export templates, imports the project, runs source and Godot smoke tests, then exports a debug ARM64 APK. The workflow also uploads the clean Godot source snapshot and diagnostics with each successful build.

## Honest status

This is a successful early playable foundation / vertical-slice start, not the full game described in the master prompt. The other regions, finished transformation roster and cinematics, full weapon roster, advanced enemy/boss roster, complete RPG progression, polished audio, all quest content, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the Realme X2 Pro. The target is 60 FPS, but no physical-device frame-rate or thermal measurement has been performed.

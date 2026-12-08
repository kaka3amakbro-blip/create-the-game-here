# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #27

[GitHub Actions build #27 completed successfully on 2026-12-08](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48150571512).

- Source regression suite passed (24 tests in the current suite).
- Clean Godot 4.7.2 project import and headless scene smoke test passed.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- The APK is landscape-locked with immersive Android fullscreen, a 1280×720 reference viewport and a 1.35 default GUI theme scale.
- APK SHA-256: `192452b12fbfe1b2b32eaaaafb48709aa88e12538fd9f8fce0223ae728a1e718`.

The smoke test verifies initialization and selected transformation progression/skip paths; it does not prove final animation quality, full-region completeness, installation stability or physical-device performance. Two ObjectDB instances are reported as leaked during headless test shutdown and remain an open cleanup item.

## Current implemented slice

- 3D third-person player and follow camera.
- Mesh-built articulated hero prototype.
- Verdant Reach forest-region blockout, shrine interaction, training guardian and a small quest loop.
- Touch joystick/camera controls and a landscape HUD.
- Enemy prototypes: Rift Stalker, Thorn Archer and Rift Bolt projectile.
- Early combat foundation: light combo chain, heavy attack, dodge, guard/parry, target lock-on and Rift Burst groundwork.
- First Rift Awakening transformation code path, progression and cinematic/skip groundwork.
- Arabic-first UI scaffolding and local save/settings foundation.
- Android ARM64 export preset and GitHub Actions workflow.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, restores the full master prompt, downloads the pinned Godot engine and matching export templates, imports the project, runs source and Godot smoke tests, then exports a debug ARM64 APK. Download the APK and diagnostics from the workflow artifact when a run succeeds. New builds also upload a clean Godot source snapshot for inspection.

## Honest status

This is a successful early playable foundation / vertical-slice start, not the full game described in the master prompt. The other regions, finished transformation roster and cinematics, full weapon roster, advanced enemy/boss roster, complete RPG progression, polished audio, all quest content, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the Realme X2 Pro. The target is 60 FPS, but no physical-device frame-rate or thermal measurement has been performed.

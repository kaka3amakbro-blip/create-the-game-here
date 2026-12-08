# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #25

GitHub Actions build #25 completed successfully on 2026-12-08.

- 24 source-structure/regression tests passed.
- Clean Godot 4.7.2 project import passed.
- Headless smoke test passed for the 3D menu, Verdant Reach, player, guardian, Rift Stalkers, Thorn Archer, Rift Bolt, touch HUD, combo combat, cinematic Rift Awakening and Rift Burst instantiation.
- Android ARM64 Debug APK export and artifact upload passed.
- The APK is landscape-locked, immersive fullscreen, uses a 1280×720 reference viewport and a 1.35 default GUI theme scale.

The smoke test verifies initialization and selected progression/skip paths; it does not prove final animation quality, full-region completeness, installation stability or performance on a physical device.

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

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, restores the full master prompt, downloads the pinned Godot engine and matching export templates, imports the project, runs source and Godot smoke tests, then exports a debug ARM64 APK. Download the APK and diagnostics from the workflow artifact when a run succeeds.

## Honest status

This is a successful early playable foundation / vertical-slice start, not the full game described in the master prompt. The other regions, finished transformation roster and cinematics, full weapon roster, advanced enemy/boss roster, complete RPG progression, polished audio, all quest content, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the Realme X2 Pro. The target is 60 FPS, but no physical-device frame-rate or thermal measurement has been performed.

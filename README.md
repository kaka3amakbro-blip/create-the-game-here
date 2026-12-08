# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #50

[GitHub Actions build #50 completed successfully](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48164514895).

- 38 source regression tests passed.
- Clean Godot 4.7.2 project import and headless scene smoke test passed.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- Movement joystick is on the right; the compact combat cluster is on the left with Attack, Jump, Dodge and More visible by default.
- Camera drag supports horizontal orbit, vertical look and pinch zoom.
- Lock-on prioritizes enemies near the camera-facing direction and attaches a glowing 3D target ring.
- Godot combat smoke test verifies light/heavy hit detection, stamina cost, guard mitigation, dodge invulnerability and perfect-parry counter damage.
- APK size: 28,681,607 bytes.
- APK SHA-256: `4fb2c82fb9ab0c77ecbb96ed7d6e80aaea12d0a3772030c5526cbb39710a8d8b`.

The smoke tests validate game logic and scene wiring. They do not replace testing touch comfort, thermal behaviour, memory use or actual frame rate on the Realme X2 Pro. Two ObjectDB instances are still reported as leaked during headless smoke-test shutdown.

## Current implemented slice

- Genuine 3D third-person player controller, follow camera, free look and pinch zoom.
- Landscape Android HUD with right movement joystick and compact left-side combat controls.
- Camera-aware target lock-on with a visible 3D target ring.
- Automated combat checks for real hit detection, light/heavy attacks, stamina, guard, dodge invulnerability and parry counter.
- Procedural articulated hero prototype and first Rift Awakening form with charge/finish pose, aura and Rift Burst groundwork.
- Verdant Reach forest blockout, shrine interaction, training guardian, small quest loop and save groundwork.
- Enemy prototypes: Rift Stalker, Thorn Archer and Rift Bolt projectile.
- Arabic-first interface scaffolding and Android ARM64 GitHub Actions export.

The next build adds readable enemy attack warning telegraphs for melee and ranged attacks; it is not considered verified until the next Godot smoke test and APK export pass.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, applies the tracked gameplay patches, downloads the pinned Godot engine and matching export templates, imports the project, runs Python and Godot smoke tests, then exports a debug ARM64 APK. Each successful run uploads the APK, source snapshot and diagnostics.

## Honest status

This is an early playable foundation and the beginning of a combat vertical slice, not the full game described in the master prompt. Complete weapon classes, the full enemy and boss roster, finished transformation cinematics, NPCs, caves, region quests, full RPG progression, the other four regions, polished audio, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the Realme X2 Pro. Stable 60 FPS is a target, not a measured result.

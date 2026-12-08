# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG project with a genuine 3D third-person foundation. Development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Current implemented slice

- A 3D third-person player controller and follow camera.
- A stylized articulated, mesh-built hero prototype.
- A first forest-region blockout (Verdant Reach), shrine interaction, training guardian and a small quest loop.
- Touch joystick/camera controls and basic action buttons.
- Arabic-first UI scaffolding and local save/settings foundation.
- Android ARM64 export preset and GitHub Actions workflow.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, downloads the pinned Godot engine and matching export templates, imports the project, runs source and Godot smoke tests, then attempts a debug ARM64 APK export. Download the APK from the workflow artifact when a run succeeds.

## Honest status

This is an early playable foundation / vertical-slice start, not the full game described in `docs/complete-master-game-prompt.txt`. The other four regions, four finished transformations and their cinematics, full weapon roster, advanced enemy/boss roster, complete RPG progression, polished audio, all quest content, final QA and device performance certification remain incomplete. A successful CI build is not a substitute for installing and testing on the Realme X2 Pro.

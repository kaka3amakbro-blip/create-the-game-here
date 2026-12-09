# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #139

[GitHub Actions build #139 completed successfully](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48230356229).

- 69 source regression tests passed.
- Clean Godot 4.7.2 project import and headless scene smoke test passed.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- The APK contains the ARM64 Godot runtime; size: **28,756,266 bytes**.
- APK SHA-256: `5f74f464afa400384d11a466e61129b2c54d745217a7123fdc09101692dff32f`.
- Source ZIP SHA-256: `fe1b3f93880c33ccb0f70b391a934efa65b4e3448a29764c664a7fb8b033e00a`.

The smoke tests validate game logic and scene wiring. They do not replace testing touch comfort, thermal behaviour, memory use or actual frame rate on the target Android phone. Two ObjectDB instances are still reported as leaked during headless smoke-test shutdown.

## Current implemented slice

- Genuine 3D third-person player controller, follow camera, free look and pinch zoom.
- Landscape Android HUD with right movement joystick and compact left-side combat controls.
- Camera-aware target lock-on with a visible 3D target ring.
- Automated combat checks for real hit detection, light/heavy attacks, stamina, guard, dodge invulnerability, parry counter and melee/ranged enemy telegraphs.
- Six weapon classes: sword, dual blades, greatsword, spear, bow and Rift blade.
- Three armour sets with unlocks, stat changes and upgrade ranks.
- Weapon and armour upgrades consume gathered materials; the mobile equipment panel allows unlock/equip/upgrade actions.
- Bow combat uses a real 3D physics ray query.
- Procedural weapon models and armour appearance are linked to the hero and equipped loadout is persisted in saves.
- Procedural articulated hero prototype and first Rift Awakening form with charge/finish pose, aura and Rift Burst groundwork.
- Verdant Reach forest blockout, shrine, training guardian, Rift Stalker and Thorn Archer prototypes.
- Aerin herbalist, herb gathering, a one-time treasure chest and a three-herb quest with persistent state and rewards.
- Day/night cycle, named time periods, mist/rain/storm states, HUD clock/weather readout and save/restore.
- XP, level-ups, six skill branches, attributes and inventory groundwork.
- Arabic-first interface scaffolding and Android ARM64 GitHub Actions export.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, applies tracked gameplay patches, downloads the pinned Godot engine and matching export templates, imports the project, runs Python and Godot smoke tests, then exports a debug ARM64 APK. Each successful run uploads the APK, source snapshot and diagnostics.

## Honest status

This is an early playable foundation and the beginning of a combat/world vertical slice, not the full game described in the master prompt. The other four regions, complete villages and dungeons, the full enemy and boss roster, finished transformation cinematics, a production character rig and animation library, full crafting/progression balance, original audio, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the target Android phone. Stable 60 FPS is a target, not a measured result. Build #139 is a debug APK, not a release APK/AAB.

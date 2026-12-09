# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #146

[GitHub Actions build #146 completed successfully](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48232122108).

- 74 source regression tests passed.
- Clean Godot 4.7.2 project import and headless scene smoke test passed.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- The APK contains the ARM64 Godot runtime; size: **28,764,458 bytes**.
- APK SHA-256: `788582015e501775311283d2995b7494338b8ca8b3a060b60c03917b698d4a39`.
- Source ZIP SHA-256: `c923af8bf1f6520411cfc6399a590a030d325d6f80e5c912a546a79276f51b5c`.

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

## Verdant Warden boss — build #146

- The training guardian becomes the Ancient Verdant Warden, a three-phase boss whose attack patterns change as its health falls.
- Thorn Sweep, Root Slam and Rift Burst have distinct ranges, damage, wind-up time and colour-coded ground warning rings.
- Players can dodge the marked attack area before impact; missed attacks or stagger expose the glowing chest core for a brief 1.65× damage window.
- The procedural Warden silhouette adds forest armour, antler-like thorns and an emerald core.
- The HUD shows the localized boss name and phase-transition messages in Arabic and English.
- Godot smoke tests pass the phase transitions, Rift Burst telegraph, exposed-core damage and nameplate checks.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, applies tracked gameplay patches, downloads the pinned Godot engine and matching export templates, imports the project, runs Python and Godot smoke tests, then exports a debug ARM64 APK. Each successful run uploads the APK, source snapshot and diagnostics.

## Honest status

This is an early playable foundation and the beginning of a combat/world vertical slice, not the full game described in the master prompt. The other four regions, complete villages and dungeons, the remaining boss roster and final Warden cinematic/art pass, finished transformation cinematics, a production character rig and animation library, full crafting/progression balance, original audio, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the target Android phone. Stable 60 FPS is a target, not a measured result. Build #146 is a debug APK, not a release APK/AAB.

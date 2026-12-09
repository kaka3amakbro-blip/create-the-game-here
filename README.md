# ECHOES OF THE RIFT — أصداء الصدع

A Godot 4 mobile action-RPG with a genuine 3D third-person foundation. Active development is isolated on `game-dev/phase-0-foundation`; `main` is not used for active development.

## Latest verified build — #153

[GitHub Actions build #153 completed successfully](https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48268133334).

- 79 source regression tests passed.
- Clean Godot 4.7.2 project import and full headless scene smoke test passed, including the Verdant Hamlet and Ancient Root Vault quest loop.
- Android ARM64 Debug APK export, signing verification and artifact upload passed.
- The APK contains the ARM64 Godot runtime; size: **28,785,123 bytes**.
- APK SHA-256: `4f9dacfc717a72d9f811adf098875d9f259dc4e8d90e3b1df561b75c550b2a8a`.
- Source ZIP size: **249,892 bytes**.
- Source ZIP SHA-256: `c2a59ed92d26aaa14cec6de8da4db0bd5c65b1e897135a37bc650c5d7f900265`.

The smoke tests validate game logic and scene wiring. They do not replace installing and testing on the target Android phone or measuring frame rate, thermals and memory during real play. Two ObjectDB instances are still reported as leaked during headless smoke-test shutdown.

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
- Verdant Hamlet with four walkable procedural houses, a well, a forge, lantern lighting, localized village keeper Nara and blacksmith Bram.
- Ancient Root Vault as a separate explorable 3D room with an entrance/return portal, two Rift Stalkers, a Thorn Archer and a relic chest.
- Nara's Root Sigil quest and Bram's one-time supply reward; chest loot, inventory, quest state and return position are saved. Root Sigil is accepted by the item inventory and shown in the HUD.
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

## Verdant Hamlet and Ancient Root Vault — build #153

- Four walkable cabin structures, a central village square, stone well, blacksmith forge and four lantern points extend Verdant Reach.
- Nara and Bram are separate interactable NPCs with Arabic and English names, dialogue and localized prompts.
- Bram grants a one-time welcome supply reward.
- A portal leads to the Ancient Root Vault, a 3D underground chamber with stone architecture, crystals, enemy encounters and a Root Sigil relic chest.
- The player can return to the hamlet and turn in the Root Sigil to Nara for a one-time quest reward.
- The vault entry/exit, opened relic chest, smith reward, quest state and return position persist through save/restore.
- The Godot smoke test completed the full sequence and emitted `VERDANT_HAMLET_DUNGEON_SMOKE_OK`.

These environment structures and characters are procedural vertical-slice assets, not final handcrafted production art.

## Build from an Android phone

Open **Actions → ECHOES OF THE RIFT — Godot Android Build**. The workflow reconstructs the checked-in source archive, applies tracked gameplay patches, downloads the pinned Godot engine and matching export templates, imports the project, runs Python and Godot smoke tests, then exports a debug ARM64 APK. Each successful run uploads the APK, source snapshot and diagnostics.

## Honest status

This is an early playable foundation and the beginning of a combat/world vertical slice, not the full game described in the master prompt. The other four regions, complete villages and dungeons, the remaining boss roster and final Warden cinematic/art pass, finished transformation cinematics, a production character rig and animation library, full crafting/progression balance, original audio, final QA and device performance certification remain incomplete.

A successful CI build is not a substitute for installing and testing on the target Android phone. Stable 60 FPS is a target, not a measured result. Build #153 is a debug APK, not a release APK/AAB.

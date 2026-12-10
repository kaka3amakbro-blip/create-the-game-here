# ECHOES OF THE RIFT — Unity 6.7 foundation

This is a parallel, isolated Unity implementation of **ECHOES OF THE RIFT**. The existing Godot project and its Build #425 pipeline remain preserved on their original development branches. This first Unity slice is a technical foundation and quality gate, not a claim that the full AAA-scale game or a phone-tested APK already exists.

## Pinned toolchain

- Unity Editor: **6000.7.0f1** (Unity 6.7 LTS)
- Universal Render Pipeline: **17.7.0**
- Input System core package: **6.7.0** (versioned with Unity 6.7)
- glTFast: **6.21.0**
- uGUI: **2.0.0**
- Android: ARM64, landscape, IL2CPP

## First vertical slice

The first Unity slice is deliberately a quality gate, not a fake claim that all five regions are finished. It imports the pinned 65-bone Quaternius hero and the separate UAL2 combat library, then requires three different authored light sword animations, a heavy attack, block, dash and hit reaction. The build fails if those clips or the rig cannot be imported; it must not silently fall back to a capsule or duplicate a single attack.

The runtime slice contains:
- Camera-relative third-person movement and an orbit camera with touch drag, pinch zoom and collision probing.
- A real imported skinned hero rig, plus a hand-attached sword.
- Three distinct light-combo links, a dedicated heavy sword attack, a held frontal block with damage reduction, and a stamina-driven hold sprint with visible recovery.
- Swept-at-the-tip hit sampling during attack windows, once-per-swing target filtering, sword trails, impact particles, floating damage numbers, imported player hit-knockback animation that interrupts active combos and briefly suppresses movement/sprint after an unblocked hit, short hit/impact camera impulses and a fading red-edge damage vignette.
- Dodge invulnerability frames, held frontal guard, collision-aware lunges, enemy telegraph/strike/recovery/stagger/death states, and transformation buffs that modify actual damage and movement speed.
- A four-form transformation/energy foundation with damage and movement buffs while a form is active.
- Left-side movement joystick with stale-touch rejection after recall; right-side combat/action controls (light, heavy, dodge, jump, transformation, held block, held sprint and target lock/cycle); live hero/locked-enemy health, stamina and transformation-energy bars, plus a non-blocking damage-edge vignette.
- Target lock assist for the orbit camera, locked-target facing/strafe movement, and a rotating ground marker around the selected enemy.
- A first Verdant Reach world slice using pinned Quaternius Standard glTF nature assets.
- Three opening enemy archetypes—Stalker, fast Ravager and heavy Brute—with different health, movement speed, attack timing, attack reach, damage and resistance.
- A three-wave encounter: the opening pack, a second escalation wave, then a Rift Champion boss supported by two Ravagers. The HUD announces intermission and victory after the boss falls. In phase two the Champion alternates close strikes with a wide, pulsing red LineRenderer danger-radius ring that lies flat on the ground and grows/brightens through its warning window before impact; it can be escaped with a precisely timed dodge.
- Checkpoint recall after defeat, with immediate release of held movement/combat state, stale joystick-touch rejection, health and stamina restoration, and a pause menu that can resume, restart the encounter or exit.

## Reproducible asset pipeline

The Tools/prepare_unity_assets.py script downloads pinned files from immutable upstream commits or the Quaternius UAL2 download endpoint. It validates SHA-256 for the hero/base-animation assets and the verified archive hash for UAL2; it validates Git blob hashes, byte lengths and the CC0 license for the nature pack. Downloaded content stays out of Git and is fetched automatically by the Unity Build Automation pre-build hook.

The custom Unity Editor method EchoesOfTheRift.Editor.AndroidBuild.PrepareForCloudBuild validates the imported 65-bone rig and all required, distinct sword clips, then generates the hero prefab, nature prefabs, URP settings and startup scene before the cloud builder exports the Android player.

Every third-party package and art asset remains attributable. Quaternius Base Characters, Universal Animation Library, Universal Animation Library 2 and Stylized Nature MegaKit are used under the verified CC0 1.0 license files included in the downloaded asset set.

## Phone-only Android build — Unity Build Automation

The regular GitHub Actions Unity-license flow is intentionally not used as the primary build route. Unity's current documentation says Unity Personal licenses are activated through Unity Hub; manual .alf activation is not supported for Personal licenses. Because the project owner works from an Android phone and has no desktop, **Unity Build Automation (UBA)** is the appropriate cloud-build path: it builds the public GitHub repository on Unity-managed Windows machines without requiring a local Unity Editor or a Personal .ulf file.

One-time setup from the phone browser:

1. Open https://cloud.unity.com/ and sign in with a Unity ID (create a free Unity Personal account if needed). Open **DevOps → Build Automation** and start the free DevOps tier.
2. Create a build configuration. Select **GitHub** and the public repository **kaka3amakbro-blip/create-the-game-here**. Public repositories can be connected without a GitHub access token.
3. Set the branch to **game-dev/unity-67-foundation** and the project subfolder path to **Unity/EchoesOfTheRift**. Enable Unity-version auto-detection from ProjectSettings/ProjectVersion.txt. Only start a build when the selected version is exactly the released **6000.7.0f1**; do not select 6000.7 Beta, a preview, an older release, or an unreviewed patch. The pre-export guard checks the actual running Editor version, not only the version written in the project file.
4. Choose **Android** as the target and **Windows 11 24H2** as the builder OS (the UBA compatibility table lists Android builds on Windows 11 24H2). In the Android SDK selector, choose the **maximum SDK version UBA offers** for that Editor; its current matrix lists SDK 37 for Unity 6000.6.4 or later. The project sets Target SDK to Auto, and Unity's UBA guide requires selecting the maximum available SDK in the build target. Choose the standard/micro machine to conserve the free allowance.
5. In **Advanced settings**, set the Pre-Build Script path to **Unity/EchoesOfTheRift/Tools/uba_prebuild.sh** and the Pre-Export Method to **EchoesOfTheRift.Editor.AndroidBuild.PrepareForCloudBuild**. The pre-build script verifies the exact project editor pin, then fetches and hash-checks all pinned art assets; the pre-export method rejects a non-Android target, imports and validates the assets, creates the startup scene, and enforces ARM64 + IL2CPP + landscape + fullscreen + installable APK output.
6. The Editor pre-export method now forces **Build App Bundle = Off** and **Export Google Android Project = Off** in code, so the result is an installable **.apk**, not an .aab or a Gradle project. Save the configuration and press **Build**. Enable Auto-build only after the first manual build succeeds.

Unity 6.7 LTS was released on December 9, 2026. On December 10, the official UBA supported-version table still listed **6000.7 Beta** but not the released **6000.7.0f1**; Unity says official editor versions are typically added within five business days after release. This is an upstream UBA availability window, not a project defect. Do not choose the Beta entry for this LTS project and do not downgrade the Unity project to 6.6 just to force a build: that would introduce a second editor/package compatibility path. Keep the project and the actual cloud Editor pinned to exactly 6000.7.0f1; both the shell pre-build hook and C# pre-export guard reject a mismatched version. Create/run the UBA target only when that exact stable release is selectable. The pre-build script and Editor pre-export method both fail early on an unexpected editor/target rather than producing a misleading artifact.

Unity DevOps currently includes a limited monthly free build allowance (including Windows builder minutes) for Personal users. Monitor the usage panel and do not add a payment method or enable paid overages without making that decision deliberately. See the current [Unity DevOps pricing](https://unity.com/products/pricing-updates) and [Build Automation usage guide](https://docs.unity.com/en-us/build-automation/pricing-and-usage).

## Honest acceptance gates

GitHub Actions now parses all authored C# files with a pinned C# grammar before asset acquisition; this catches source syntax errors but is not a Unity API compile. The project requests Android Target SDK Auto; UBA's Android build target must select its maximum available SDK version (currently SDK 37 for 6000.6.4 or later). A green source-validation run is therefore not a substitute for a real Editor import/compile. A green UBA build proves Editor import, asset validation and APK export only. It does not prove polished combat, 60 FPS, thermal stability or good touch controls. The next acceptance step is installation and hands-on play on the Realme X2 Pro (Android 11). Frame time, memory, temperature and long-session stability must be measured on-device before claiming a stable 60 FPS.

The Rift Champion now has a second, enraged phase below half health, with increased aggression, attack reach and a red aura burst. It also alternates its close strike with a wide Rift Slam: a broad red ground warning and the “RIFT SLAM • EVADE” cue give the player time to roll clear; a successful dodge avoids the shockwave and earns the perfect-dodge stamina reward. This is the first boss-phase foundation; it does not yet replace bespoke boss animation or model work.

The player now uses a shared stamina pool: sustained sprint drains it, heavy attacks and dodges spend fixed amounts, and holding guard gradually drains it. Regeneration waits briefly after exertion; sprint cannot flicker back on while held after exhaustion. A correctly timed dodge restores a small amount of stamina and displays a floating PERFECT DODGE callout with a light camera pulse. The mobile HUD shows a separate stamina bar and low-stamina warning.

The first slice does **not** yet represent the complete AAA-scale game. The five regions, story, bespoke hero/armor/enemy/boss art, authored cinematic transformations, remaining weapon families, full quest roster, soundtrack/voice work, optimization and release signing remain an expanding production roadmap.

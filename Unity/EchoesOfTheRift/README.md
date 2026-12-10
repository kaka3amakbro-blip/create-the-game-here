# ECHOES OF THE RIFT — Unity 6.7 foundation

This is a parallel, isolated Unity implementation of **ECHOES OF THE RIFT**. The existing Godot project and its Build #425 pipeline remain preserved on their original development branches. This Unity project is not a claim that the game has already been migrated or that the Android build has been played on a phone.

## Pinned toolchain

- Unity Editor: **6000.7.0f1** (Unity 6.7 LTS)
- Universal Render Pipeline: **17.7.0**
- Input System: **1.20.3**
- glTFast: **6.21.0**
- uGUI: **2.0.0**
- Android: ARM64, landscape, IL2CPP

## First vertical slice

The first Unity slice is deliberately a quality gate, not a fake claim that all five regions are finished. It imports the pinned 65-bone Quaternius hero and the separate UAL2 combat library, then requires three different authored light sword animations, a heavy attack, block, dash and hit reaction. The build fails if those clips or the rig cannot be imported; it must not silently fall back to a capsule or duplicate a single attack.

The runtime slice contains:
- Camera-relative third-person movement and an orbit camera with touch drag, pinch zoom and collision probing.
- A real imported skinned hero rig, plus a hand-attached sword.
- Three distinct light-combo links and a dedicated heavy sword attack.
- Hit detection, enemy telegraph/strike/recovery/stagger/death states.
- A four-form transformation/energy foundation.
- Left-side movement joystick and right-side combat/action controls.
- A first Verdant Reach world slice using pinned Quaternius Standard glTF nature assets.

## Reproducible asset pipeline

The Tools/prepare_unity_assets.py script downloads pinned files from immutable upstream commits or the Quaternius UAL2 download endpoint. It validates SHA-256 for the hero/base-animation assets and the verified archive hash for UAL2; it validates Git blob hashes, byte lengths and the CC0 license for the nature pack. Downloaded content stays out of Git and is rebuilt by CI.

Every third-party package and art asset remains attributable. Quaternius Base Characters, Universal Animation Library, Universal Animation Library 2 and Stylized Nature MegaKit are used under the verified CC0 1.0 license files included in the build output.

## Build from GitHub Actions

1. Run **Unity — Request Android Build License** once. The workflow creates a .alf activation request artifact.
2. Download the .alf file from that workflow, complete Unity's Personal License activation flow at https://license.unity3d.com/, and obtain the .ulf license file.
3. Add the .ulf contents as a repository Actions secret named UNITY_LICENSE.
4. Run **ECHOES — Unity 6.7 Android Build** from the Actions tab.

The Personal License activation step is a one-time requirement for the hosted Unity Editor. No Windows, Mac or desktop Android Studio setup is required from the project owner.

## Honest acceptance gates

A green GitHub build only proves editor import, asset validation, gameplay smoke tests and APK export. The next acceptance step is installation and hands-on play on the target Android phone. FPS, frame time, memory, temperature and battery must be measured on-device before we claim a stable 60 FPS.

The first slice does **not** yet represent the complete AAA-scale game. The five regions, story, bespoke hero/armor/enemy/boss art, authored cinematic transformations, remaining weapon families, full quest roster, soundtrack/voice work, optimization and release signing remain an expanding production roadmap.

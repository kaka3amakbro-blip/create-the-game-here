# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-08 (Asia/Baghdad)  
Latest verified CI build: **#37 — success**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48156282367  
Branch: `game-dev/phase-0-foundation`  
Verified commit: `cb15ff3e9cef9f64572b1e1186efff6cabe30063`

## Latest verification evidence

- Source regression suite: **34 tests passed**.
- Clean Godot 4.7.2 project import: passed.
- Godot headless scene smoke test: passed, including the redesigned mobile HUD structure and horizontal/vertical camera rotation assertions.
- Android ARM64 Debug APK export: passed.
- Debug APK signing and Godot export-time verification: passed.
- Clean Godot source snapshot: ZIP integrity check passed and it was uploaded with the APK.
- APK size: **28,677,511 bytes**.
- APK SHA-256: `6e997a41bcc6387236b0bd570580da8333ff95c95156f0ab10305570b3c214a8`.
- Mobile display: 1280×720 reference viewport, landscape lock, Android immersive fullscreen, `canvas_items` stretch with `expand`, GUI theme scale 1.35.

## Mobile controls and camera update — build #37

- Movement joystick: anchored on the **left**, 168×168 reference units.
- Combat controls: grouped on the **right** in a padded 3×3 dock instead of scattered overlapping corner buttons.
- Button order: target lock / transformation / Rift Burst; guard / parry / heavy attack; dodge / jump / light attack.
- Contextual interaction stays separate near the bottom centre.
- Short Arabic and English action labels reduce crowding.
- Camera input uses screen-drag relative motion; horizontal drag orbits around the hero, vertical drag changes pitch, and two-finger pinch adjusts zoom.
- The camera pivot remains attached to the player and is explicitly made the active gameplay camera.

The smoke test checks the HUD nodes, nine-button grid, left/right anchoring, active camera, and that horizontal and vertical drag calls actually change camera rotation. This validates the control wiring and camera rotation logic; it does **not** replace testing the touch feel, visibility and comfort on the Realme X2 Pro.

The smoke-test process still reports two ObjectDB instances leaked at test shutdown. The run exits successfully, but the cleanup warning remains open and must not be represented as fixed.

## Phase assessment

| Phase | Current status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Keep source reconstruction, import, tests and Android export green. Final release signing and packaging remain. |
| 1 — 3D gameplay foundation | **CI smoke-tested; physical-device test pending** | Verify follow framing, left joystick feel, right button reachability, swipe camera, safe-area fit, pause/resume and long-session stability on the phone. |
| 2 — Combat foundation | **Early playable combat slice** | More weapon classes, enemy behaviours, air attacks, hit-stop, polished hitboxes/animations/VFX and play testing remain. |
| 3 — First transformation | **Early implementation; smoke-tested** | Complete cinematic choreography, camera work, visible model evolution, VFX, audio and in-game quality review remain. |
| 4 — Verdant Reach | **Early vertical-slice blockout** | NPCs, village, caves, chests, secrets, weather, environmental audio and a designed boss/quest chain remain. |
| 5 — Character progression | **Partial groundwork** | Full skill trees, inventory, equipment, crafting/resources, upgrades and balanced rewards remain. |
| 6 — World expansion | **Not started** | Ember Scar, Frostveil, Drowned Mire and Hollow Citadel remain to be built and connected. |
| 7 — Advanced transformations and bosses | **Not started** | Forms 2–4, their unique cinematics/abilities and the full boss roster remain. |
| 8 — Final polish and optimization | **Not started** | Final art/animation/audio, accessibility, device profiling, thermal testing, measured frame rate and extended stability testing remain. |
| 9 — Final Android delivery | **Not started** | Build #37 is a debug APK, not a release APK/AAB. Release signing, installation testing and release verification remain. |

## Known limitations

1. The hero is assembled from procedural mesh parts; a production Skeleton3D rig and complete animation library are not present.
2. Environment and enemy models are stylized procedural prototypes, not final-quality art.
3. Rift Awakening is not yet the fully polished cinematic described in the master prompt.
4. Original music and a complete sound-effects set are not present.
5. No physical-device test has been performed. Stable 60 FPS is a target, not a measured result.
6. Verdant Reach is a vertical slice, not a complete open-world region.
7. Two ObjectDB cleanup warnings remain in the headless smoke-test shutdown.

## Next acceptance gates

1. Install build #37 on the Realme X2 Pro and inspect: landscape/fullscreen, joystick on the left, the right-side 3×3 buttons, contextual interaction and comfortable thumb reach.
2. Swipe in the open area to the right of the hero and confirm orbit, up/down pitch and two-finger zoom behave naturally.
3. Profile actual FPS, heat, battery and memory; do not label 60 FPS as achieved until measured.
4. Strengthen gameplay tests for combo hit registration, dodge windows, guard/perfect parry, lock-on, enemy AI/projectiles and save recovery.
5. Finish and visually review the first transformation and Verdant Reach before expanding to later forms and regions.

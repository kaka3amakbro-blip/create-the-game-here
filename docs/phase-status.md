# ECHOES OF THE RIFT — Verified development status

Updated: 2026-12-09 (Asia/Baghdad)  
Latest verified CI build: **#50 — success**  
Run: https://github.com/kaka3amakbro-blip/create-the-game-here/actions/runs/48164514895  
Branch: `game-dev/phase-0-foundation`  
Verified commit: `bfc48a49324df7e364deabc494aad8159632bf8b`

## Latest verification evidence

- Source regression suite: **38 tests passed**.
- Clean Godot 4.7.2 project import: passed.
- Godot headless scene smoke test: passed, including camera-aware lock-on selection and real combat checks.
- Android ARM64 Debug APK export: passed.
- Debug APK signing and Godot export-time verification: passed.
- Clean Godot source snapshot: ZIP integrity check passed and was uploaded with the APK.
- APK size: **28,681,607 bytes**.
- APK SHA-256: `4fb2c82fb9ab0c77ecbb96ed7d6e80aaea12d0a3772030c5526cbb39710a8d8b`.

## Mobile controls and camera

- Movement joystick is anchored at the **right** side of the screen.
- Combat controls are grouped in a compact **left** cluster.
- Only Attack, Jump, Dodge and More stay visible during play.
- Heavy attack, guard, parry, target lock, transformation and Rift Burst are inside the expandable More panel.
- The control grid is no longer a permanent 3×3 matrix.
- Camera touch drag rotates horizontally and vertically; pinch adjusts zoom.
- The movement input uses the same positive-forward axis for touch and keyboard controls.
- The smoke test validates the anchors, More-panel expand/collapse and forward/right movement mapping.

## Combat improvements — build #50

- Lock-on selection scores enemies using camera direction and distance rather than distance alone.
- A lightweight glowing 3D ring marks the selected enemy.
- Defeated, removed or otherwise invalid targets clear their ring and lock state.
- Godot smoke tests verify that a front-facing target is chosen over a closer enemy behind the hero.
- Actual attack hit detection is exercised against a real enemy collision body.
- Light and heavy attacks must reduce enemy health and consume stamina.
- Guard must mitigate the expected portion of incoming damage.
- Dodge invulnerability must prevent incoming damage during its active window.
- Perfect parry must negate incoming damage and counterattack the locked enemy.

## Phase assessment

| Phase | Current status | Remaining acceptance work |
|---|---|---|
| 0 — Project foundation | **CI accepted** | Maintain reproducible imports, tests and Android exports. Release signing and final packaging remain. |
| 1 — 3D gameplay foundation | **CI smoke-tested; phone test pending** | Verify thumb comfort, camera framing, safe-area fit, pause/resume and extended stability on the Realme X2 Pro. |
| 2 — Combat foundation | **Early playable combat slice; several mechanics smoke-tested** | Add enemy warning/telegraph feedback, broader enemy behaviours, hit-stop, combat VFX/audio, more weapons and device play testing. |
| 3 — First transformation | **Early implementation; smoke-tested** | Complete cinematic choreography, camera work, visibly richer model evolution, VFX, audio and in-game quality review. |
| 4 — Verdant Reach | **Early vertical-slice blockout** | Add NPCs, village, caves, chests, secrets, weather, environmental audio and a designed boss/quest chain. |
| 5 — Character progression | **Partial groundwork** | Implement complete levels, skill trees, inventory, equipment, crafting/resources, upgrades and balanced rewards. |
| 6 — World expansion | **Not started** | Ember Scar, Frostveil, Drowned Mire and Hollow Citadel remain to be built and connected. |
| 7 — Advanced transformations and bosses | **Not started** | Forms 2–4, their unique cinematics/abilities and the full boss roster remain. |
| 8 — Final polish and optimization | **Not started** | Final art/animation/audio, accessibility, device profiling, thermal testing, measured frame rate and extended stability testing. |
| 9 — Final Android delivery | **Not started** | Build #50 is a debug APK, not a release APK/AAB. Release signing, installation testing and release verification remain. |

## Known limitations

1. The hero is assembled from procedural mesh parts; a production Skeleton3D rig and complete animation library are not present.
2. Environment and enemy models are stylized procedural prototypes, not final-quality art.
3. Rift Awakening is not yet the fully polished cinematic described in the master prompt.
4. Original music and a complete sound-effects set are not present.
5. No physical-device test has been performed. Stable 60 FPS is a target, not a measured result.
6. Verdant Reach is a vertical slice, not a complete open-world region.
7. Two ObjectDB cleanup warnings remain in the headless smoke-test shutdown.

## Next acceptance gates

1. Verify the right movement joystick and compact left combat panel on the actual Android phone.
2. Confirm that the lock-on ring remains attached to the selected target and clears after target defeat.
3. Test melee and ranged warning markers in gameplay; the next branch patch adds these but they are not verified until its build succeeds.
4. Profile actual FPS, heat, battery and memory; do not label 60 FPS as achieved until measured.
5. Strengthen boss, quest, progression, save/recovery and full-device gameplay tests before declaring their phases complete.

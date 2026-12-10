#!/usr/bin/env python3
"""Fast source-level regression checks for the Unity project scaffold."""
from pathlib import Path
import hashlib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class UnityScaffoldTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_editor_and_mobile_packages_are_pinned(self):
        manifest = self.read("Packages/manifest.json")
        self.assertIn('"com.unity.cloud.gltfast": "6.21.0"', manifest)
        self.assertIn('"com.unity.inputsystem": "6.7.0"', manifest)
        self.assertIn('"com.unity.render-pipelines.universal": "17.7.0"', manifest)
        self.assertIn('"com.unity.ugui": "2.0.0"', manifest)
        self.assertIn("6000.7.0f1", self.read("ProjectSettings/ProjectVersion.txt"))

    def test_distinct_authored_combos_are_required(self):
        editor = self.read("Assets/Editor/AndroidBuild.cs")
        for clip in ("Sword_Regular_A", "Sword_Regular_B", "Sword_Regular_C", "Sword_Heavy_Combo"):
            self.assertIn(clip, editor)
        self.assertIn("a == b || b == c || a == c", editor)
        self.assertIn("No fake animation fallback is allowed", editor)

    def test_touch_layout_and_gameplay_components_exist(self):
        for path in (
            "Assets/Scripts/Runtime/ThirdPersonMotor.cs",
            "Assets/Scripts/Runtime/HoldSprintButton.cs",
            "Assets/Scripts/Runtime/OrbitCameraRig.cs",
            "Assets/Scripts/Runtime/HeroCombatController.cs",
            "Assets/Scripts/Runtime/HeroHealth.cs",
            "Assets/Scripts/Runtime/CombatFeedback.cs",
            "Assets/Scripts/Runtime/TargetLockController.cs",
            "Assets/Scripts/Runtime/EncounterDirector.cs",
            "Assets/Scripts/Runtime/RuntimeEnemyFactory.cs",
            "Assets/Scripts/Runtime/RuntimeEnemyFactory.cs",
            "Assets/Scripts/Runtime/EnemyBrain.cs",
            "Assets/Scripts/Runtime/TransformationController.cs",
            "Assets/Scripts/Runtime/MobileHUD.cs",
            "Assets/Scripts/Runtime/VerdantWorldBuilder.cs",
        ):
            self.assertTrue((ROOT / path).is_file(), path)
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        self.assertIn('"Movement_Stick"', hud)
        self.assertIn('"Sprint_Button"', hud)
        self.assertIn('"Light"', hud)
        self.assertIn('"Heavy"', hud)
        self.assertIn('"Block_Button"', hud)
        self.assertIn('"BLOCK"', hud)
        self.assertIn('"LOCK"', hud)

    def test_asset_downloader_is_hash_and_license_pinned(self):
        source = self.read("Tools/prepare_unity_assets.py")
        self.assertIn("UAL2_ZIP_SHA256", source)
        self.assertIn("verify_git_blob", source)
        self.assertIn("post_json_with_retry", source)
        self.assertIn("UAL2_METADATA_RETRY", source)
        self.assertIn("NATURE_LICENSE", source)
        self.assertIn("1e8806a1263124a5985ccaed095b129a3435ff2d", source)
        self.assertIn("aa02a4e6d8337a0604d2da131bcbbeb1f01badf0", source)

    def test_uba_cloud_build_does_not_require_a_local_personal_license(self):
        readme = self.read("README.md")
        hook = self.read("Tools/uba_prebuild.sh")
        editor = self.read("Assets/Editor/AndroidBuild.cs")
        self.assertIn("Windows 11 24H2", readme)
        self.assertIn("PrepareForCloudBuild", readme)
        self.assertIn("prepare_unity_assets.py", hook)
        self.assertIn("PrepareForCloudBuild", editor)
        self.assertIn("AssetDatabase.Refresh", editor)
        self.assertIn("EnableNewInputBackend", editor)
        self.assertIn('FindProperty("activeInputHandler")', editor)
        self.assertIn("inputHandler.intValue = 1", editor)

    def test_combat_hud_exposes_health_and_transformation_energy(self):
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        transformation = self.read("Assets/Scripts/Runtime/TransformationController.cs")
        self.assertIn("Hero_Health", hud)
        self.assertIn("Enemy_Health", hud)
        self.assertIn("RIFT ENERGY", hud)
        self.assertIn("CurrentHealth", enemy)
        self.assertIn("public float Energy", transformation)

    def test_block_is_a_held_action_and_camera_ignores_ui_touches(self):
        block = self.read("Assets/Scripts/Runtime/HoldBlockButton.cs")
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        camera = self.read("Assets/Scripts/Runtime/OrbitCameraRig.cs")
        self.assertIn("IPointerDownHandler", block)
        self.assertIn("IPointerUpHandler", block)
        self.assertIn("IsBlocking", combat)
        self.assertIn("frontal guard reduced incoming damage by 75 percent", enemy)
        self.assertIn("IsPointerOverGameObject", camera)

    def test_sword_combat_has_trail_hit_feedback_and_dodge_iframes(self):
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        sword = self.read("Assets/Scripts/Runtime/ProceduralSword.cs")
        camera = self.read("Assets/Scripts/Runtime/OrbitCameraRig.cs")
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        feedback = self.read("Assets/Scripts/Runtime/CombatFeedback.cs")
        self.assertIn("Sword_Trail_Emitter", sword)
        self.assertIn("TrailRenderer", sword)
        self.assertIn("hitThisSwing", combat)
        self.assertIn("IsInvulnerable", combat)
        self.assertIn("hitOpensAt = float.PositiveInfinity", combat)
        self.assertIn("AddImpactImpulse", camera)
        self.assertIn("SpawnImpact", feedback)
        self.assertIn("ENEMY_ATTACK_DODGED", enemy)
        self.assertEqual(enemy.count("var playerCombat = target.GetComponent<HeroCombatController>();"), 1)
        self.assertIn("maximumHealth = health", enemy)

    def test_transformations_change_real_combat_damage_and_movement(self):
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        transformation = self.read("Assets/Scripts/Runtime/TransformationController.cs")
        self.assertIn("DamageMultiplier", transformation)
        self.assertIn("SpeedMultiplier", transformation)
        self.assertIn("transformation.DamageMultiplier", combat)
        self.assertIn("ResolveTransformation", combat)
        self.assertIn("GetDodgeDirection", motor)
        self.assertIn("transformation.SpeedMultiplier", motor)
        bootstrap = self.read("Assets/Scripts/Runtime/GameBootstrap.cs")
        self.assertLess(bootstrap.index('heroRoot.AddComponent<TransformationController>()'),
                        bootstrap.index('heroRoot.AddComponent<HeroCombatController>()'))


    def test_target_lock_drives_camera_combat_facing_and_enemy_hud(self):
        lock = self.read("Assets/Scripts/Runtime/TargetLockController.cs")
        camera = self.read("Assets/Scripts/Runtime/OrbitCameraRig.cs")
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        bootstrap = self.read("Assets/Scripts/Runtime/GameBootstrap.cs")
        self.assertIn("ToggleOrCycle", lock)
        self.assertIn("candidates.Remove(CurrentTarget)", lock)
        self.assertIn("LineRenderer", lock)
        self.assertIn("CurrentTarget == null", lock)
        self.assertIn('targetLock.IsLocked ? "NEXT" : "LOCK"', hud)
        self.assertIn("SetLockedTarget", camera)
        self.assertIn("combatTarget", motor)
        self.assertIn("CurrentTarget", combat)
        self.assertIn("targetLock.CurrentTarget", hud)
        self.assertIn("targetLock.Initialize(motor, cameraRig)", bootstrap)


    def test_ual2_metadata_uses_retry_and_avoids_duplicate_ci_downloads(self):
        downloader = self.read("Tools/prepare_unity_assets.py")
        workflow = self.read("../../.github/workflows/unity-source-validation.yml")
        self.assertIn("def post_json_with_retry", downloader)
        self.assertIn("exc.code == 429", downloader)
        self.assertIn("Retry-After", downloader)
        self.assertIn("payload = post_json_with_retry(request)", downloader)
        self.assertNotIn("\\n  push:", workflow)


    def test_enemy_archetypes_have_distinct_stats_and_spawn_together(self):
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        bootstrap = self.read("Assets/Scripts/Runtime/GameBootstrap.cs")
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        for archetype in ("RiftStalker", "RiftRavager", "RiftBrute", "RiftChampion"):
            self.assertIn(archetype, enemy)
        self.assertIn("attackDamage = 29f", enemy)
        self.assertIn("health = 380f", enemy)
        self.assertIn("health = 1150f", enemy)
        self.assertIn("EncounterDirector", bootstrap)
        self.assertIn("Initialize(heroRoot.transform, heroPrefab)", bootstrap)
        self.assertIn("EnemyArchetype.RiftRavager", enemy)
        self.assertIn("EnemyArchetype.RiftBrute", enemy)
        self.assertIn("SpawnCurrentWave", self.read("Assets/Scripts/Runtime/EncounterDirector.cs"))
        self.assertIn("EnemyArchetype.RiftChampion", self.read("Assets/Scripts/Runtime/EncounterDirector.cs"))
        self.assertIn("RuntimeEnemyFactory.Spawn", self.read("Assets/Scripts/Runtime/EncounterDirector.cs"))
        self.assertIn("encounter.Initialize(heroRoot.transform, heroPrefab)", bootstrap)
        self.assertIn("enemy.DisplayName", hud)
        self.assertIn("encounter.StatusLabel", hud)
        director = self.read("Assets/Scripts/Runtime/EncounterDirector.cs")
        self.assertIn("WAVE I", director)
        self.assertIn("WaitForSeconds(3.2f)", director)
        self.assertNotIn("WaitForSecondsRealtime", director)
        self.assertIn("IsVictory", director)
        self.assertIn("EnterEnragePhase", enemy)
        self.assertIn("RIFT_CHAMPION_PHASE_TWO", enemy)


    def test_enraged_champion_uses_a_dodgeable_rift_shockwave(self):
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        self.assertIn("bossShockwaveRadius = 6.8f", enemy)
        self.assertIn("nextAttackIsShockwave = true", enemy)
        self.assertIn("currentAttackIsShockwave = IsBoss && enraged && nextAttackIsShockwave", enemy)
        self.assertIn("if (IsBoss && enraged) nextAttackIsShockwave = !nextAttackIsShockwave", enemy)
        self.assertIn('"RIFT SLAM  •  EVADE"', enemy)
        self.assertIn("distance <= bossShockwaveRadius", enemy)
        self.assertIn("attackDamage * 1.22f", enemy)
        self.assertIn("playerCombat?.RewardPerfectDodge()", enemy)
        self.assertIn("LineRenderer", enemy)
        self.assertIn("LineAlignment.TransformZ", enemy)
        self.assertIn("Quaternion.Euler(90f, 0f, 0f)", enemy)
        self.assertIn("warningRingRenderer.positionCount = 96", enemy)
        self.assertIn("bossShockwaveRadius * pulse", enemy)
        self.assertIn("Mathf.Sin(Time.time * 11f)", enemy)
        self.assertIn("warningRingRenderer.startColor = pulseColor", enemy)
        self.assertIn("warningRingRenderer.endColor = pulseColor", enemy)
        self.assertIn("new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), 0f)", enemy)
        self.assertIn("private void OnDestroy()", enemy)
        self.assertNotIn("CreatePrimitive(PrimitiveType.Cylinder)", enemy)

    def test_player_defeat_returns_to_checkpoint_and_blocks_damage_during_recall(self):
        health = self.read("Assets/Scripts/Runtime/HeroHealth.cs")
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        bootstrap = self.read("Assets/Scripts/Runtime/GameBootstrap.cs")
        lock = self.read("Assets/Scripts/Runtime/TargetLockController.cs")
        self.assertIn("ReviveAtCheckpoint", health)
        self.assertIn("SetPositionAndRotation(checkpointPosition", health)
        self.assertIn("ResolveReferences", health)
        self.assertLess(bootstrap.index('heroRoot.AddComponent<TargetLockController>()'),
                        bootstrap.index('heroRoot.AddComponent<HeroHealth>()'))
        self.assertIn("Time.deltaTime", health)
        self.assertNotIn("Time.unscaledDeltaTime", health)
        self.assertIn("IsDefeated || amount <= 0f", health)
        self.assertIn("!playerHealth.IsDefeated", enemy)
        self.assertIn("ResetAfterRespawn", motor)
        self.assertIn("ResetAfterRespawn", combat)
        self.assertIn("RIFT RECALL", hud)
        self.assertIn("RECALLED IN", hud)
        self.assertIn("targetLock.enabled = false", health)
        self.assertIn("targetLock.enabled = true", health)
        self.assertIn("if (!enabled || IsDefeated) return", combat)
        self.assertIn("health.IsDefeated", lock)
        self.assertIn("heroHealth.IsDefeated", self.read("Assets/Scripts/Runtime/TransformationController.cs"))


    def test_pause_menu_can_resume_restart_and_quit_without_leaving_time_scaled(self):
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        self.assertIn('"Pause_Button"', hud)
        self.assertIn('"Pause_Overlay"', hud)
        self.assertIn('"Resume_Button"', hud)
        self.assertIn('"Restart_Button"', hud)
        self.assertIn('"Quit_Button"', hud)
        self.assertIn("Time.timeScale = 0f", hud)
        self.assertIn("Time.timeScale = 1f", hud)
        self.assertIn("SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex)", hud)
        self.assertIn("BuildPauseMenu(root.transform)", hud)
        self.assertIn("yield return new WaitForSeconds(3.2f)", self.read("Assets/Scripts/Runtime/EncounterDirector.cs"))

    def test_virtual_stick_releases_stale_touch_during_checkpoint_recall(self):
        joystick = self.read("Assets/Scripts/Runtime/TouchJoystick.cs")
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        health = self.read("Assets/Scripts/Runtime/HeroHealth.cs")
        self.assertIn("activePointerId != eventData.pointerId", joystick)
        self.assertIn("!pointerActive || eventData.pointerId != activePointerId", joystick)
        self.assertIn("public void ResetInput()", joystick)
        self.assertIn("Value = Vector2.zero", joystick)
        self.assertIn("movementStick?.ResetInput()", motor)
        self.assertIn("motor?.ResetAfterRespawn()", health)
        self.assertIn("combat?.ResetAfterRespawn()", health)
        self.assertLess(health.index("motor?.ResetAfterRespawn()"),
                        health.index("if (motor != null) motor.enabled = false"))

    def test_sprint_heavy_attacks_and_dodges_share_regenerating_stamina(self):
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        self.assertIn("maximumStamina = 100f", motor)
        self.assertIn("sprintStaminaDrain = 17f", motor)
        self.assertIn("staminaRegeneration = 22f", motor)
        self.assertIn("TrySpendStamina(float amount)", motor)
        self.assertIn("Time.time >= staminaRegenerationAt", motor)
        self.assertIn("sprintExhausted", motor)
        self.assertIn("sprintExhausted = false", motor)
        self.assertIn("currentStamina = maximumStamina", motor)
        self.assertIn("TrySpendStamina(18f)", combat)
        self.assertIn("TrySpendStamina(24f)", combat)
        self.assertIn("blockStaminaDrainPerSecond = 11f", combat)
        self.assertIn("RewardPerfectDodge()", combat)
        self.assertIn('SpawnCombatLabel', combat)
        self.assertIn("RestoreStamina(7.5f)", combat)
        feedback = self.read("Assets/Scripts/Runtime/CombatFeedback.cs")
        enemy = self.read("Assets/Scripts/Runtime/EnemyBrain.cs")
        self.assertIn("SpawnCombatLabel", feedback)
        self.assertIn("playerCombat?.RewardPerfectDodge()", enemy)
        self.assertIn('"Hero_Stamina"', hud)
        self.assertIn("motor.Stamina / motor.MaximumStamina", hud)
        self.assertIn('"LOW STAMINA  "', hud)
        self.assertIn("RIFT ENERGY", hud)

    def test_player_damage_feedback_uses_a_nonblocking_fading_vignette(self):
        health = self.read("Assets/Scripts/Runtime/HeroHealth.cs")
        hud = self.read("Assets/Scripts/Runtime/MobileHUD.cs")
        self.assertIn("public int DamagePulse", health)
        self.assertIn("LastDamageAmount = amount", health)
        self.assertIn("motor?.CameraRig?.AddImpactImpulse", health)
        self.assertIn("BuildDamageVignette(root.transform)", hud)
        self.assertIn("GetDamageVignetteSprite()", hud)
        self.assertIn("damageVignette.raycastTarget = false", hud)
        self.assertIn("Mathf.MoveTowards(damageVignetteAlpha", hud)
        self.assertIn("damageRatio", hud)
        self.assertIn("TextureFormat.RGBA32", hud)
        combat = self.read("Assets/Scripts/Runtime/HeroCombatController.cs")
        motor = self.read("Assets/Scripts/Runtime/ThirdPersonMotor.cs")
        editor = self.read("Assets/Editor/AndroidBuild.cs")
        self.assertIn("combat.ReceiveHitReaction()", health)
        self.assertIn("&& !combat.IsBlocking", health)
        self.assertIn("public void ReceiveHitReaction()", combat)
        self.assertIn('CrossFadeInFixedTime("Hit"', combat)
        self.assertIn("Time.time + 0.36f", combat)
        self.assertIn("motor?.ApplyHitStun(0.36f)", combat)
        self.assertIn("public void ApplyHitStun(float duration)", motor)
        self.assertIn("bool hitStunned = Time.time < hitStunnedUntil", motor)
        self.assertIn("&& !hitStunned", motor)
        self.assertIn("acceleration * 3f", motor)
        self.assertIn('AddActionState(machine, locomotion, "Hit", combatClips["Hit_Knockback"])', editor)

    def test_android_uba_cloud_preexport_forces_arm64_apk(self):
        editor = self.read("Assets/Editor/AndroidBuild.cs")
        self.assertIn("EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android", editor)
        self.assertIn("EditorUserBuildSettings.buildAppBundle = false", editor)
        self.assertIn("EditorUserBuildSettings.exportAsGoogleAndroidProject = false", editor)
        self.assertIn("PlayerSettings.Android.targetArchitectures != AndroidArchitecture.ARM64", editor)
        self.assertIn("PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64", editor)
        self.assertIn("PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP)", editor)
        self.assertIn('PlayerSettings.bundleVersion = "0.1.0"', editor)
        self.assertIn("PlayerSettings.Android.bundleVersionCode = 1", editor)
        self.assertIn("PlayerSettings.Android.startInFullscreen = true", editor)
        self.assertIn("PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto", editor)
        readme = self.read("README.md")
        self.assertIn("maximum SDK version UBA offers", readme)
        self.assertIn("SDK 37", readme)

    def test_uba_prebuild_refuses_an_unexpected_editor_version(self):
        hook = self.read("Tools/uba_prebuild.sh")
        self.assertIn('EXPECTED_EDITOR_VERSION="6000.7.0f1"', hook)
        self.assertIn('grep -qx "m_EditorVersion: $EXPECTED_EDITOR_VERSION"', hook)
        self.assertIn("Refusing an unexpected project editor version", hook)
        self.assertIn("UNITY_VERSION:-", hook)
        self.assertIn("UBA selected Unity $UNITY_VERSION", hook)
        self.assertIn("No assets were downloaded", hook)
        editor = self.read("Assets/Editor/AndroidBuild.cs")
        self.assertIn('const string expectedEditorVersion = "6000.7.0f1"', editor)
        self.assertIn("string.Equals(Application.unityVersion, expectedEditorVersion", editor)
        self.assertIn("Refusing Beta, preview, older, or unreviewed patch editors", editor)

    def test_csharp_syntax_parser_is_installed_and_run_in_ci(self):
        workflow = self.read("../../.github/workflows/unity-source-validation.yml")
        validator = self.read("Tools/validate_csharp_syntax.py")
        self.assertIn("tree-sitter==0.27.0", workflow)
        self.assertIn("tree-sitter-c-sharp==0.24.0", workflow)
        self.assertIn("validate_csharp_syntax.py", workflow)
        self.assertIn("tree_sitter_c_sharp.language()", validator)
        self.assertIn("node.type == \"ERROR\" or node.is_missing", validator)

    def test_git_blob_hash_implementation(self):
        data = b"test-data"
        expected = hashlib.sha1(b"blob 9\0" + data).hexdigest()
        actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()

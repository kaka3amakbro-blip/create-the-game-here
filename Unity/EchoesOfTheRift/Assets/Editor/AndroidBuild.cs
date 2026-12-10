#if UNITY_EDITOR
using System;
using System.IO;
using System.Linq;
using System.Reflection;
using EchoesOfTheRift;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.Build.Profile;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace EchoesOfTheRift.Editor
{
    public static class AndroidBuild
    {
        private const string HeroPath = "Assets/Downloaded/Character/night-striker.glb";
        private const string BaseAnimationPath = "Assets/Downloaded/Character/universal-animation-library.glb";
        private const string CombatAnimationPath = "Assets/Downloaded/Character/universal-animation-library-2.glb";
        private const string HeroPrefabPath = "Assets/Resources/Prefabs/EchoesHero.prefab";
        private const string ControllerPath = "Assets/Generated/Animations/EchoesHero.controller";
        private const string AvatarPath = "Assets/Generated/Animations/EchoesHero.avatar";
        private const string ScenePath = "Assets/Scenes/EchoesOfTheRift.unity";

        [MenuItem("Echoes of the Rift/Validate and Build Android APK")]
        public static void BuildDebug()
        {
            PrepareProject();

            Directory.CreateDirectory("build");
            string output = Path.GetFullPath("build/echoes-of-the-rift-unity.apk");
            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = output,
                target = BuildTarget.Android,
                options = BuildOptions.None
            };
            BuildReport report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != BuildResult.Succeeded)
                throw new BuildFailedException("Android APK build failed: " + report.summary.result
                    + ", errors=" + report.summary.totalErrors);

            Debug.Log("ECHOES_UNITY_ANDROID_APK_OK path=" + output
                + " size=" + new FileInfo(output).Length
                + " result=" + report.summary.result);
        }

        // Configure this method as Unity Build Automation's Pre-export Method.
        // It prepares the scene and verified imported assets before UBA builds the Player.
        public static void PrepareForCloudBuild()
        {
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
                throw new BuildFailedException("ECHOES requires an Android UBA target. Active target: "
                    + EditorUserBuildSettings.activeBuildTarget);

            PrepareProject();
            EditorUserBuildSettings.buildAppBundle = false;
            EditorUserBuildSettings.exportAsGoogleAndroidProject = false;
            if (PlayerSettings.Android.targetArchitectures != AndroidArchitecture.ARM64)
                throw new BuildFailedException("ECHOES Android builds must target ARM64 only.");

            Debug.Log("ECHOES_UNITY_CLOUD_PREEXPORT_READY: Android ARM64 APK export selected; verified assets and startup scene are prepared.");
        }

        private static void PrepareProject()
        {
            const string expectedEditorVersion = "6000.7.0f1";
            if (!string.Equals(Application.unityVersion, expectedEditorVersion, StringComparison.Ordinal))
                throw new BuildFailedException("This cloud build is pinned to Unity " + expectedEditorVersion
                    + ". Refusing Beta, preview, older, or unreviewed patch editors. Current editor: "
                    + Application.unityVersion);

            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            ConfigureProject();
            ValidatePackagesAndAssets();
            BuildHeroPrefab();
            BuildNaturePrefabs();
            BuildStartupScene();
        }


        private static void EnableNewInputBackend()
        {
            var profileType = typeof(BuildProfile);
            var globalSettingsField = profileType.GetField("s_GlobalPlayerSettings",
                BindingFlags.Static | BindingFlags.NonPublic);
            if (globalSettingsField == null)
                throw new BuildFailedException("Unity Build Profile global PlayerSettings could not be located.");

            var playerSettings = globalSettingsField.GetValue(null) as PlayerSettings;
            var activeProfile = BuildProfile.GetActiveBuildProfile();
            if (activeProfile != null)
            {
                var overrideField = profileType.GetField("m_PlayerSettings",
                    BindingFlags.Instance | BindingFlags.NonPublic);
                if (overrideField == null)
                    throw new BuildFailedException("Unity Build Profile PlayerSettings override could not be located.");

                var profileSettings = overrideField.GetValue(activeProfile) as PlayerSettings;
                if (profileSettings != null) playerSettings = profileSettings;
            }

            if (playerSettings == null)
                throw new BuildFailedException("Unity did not expose the active PlayerSettings object.");

            var serializedSettings = new SerializedObject(playerSettings);
            var inputHandler = serializedSettings.FindProperty("activeInputHandler");
            if (inputHandler == null)
                throw new BuildFailedException("PlayerSettings.activeInputHandler is unavailable in this Unity editor version.");

            // 0 = legacy input manager, 1 = Input System package, 2 = both.
            inputHandler.intValue = 1;
            serializedSettings.ApplyModifiedProperties();
            Debug.Log("ECHOES_INPUT_BACKEND_READY: active build profile uses Input System only (activeInputHandler=1).");
        }

        private static void ConfigureProject()
        {
            PlayerSettings.companyName = "Echoes of the Rift Studio";
            PlayerSettings.productName = "ECHOES OF THE RIFT";
            PlayerSettings.bundleVersion = "0.1.0";
            PlayerSettings.applicationIdentifier = "com.echoesoftherift.game";
            PlayerSettings.Android.bundleVersionCode = 1;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.colorSpace = ColorSpace.Linear;
            EnableNewInputBackend();
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
            PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto;
            PlayerSettings.Android.startInFullscreen = true;
            EditorUserBuildSettings.buildAppBundle = false;
            EditorUserBuildSettings.exportAsGoogleAndroidProject = false;
            PlayerSettings.stripEngineCode = true;
            PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.Android, ManagedStrippingLevel.Medium);

            var pipeline = GraphicsSettings.defaultRenderPipeline as UniversalRenderPipelineAsset;
            if (pipeline == null)
            {
                RequireFolder("Assets/Generated/Rendering");
                pipeline = UniversalRenderPipelineAsset.Create();
                if (pipeline == null)
                    throw new BuildFailedException("Unity could not create the Universal Render Pipeline asset.");
                AssetDatabase.CreateAsset(pipeline, "Assets/Generated/Rendering/EchoesMobileURP.asset");
                AssetDatabase.SaveAssets();
            }
            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
            pipeline.renderScale = 0.90f;
            pipeline.msaaSampleCount = 2;
            pipeline.shadowDistance = 42f;
        }

        private static void ValidatePackagesAndAssets()
        {
            RequireFolder("Assets/Generated/Animations");
            RequireFolder("Assets/Resources/Prefabs");
            RequireFolder("Assets/Resources/World");
            RequireFolder("Assets/Scenes");

            var hero = AssetDatabase.LoadAssetAtPath<GameObject>(HeroPath);
            if (hero == null)
                throw new BuildFailedException("GLTFast did not import the pinned hero GLB as a GameObject: " + HeroPath);

            var renderers = hero.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            int bones = renderers.SelectMany(x => x.bones).Where(x => x != null).Distinct().Count();
            if (renderers.Length == 0 || bones != 65)
                throw new BuildFailedException("Expected the imported 65-bone skinned hero; renderers="
                    + renderers.Length + ", uniqueBones=" + bones);

            Transform requiredRightHand = hero.GetComponentsInChildren<Transform>(true)
                .FirstOrDefault(x => string.Equals(x.name, "hand_r", StringComparison.OrdinalIgnoreCase));
            if (requiredRightHand == null)
                throw new BuildFailedException("The imported hero rig is missing the hand_r bone required for a correctly attached sword.");

            var baseClips = ReadAnimationClips(BaseAnimationPath);
            var combatClips = ReadAnimationClips(CombatAnimationPath);
            foreach (string name in new[] { "Idle", "Walk", "Jog_Fwd", "Sprint", "Jump", "Death01" })
                RequireClip(baseClips, name);
            foreach (string name in new[]
            {
                "Sword_Regular_A", "Sword_Regular_B", "Sword_Regular_C",
                "Sword_Heavy_Combo", "Sword_Block", "Sword_Dash", "Hit_Knockback"
            })
                RequireClip(combatClips, name);

            var a = combatClips["Sword_Regular_A"];
            var b = combatClips["Sword_Regular_B"];
            var c = combatClips["Sword_Regular_C"];
            if (a == b || b == c || a == c || a.length < 0.25f || b.length < 0.25f || c.length < 0.25f)
                throw new BuildFailedException("Combo A/B/C must be three distinct authored sword animation resources.");

            Debug.Log("ECHOES_UNITY_ASSET_VALIDATION_OK heroBones=65 baseClips=" + baseClips.Count
                + " combatClips=" + combatClips.Count + " distinctSwordLinks=3");
        }

        private static System.Collections.Generic.Dictionary<string, AnimationClip> ReadAnimationClips(string path)
        {
            if (!File.Exists(path))
                throw new BuildFailedException("Required animation source is missing: " + path);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            var result = new System.Collections.Generic.Dictionary<string, AnimationClip>(StringComparer.OrdinalIgnoreCase);
            foreach (var clip in AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>())
                if (!result.ContainsKey(clip.name)) result.Add(clip.name, clip);
            if (result.Count == 0)
                throw new BuildFailedException("GLTFast imported no AnimationClip sub-assets from " + path
                    + ". No fake animation fallback is allowed.");
            return result;
        }

        private static void RequireClip(System.Collections.Generic.Dictionary<string, AnimationClip> clips, string name)
        {
            if (!clips.ContainsKey(name))
                throw new BuildFailedException("Missing authored animation clip: " + name);
        }

        private static void BuildHeroPrefab()
        {
            var source = AssetDatabase.LoadAssetAtPath<GameObject>(HeroPath);
            var instance = PrefabUtility.InstantiatePrefab(source) as GameObject;
            if (instance == null) throw new BuildFailedException("Could not instantiate imported hero model.");

            try
            {
                instance.name = "EchoesHero_65Bone";
                var avatar = AvatarBuilder.BuildGenericAvatar(instance, "Armature");
                if (avatar == null || !avatar.isValid)
                    throw new BuildFailedException("Unity could not build a valid Generic Avatar for the shared Quaternius rig.");
                if (AssetDatabase.LoadAssetAtPath<Avatar>(AvatarPath) != null)
                    AssetDatabase.DeleteAsset(AvatarPath);
                AssetDatabase.CreateAsset(avatar, AvatarPath);

                var baseClips = ReadAnimationClips(BaseAnimationPath);
                var combatClips = ReadAnimationClips(CombatAnimationPath);
                var controller = BuildAnimatorController(baseClips, combatClips);
                var animator = instance.GetComponent<Animator>();
                if (animator == null) animator = instance.AddComponent<Animator>();
                animator.avatar = avatar;
                animator.runtimeAnimatorController = controller;
                animator.applyRootMotion = false;
                animator.cullingMode = AnimatorCullingMode.CullUpdateTransforms;

                PrefabUtility.SaveAsPrefabAsset(instance, HeroPrefabPath);
                Debug.Log("ECHOES_UNITY_HERO_PREFAB_OK path=" + HeroPrefabPath + " avatar=" + avatar.name);
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(instance);
            }
            AssetDatabase.SaveAssets();
        }

        private static AnimatorController BuildAnimatorController(
            System.Collections.Generic.Dictionary<string, AnimationClip> baseClips,
            System.Collections.Generic.Dictionary<string, AnimationClip> combatClips)
        {
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath) != null)
                AssetDatabase.DeleteAsset(ControllerPath);

            var controller = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);
            var machine = controller.layers[0].stateMachine;
            var locomotion = machine.AddState("Locomotion");
            var blend = new BlendTree
            {
                name = "Hero_Locomotion_1D",
                blendType = BlendTreeType.Simple1D,
                blendParameter = "MoveSpeed",
                useAutomaticThresholds = false
            };
            blend.AddChild(baseClips["Idle"], 0f);
            blend.AddChild(baseClips["Walk"], 0.55f);
            blend.AddChild(baseClips["Jog_Fwd"], 1.0f);
            blend.AddChild(baseClips["Sprint"], 1.7f);
            AssetDatabase.AddObjectToAsset(blend, controller);
            locomotion.motion = blend;
            machine.defaultState = locomotion;
            controller.AddParameter("MoveSpeed", AnimatorControllerParameterType.Float);
            controller.AddParameter("Grounded", AnimatorControllerParameterType.Bool);

            AddActionState(machine, locomotion, "Sword_Combo_A", combatClips["Sword_Regular_A"]);
            AddActionState(machine, locomotion, "Sword_Combo_B", combatClips["Sword_Regular_B"]);
            AddActionState(machine, locomotion, "Sword_Combo_C", combatClips["Sword_Regular_C"]);
            AddActionState(machine, locomotion, "Sword_Heavy", combatClips["Sword_Heavy_Combo"]);
            AddActionState(machine, locomotion, "Sword_Block", combatClips["Sword_Block"]);
            AddActionState(machine, locomotion, "Sword_Dash", combatClips["Sword_Dash"]);
            AddActionState(machine, locomotion, "Hit", combatClips["Hit_Knockback"]);
            AddActionState(machine, locomotion, "Jump", baseClips["Jump"]);
            AddActionState(machine, locomotion, "Death", baseClips["Death01"]);
            EditorUtility.SetDirty(controller);
            AssetDatabase.SaveAssets();
            return controller;
        }

        private static void AddActionState(AnimatorStateMachine machine, AnimatorState locomotion,
            string stateName, AnimationClip clip)
        {
            var state = machine.AddState(stateName);
            state.motion = clip;
            var exit = state.AddTransition(locomotion);
            exit.hasExitTime = true;
            exit.exitTime = 0.96f;
            exit.duration = 0.075f;
            exit.canTransitionToSelf = false;
        }

        private static void BuildNaturePrefabs()
        {
            string[] names =
            {
                "CommonTree_1", "CommonTree_2", "CommonTree_3", "Pine_1", "Pine_2",
                "TwistedTree_1", "TwistedTree_2", "Bush_Common", "Bush_Common_Flowers",
                "Fern_1", "Flower_3_Group", "Flower_4_Group", "Rock_Medium_1",
                "Rock_Medium_2", "Mushroom_Common"
            };
            foreach (string name in names)
            {
                string sourcePath = "Assets/Downloaded/Nature/" + name + ".gltf";
                var source = AssetDatabase.LoadAssetAtPath<GameObject>(sourcePath);
                if (source == null)
                    throw new BuildFailedException("GLTFast did not import required nature asset: " + sourcePath);
                string prefabPath = "Assets/Resources/World/" + name + ".prefab";
                var instance = PrefabUtility.InstantiatePrefab(source) as GameObject;
                if (instance == null) throw new BuildFailedException("Could not instantiate nature model " + name);
                try { PrefabUtility.SaveAsPrefabAsset(instance, prefabPath); }
                finally { UnityEngine.Object.DestroyImmediate(instance); }
            }
            AssetDatabase.SaveAssets();
            Debug.Log("ECHOES_UNITY_NATURE_PREFABS_OK count=" + names.Length);
        }

        private static void BuildStartupScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var bootstrap = new GameObject("ECHOES_OF_THE_RIFT_BOOTSTRAP");
            bootstrap.AddComponent<GameBootstrap>();
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
        }

        private static void RequireFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            string parent = Path.GetDirectoryName(path)?.Replace("\\", "/");
            string name = Path.GetFileName(path);
            if (!string.IsNullOrEmpty(parent) && !AssetDatabase.IsValidFolder(parent))
                RequireFolder(parent);
            AssetDatabase.CreateFolder(parent, name);
        }
    }
}
#endif

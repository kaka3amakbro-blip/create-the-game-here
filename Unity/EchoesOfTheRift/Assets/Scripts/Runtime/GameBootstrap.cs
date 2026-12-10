using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class GameBootstrap : MonoBehaviour
    {
        private void Awake()
        {
            Application.targetFrameRate = 60;
            QualitySettings.vSyncCount = 0;
            Physics.gravity = new Vector3(0f, -22f, 0f);

            var world = new GameObject("Aetheria_Verdant_Reach");
            world.AddComponent<VerdantWorldBuilder>().Build();

            var light = new GameObject("Aetheria_Key_Light").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.25f;
            light.color = new Color(1f, 0.91f, 0.78f);
            light.transform.rotation = Quaternion.Euler(42f, -32f, 0f);
            light.shadows = LightShadows.Soft;

            var heroPrefab = Resources.Load<GameObject>("Prefabs/EchoesHero");
            if (heroPrefab == null)
            {
                Debug.LogError("Imported hero prefab is missing. The Android build must not use a capsule placeholder.");
                enabled = false;
                return;
            }

            var heroRoot = new GameObject("Hero_Controller");
            heroRoot.transform.position = new Vector3(0f, VerdantWorldBuilder.SampleHeight(0f, -22f) + 0.05f, -22f);
            var controller = heroRoot.AddComponent<CharacterController>();
            controller.height = 1.85f; controller.radius = 0.34f;
            controller.center = new Vector3(0f, 0.93f, 0f);

            var model = Instantiate(heroPrefab, heroRoot.transform, false);
            model.name = "Aetherian_Hero_65_Bone_Rig";
            model.transform.localPosition = Vector3.zero;
            model.transform.localRotation = Quaternion.identity;
            model.transform.localScale = Vector3.one * 1.08f;
            var animator = model.GetComponent<Animator>();
            if (animator == null) animator = model.AddComponent<Animator>();
            animator.applyRootMotion = false;
            Transform heroSword = ProceduralSword.AttachToHand(FindDeepChild(model.transform, "hand_r"));

            var cameraObject = new GameObject("Third_Person_Camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.fieldOfView = 58f; camera.nearClipPlane = 0.08f; camera.farClipPlane = 260f;
            cameraObject.AddComponent<AudioListener>();
            var cameraRig = cameraObject.AddComponent<OrbitCameraRig>();
            cameraRig.Initialize(heroRoot.transform, camera);

            var motor = heroRoot.AddComponent<ThirdPersonMotor>();
            motor.Initialize(model.transform, animator, cameraRig, null);
            heroRoot.AddComponent<HeroHealth>();
            var transformation = heroRoot.AddComponent<TransformationController>();
            var combat = heroRoot.AddComponent<HeroCombatController>();
            combat.Initialize(heroSword);

            SpawnEnemy(heroPrefab, heroRoot.transform, new Vector3(2.1f, 0f, -13.0f),
                EnemyArchetype.RiftStalker, 1.03f, new Color(0.66f, 0.26f, 0.28f));
            SpawnEnemy(heroPrefab, heroRoot.transform, new Vector3(-4.6f, 0f, -8.8f),
                EnemyArchetype.RiftRavager, 0.94f, new Color(0.72f, 0.34f, 0.18f));
            SpawnEnemy(heroPrefab, heroRoot.transform, new Vector3(5.0f, 0f, -5.0f),
                EnemyArchetype.RiftBrute, 1.30f, new Color(0.40f, 0.16f, 0.18f));

            var targetLock = heroRoot.AddComponent<TargetLockController>();
            targetLock.Initialize(motor, cameraRig);

            var hudRoot = new GameObject("HUD_Runtime");
            var hud = hudRoot.AddComponent<MobileHUD>();
            hud.Initialize(combat, transformation, targetLock);
            motor.Initialize(model.transform, animator, cameraRig, hud.MovementStick);

            cameraObject.transform.position = heroRoot.transform.position + new Vector3(0f, 3f, -5f);
            cameraObject.transform.LookAt(heroRoot.transform.position + Vector3.up * 1.4f);
            Debug.Log("ECHOES_OF_THE_RIFT_UNITY_VERTICAL_SLICE_READY: imported 65-bone hero, authored UAL2 sword clips, touch combat, enemy AI and Verdant Reach.");
        }

        private static EnemyBrain SpawnEnemy(GameObject heroPrefab, Transform target,
            Vector3 worldOffset, EnemyArchetype archetype, float visualScale, Color tint)
        {
            Vector3 position = target.position + worldOffset;
            position.y = VerdantWorldBuilder.SampleHeight(position.x, position.z) + 0.05f;

            var root = new GameObject(archetype + "_Controller");
            root.transform.position = position;
            root.transform.rotation = Quaternion.LookRotation(target.position - position);
            root.AddComponent<CharacterController>();

            var model = Instantiate(heroPrefab, root.transform, false);
            model.name = archetype + "_65_Bone_Rig";
            model.transform.localScale = Vector3.one * visualScale;
            var animator = model.GetComponent<Animator>();
            if (animator == null) animator = model.AddComponent<Animator>();
            animator.applyRootMotion = false;
            TintEnemy(model, tint);
            ProceduralSword.AttachToHand(FindDeepChild(model.transform, "hand_r"), true);

            var brain = root.AddComponent<EnemyBrain>();
            brain.Initialize(target, animator, archetype);
            Debug.Log("ECHOES_ENEMY_SPAWNED: " + archetype + " at " + position);
            return brain;
        }

        private static Transform FindDeepChild(Transform root, string target)
        {
            foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
                if (child.name == target) return child;
            return null;
        }

        private static void TintEnemy(GameObject root, Color tint)
        {
            foreach (var renderer in root.GetComponentsInChildren<Renderer>(true))
            {
                var block = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(block);
                block.SetColor("_BaseColor", tint);
                block.SetColor("_Color", tint);
                renderer.SetPropertyBlock(block);
            }
        }
    }
}

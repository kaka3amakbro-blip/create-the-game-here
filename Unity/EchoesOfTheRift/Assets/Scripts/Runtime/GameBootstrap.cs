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
            var transformation = heroRoot.AddComponent<TransformationController>();
            var combat = heroRoot.AddComponent<HeroCombatController>();
            combat.Initialize(heroSword);

            var encounterRoot = new GameObject("Encounter_Director");
            var encounter = encounterRoot.AddComponent<EncounterDirector>();
            encounter.Initialize(heroRoot.transform, heroPrefab);

            var targetLock = heroRoot.AddComponent<TargetLockController>();
            targetLock.Initialize(motor, cameraRig);
            var heroHealth = heroRoot.AddComponent<HeroHealth>();
            heroHealth.SetCheckpoint(heroRoot.transform.position, heroRoot.transform.rotation);

            var hudRoot = new GameObject("HUD_Runtime");
            var hud = hudRoot.AddComponent<MobileHUD>();
            hud.Initialize(combat, transformation, targetLock, encounter);
            motor.Initialize(model.transform, animator, cameraRig, hud.MovementStick);

            cameraObject.transform.position = heroRoot.transform.position + new Vector3(0f, 3f, -5f);
            cameraObject.transform.LookAt(heroRoot.transform.position + Vector3.up * 1.4f);
            Debug.Log("ECHOES_OF_THE_RIFT_UNITY_VERTICAL_SLICE_READY: imported 65-bone hero, authored UAL2 sword clips, touch combat, enemy AI and Verdant Reach.");
        }

        private static Transform FindDeepChild(Transform root, string target)
        {
            foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
                if (child.name == target) return child;
            return null;
        }

    }
}

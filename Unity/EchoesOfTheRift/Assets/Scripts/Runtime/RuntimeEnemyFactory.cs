using UnityEngine;

namespace EchoesOfTheRift
{
    public static class RuntimeEnemyFactory
    {
        public static EnemyBrain Spawn(GameObject heroPrefab, Transform target,
            Vector3 worldOffset, EnemyArchetype archetype)
        {
            Vector3 position = target.position + worldOffset;
            position.y = VerdantWorldBuilder.SampleHeight(position.x, position.z) + 0.05f;

            var root = new GameObject(archetype + "_Controller");
            root.transform.position = position;
            root.transform.rotation = Quaternion.LookRotation(target.position - position);
            root.AddComponent<CharacterController>();

            var model = Object.Instantiate(heroPrefab, root.transform, false);
            model.name = archetype + "_65_Bone_Rig";
            var animator = model.GetComponent<Animator>();
            if (animator == null) animator = model.AddComponent<Animator>();
            animator.applyRootMotion = false;

            var brain = root.AddComponent<EnemyBrain>();
            brain.Initialize(target, animator, archetype);
            model.transform.localScale = Vector3.one * brain.BodyScale;

            Color tint = GetTint(archetype);
            TintEnemy(model, tint);
            ProceduralSword.AttachToHand(FindDeepChild(model.transform, "hand_r"), true);

            Debug.Log("ECHOES_ENEMY_SPAWNED: " + archetype + " at " + position);
            return brain;
        }

        private static Color GetTint(EnemyArchetype archetype)
        {
            switch (archetype)
            {
                case EnemyArchetype.RiftRavager: return new Color(0.72f, 0.34f, 0.18f);
                case EnemyArchetype.RiftBrute: return new Color(0.40f, 0.16f, 0.18f);
                case EnemyArchetype.RiftChampion: return new Color(0.44f, 0.22f, 0.65f);
                default: return new Color(0.66f, 0.26f, 0.28f);
            }
        }

        private static Transform FindDeepChild(Transform root, string target)
        {
            foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
                if (string.Equals(child.name, target, System.StringComparison.OrdinalIgnoreCase))
                    return child;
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

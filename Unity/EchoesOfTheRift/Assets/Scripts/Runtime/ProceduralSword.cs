using UnityEngine;

namespace EchoesOfTheRift
{
    public static class ProceduralSword
    {
        public static Transform AttachToHand(Transform hand, bool enemyWeapon = false)
        {
            if (hand == null) return null;
            var root = new GameObject(enemyWeapon ? "Enemy_Rift_Sword" : "Hero_Rift_Sword").transform;
            root.SetParent(hand, false);
            root.localPosition = new Vector3(0.015f, -0.075f, 0.055f);
            root.localRotation = Quaternion.Euler(88f, 0f, 12f);
            Color metal = enemyWeapon ? new Color(0.32f, 0.12f, 0.18f) : new Color(0.58f, 0.72f, 0.82f);
            Color glow = enemyWeapon ? new Color(1f, 0.10f, 0.16f) : new Color(0.18f, 0.88f, 1f);
            CreateCylinder(root, "Grip", new Vector3(0f, 0.13f, 0f), new Vector3(0.027f, 0.17f, 0.027f), new Color(0.12f, 0.08f, 0.10f));
            CreateCylinder(root, "Pommel", new Vector3(0f, -0.045f, 0f), new Vector3(0.052f, 0.036f, 0.052f), metal);
            CreateBlade(root, metal);
            CreateCube(root, "Crossguard", new Vector3(0f, 0.34f, 0f), new Vector3(0.34f, 0.055f, 0.075f), metal);
            CreateCube(root, "EnergyFuller", new Vector3(0f, 0.77f, -0.036f), new Vector3(0.025f, 0.68f, 0.012f), glow, true);
            CreateSphere(root, "RiftGem", new Vector3(0f, 0.35f, -0.01f), Vector3.one * 0.075f, glow, true);
            CreateSwordTrail(root, glow);
            return root;
        }


        private static void CreateSwordTrail(Transform parent, Color color)
        {
            var emitter = new GameObject("Sword_Trail_Emitter").transform;
            emitter.SetParent(parent, false);
            emitter.localPosition = new Vector3(0f, 1.18f, -0.025f);
            emitter.localRotation = Quaternion.identity;

            var trail = emitter.gameObject.AddComponent<TrailRenderer>();
            trail.time = 0.24f;
            trail.minVertexDistance = 0.055f;
            trail.widthMultiplier = 0.16f;
            trail.widthCurve = new AnimationCurve(
                new Keyframe(0f, 0.08f),
                new Keyframe(0.18f, 1f),
                new Keyframe(0.72f, 0.52f),
                new Keyframe(1f, 0f));
            trail.alignment = LineAlignment.View;
            trail.textureMode = LineTextureMode.Stretch;
            trail.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            trail.receiveShadows = false;
            trail.emitting = false;

            var gradient = new Gradient();
            gradient.SetKeys(
                new[]
                {
                    new GradientColorKey(Color.white, 0f),
                    new GradientColorKey(color, 0.45f),
                    new GradientColorKey(color * 0.55f, 1f)
                },
                new[]
                {
                    new GradientAlphaKey(0.82f, 0f),
                    new GradientAlphaKey(0.62f, 0.65f),
                    new GradientAlphaKey(0f, 1f)
                });
            trail.colorGradient = gradient;

            Shader shader = Shader.Find("Universal Render Pipeline/Particles/Unlit")
                ?? Shader.Find("Particles/Standard Unlit")
                ?? Shader.Find("Unlit/Color");
            if (shader != null)
            {
                var material = new Material(shader);
                if (material.HasProperty("_BaseColor")) material.SetColor("_BaseColor", color);
                if (material.HasProperty("_Color")) material.SetColor("_Color", color);
                trail.sharedMaterial = material;
            }
        }

        private static void CreateBlade(Transform parent, Color color)
        {
            var mesh = new Mesh { name = "Tapered_Rift_Blade" };
            mesh.vertices = new[]
            {
                new Vector3(-0.075f, 0.34f, 0f), new Vector3(0.075f, 0.34f, 0f),
                new Vector3(-0.052f, 1.14f, 0f), new Vector3(0.052f, 1.14f, 0f),
                new Vector3(0f, 1.37f, 0f),
                new Vector3(-0.075f, 0.34f, -0.045f), new Vector3(0.075f, 0.34f, -0.045f),
                new Vector3(-0.052f, 1.14f, -0.045f), new Vector3(0.052f, 1.14f, -0.045f),
                new Vector3(0f, 1.37f, -0.045f)
            };
            mesh.triangles = new[]
            {
                0,2,1, 1,2,3, 2,4,3, 6,7,5, 7,8,5, 8,9,5,
                0,5,2, 2,5,7, 1,3,6, 3,8,6, 2,7,4, 4,7,9,
                0,1,5, 1,6,5, 3,4,8, 4,9,8
            };
            mesh.RecalculateNormals();
            var go = new GameObject("Forged_Tapered_Blade");
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = go.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = MakeMaterial(color, 0.82f, 0.28f, false);
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
        }

        private static void CreateCylinder(Transform parent, string name, Vector3 position, Vector3 scale, Color color)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            go.name = name; go.transform.SetParent(parent, false);
            go.transform.localPosition = position; go.transform.localScale = scale;
            SetMaterial(go, color, 0.35f, 0.6f); RemoveCollider(go);
        }

        private static void CreateCube(Transform parent, string name, Vector3 position, Vector3 scale, Color color, bool emissive = false)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name; go.transform.SetParent(parent, false);
            go.transform.localPosition = position; go.transform.localScale = scale;
            SetMaterial(go, color, emissive ? 0.1f : 0.8f, emissive ? 0.25f : 0.35f, emissive); RemoveCollider(go);
        }

        private static void CreateSphere(Transform parent, string name, Vector3 position, Vector3 scale, Color color, bool emissive)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            go.name = name; go.transform.SetParent(parent, false);
            go.transform.localPosition = position; go.transform.localScale = scale;
            SetMaterial(go, color, 0.1f, 0.15f, emissive); RemoveCollider(go);
        }

        private static void SetMaterial(GameObject go, Color color, float metallic, float smoothness, bool emission = false)
        {
            var renderer = go.GetComponent<Renderer>();
            if (renderer != null) renderer.sharedMaterial = MakeMaterial(color, metallic, smoothness, emission);
        }

        private static Material MakeMaterial(Color color, float metallic, float smoothness, bool emission)
        {
            Shader shader = Shader.Find("Universal Render Pipeline/Lit");
            if (shader == null) shader = Shader.Find("Standard");
            var material = new Material(shader) { color = color };
            if (material.HasProperty("_Metallic")) material.SetFloat("_Metallic", metallic);
            if (material.HasProperty("_Smoothness")) material.SetFloat("_Smoothness", smoothness);
            if (emission && material.HasProperty("_EmissionColor"))
            {
                material.EnableKeyword("_EMISSION");
                material.SetColor("_EmissionColor", color * 2.4f);
            }
            return material;
        }

        private static void RemoveCollider(GameObject go)
        {
            var collider = go.GetComponent<Collider>();
            if (collider != null) Object.Destroy(collider);
        }
    }
}

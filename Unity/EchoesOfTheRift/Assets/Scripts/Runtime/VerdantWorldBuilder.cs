using System;
using System.Collections.Generic;
using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class VerdantWorldBuilder : MonoBehaviour
    {
        private static readonly string[] TreeAssets =
        {
            "World/CommonTree_1", "World/CommonTree_2", "World/CommonTree_3",
            "World/Pine_1", "World/Pine_2", "World/TwistedTree_1", "World/TwistedTree_2"
        };
        private static readonly string[] DetailAssets =
        {
            "World/Bush_Common", "World/Bush_Common_Flowers", "World/Fern_1",
            "World/Flower_3_Group", "World/Flower_4_Group", "World/Rock_Medium_1",
            "World/Rock_Medium_2", "World/Mushroom_Common"
        };

        public void Build()
        {
            BuildTerrain();
            BuildRiverAndPath();
            ScatterNature(TreeAssets, 116, 18f, 58f, 1401, 0.75f, 1.6f);
            ScatterNature(DetailAssets, 112, 9f, 48f, 2083, 0.45f, 1.25f);
            BuildAncientShrine();
            RenderSettings.ambientLight = new Color(0.35f, 0.43f, 0.39f);
            RenderSettings.fog = true;
            RenderSettings.fogColor = new Color(0.36f, 0.48f, 0.43f);
            RenderSettings.fogDensity = 0.0035f;
        }

        public static float SampleHeight(float px, float pz)
        {
            float broad = Mathf.PerlinNoise((px + 250f) * 0.018f, (pz + 100f) * 0.018f);
            float detail = Mathf.PerlinNoise((px + 800f) * 0.065f, (pz + 320f) * 0.065f);
            float height = Mathf.Pow(broad, 1.8f) * 4.5f + detail * 0.28f;
            float pathCut = Mathf.Abs(px - Mathf.Sin(pz * 0.035f) * 5f);
            return Mathf.Lerp(height, 0.2f, Mathf.InverseLerp(7f, 2f, pathCut) * 0.7f);
        }

        private void BuildTerrain()
        {
            const int size = 100;
            const float step = 2.5f;
            var vertices = new Vector3[(size + 1) * (size + 1)];
            var uv = new Vector2[vertices.Length];
            var colors = new Color[vertices.Length];
            var triangles = new int[size * size * 6];
            int vi = 0;
            for (int z = 0; z <= size; z++)
            for (int x = 0; x <= size; x++)
            {
                float px = (x - size * 0.5f) * step;
                float pz = (z - size * 0.5f) * step;
                float broad = Mathf.PerlinNoise((px + 250f) * 0.018f, (pz + 100f) * 0.018f);
                float detail = Mathf.PerlinNoise((px + 800f) * 0.065f, (pz + 320f) * 0.065f);
                float height = Mathf.Pow(broad, 1.8f) * 4.5f + detail * 0.28f;
                float pathCut = Mathf.Abs(px - Mathf.Sin(pz * 0.035f) * 5f);
                height = Mathf.Lerp(height, 0.2f, Mathf.InverseLerp(7f, 2f, pathCut) * 0.7f);
                vertices[vi] = new Vector3(px, height, pz);
                uv[vi] = new Vector2(x / (float)size, z / (float)size);
                float shade = Mathf.InverseLerp(0.0f, 5.3f, height);
                colors[vi] = Color.Lerp(new Color(0.20f, 0.31f, 0.20f), new Color(0.38f, 0.43f, 0.29f), shade);
                vi++;
            }
            int ti = 0;
            for (int z = 0; z < size; z++)
            for (int x = 0; x < size; x++)
            {
                int a = z * (size + 1) + x;
                int b = a + 1;
                int c = a + size + 1;
                int d = c + 1;
                triangles[ti++] = a; triangles[ti++] = c; triangles[ti++] = b;
                triangles[ti++] = b; triangles[ti++] = c; triangles[ti++] = d;
            }
            var mesh = new Mesh { name = "Verdant_Reach_Terrain", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.vertices = vertices; mesh.uv = uv; mesh.colors = colors; mesh.triangles = triangles;
            mesh.RecalculateNormals(); mesh.RecalculateBounds();
            var terrain = new GameObject("Verdant_Reach_Terrain");
            terrain.transform.SetParent(transform, false);
            terrain.AddComponent<MeshFilter>().sharedMesh = mesh;
            terrain.AddComponent<MeshRenderer>().sharedMaterial = MakeMaterial(new Color(0.31f, 0.39f, 0.27f), 0.0f, 0.05f);
            terrain.AddComponent<MeshCollider>().sharedMesh = mesh;
        }

        private void BuildRiverAndPath()
        {
            var river = GameObject.CreatePrimitive(PrimitiveType.Cube);
            river.name = "Riftfall_River";
            river.transform.SetParent(transform, false);
            river.transform.position = new Vector3(13f, 0.15f, 2f);
            river.transform.localScale = new Vector3(8.5f, 0.16f, 125f);
            river.GetComponent<Renderer>().material = MakeMaterial(new Color(0.10f, 0.48f, 0.62f), 0.2f, 0.78f);
            Destroy(river.GetComponent<Collider>());

            for (int i = 0; i < 34; i++)
            {
                float z = -42f + i * 2.5f;
                float x = Mathf.Sin(z * 0.035f) * 5f;
                var stone = GameObject.CreatePrimitive(PrimitiveType.Cube);
                stone.name = "Ancient_Path_Stone";
                stone.transform.SetParent(transform, false);
                stone.transform.position = new Vector3(x, 0.55f, z);
                stone.transform.rotation = Quaternion.Euler(0f, Mathf.Sin(z) * 3f, 0f);
                stone.transform.localScale = new Vector3(3.4f, 0.42f, 2.1f);
                stone.GetComponent<Renderer>().material = MakeMaterial(new Color(0.37f, 0.39f, 0.35f), 0.05f, 0.18f);
            }
        }

        private void ScatterNature(string[] paths, int count, float minRadius, float maxRadius,
            int seed, float minScale, float maxScale)
        {
            var prefabs = new List<GameObject>();
            foreach (string path in paths)
            {
                var prefab = Resources.Load<GameObject>(path);
                if (prefab != null) prefabs.Add(prefab);
            }
            if (prefabs.Count == 0)
            {
                Debug.LogWarning("No imported Quaternius world prefabs were found for " + string.Join(", ", paths));
                return;
            }
            var random = new System.Random(seed);
            for (int i = 0; i < count; i++)
            {
                float angle = (float)random.NextDouble() * Mathf.PI * 2f;
                float radius = Mathf.Lerp(minRadius, maxRadius, (float)random.NextDouble());
                float x = Mathf.Cos(angle) * radius;
                float z = Mathf.Sin(angle) * radius;
                Vector3 position = new Vector3(x, SampleHeight(x, z), z);
                if (Mathf.Abs(position.x - Mathf.Sin(position.z * 0.035f) * 5f) < 6.5f) continue;
                if (Mathf.Abs(position.x - 13f) < 7f) continue;
                var prefab = prefabs[random.Next(prefabs.Count)];
                var instance = Instantiate(prefab, position, Quaternion.Euler(0f, (float)random.NextDouble() * 360f, 0f), transform);
                float scale = Mathf.Lerp(minScale, maxScale, (float)random.NextDouble());
                instance.transform.localScale *= scale;
            }
        }

        private void BuildAncientShrine()
        {
            var root = new GameObject("Whispering_Grove_Shrine");
            root.transform.SetParent(transform, false);
            root.transform.position = new Vector3(-8f, SampleHeight(-8f, 12f), 12f);
            var plinth = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            plinth.transform.SetParent(root.transform, false);
            plinth.transform.localPosition = new Vector3(0f, 0.75f, 0f);
            plinth.transform.localScale = new Vector3(3.2f, 0.7f, 3.2f);
            plinth.GetComponent<Renderer>().material = MakeMaterial(new Color(0.29f, 0.31f, 0.30f), 0.12f, 0.4f);
            var crystal = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            crystal.name = "Rift_Crystal";
            crystal.transform.SetParent(root.transform, false);
            crystal.transform.localPosition = new Vector3(0f, 2.9f, 0f);
            crystal.transform.localRotation = Quaternion.Euler(0f, 45f, 45f);
            crystal.transform.localScale = new Vector3(0.8f, 1.6f, 0.8f);
            var mat = MakeMaterial(new Color(0.20f, 0.85f, 1f), 0.1f, 0.15f);
            mat.EnableKeyword("_EMISSION"); mat.SetColor("_EmissionColor", new Color(0.13f, 0.8f, 1f) * 2.3f);
            crystal.GetComponent<Renderer>().material = mat;
            Destroy(crystal.GetComponent<Collider>());
        }

        private static Material MakeMaterial(Color color, float metallic, float smoothness)
        {
            Shader shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            var material = new Material(shader) { color = color };
            if (material.HasProperty("_Metallic")) material.SetFloat("_Metallic", metallic);
            if (material.HasProperty("_Smoothness")) material.SetFloat("_Smoothness", smoothness);
            return material;
        }
    }
}

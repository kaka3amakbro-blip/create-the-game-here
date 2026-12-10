using UnityEngine;

namespace EchoesOfTheRift
{
    public static class CombatFeedback
    {
        private static Material sharedSparkMaterial;

        public static void SpawnImpact(Vector3 position, Vector3 direction, float damage, bool heavy)
        {
            Color energy = heavy
                ? new Color(1f, 0.62f, 0.20f, 1f)
                : new Color(0.22f, 0.88f, 1f, 1f);

            var impact = new GameObject(heavy ? "Heavy_Sword_Impact" : "Sword_Impact");
            impact.transform.position = position;
            if (direction.sqrMagnitude > 0.001f)
                impact.transform.rotation = Quaternion.LookRotation(direction.normalized, Vector3.up);

            var particles = impact.AddComponent<ParticleSystem>();
            var main = particles.main;
            main.duration = 0.35f;
            main.loop = false;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.startLifetime = new ParticleSystem.MinMaxCurve(0.20f, heavy ? 0.54f : 0.42f);
            main.startSpeed = heavy ? new ParticleSystem.MinMaxCurve(3.8f, 6.2f) : new ParticleSystem.MinMaxCurve(2.4f, 4.3f);
            main.startSize = heavy ? new ParticleSystem.MinMaxCurve(0.075f, 0.17f) : new ParticleSystem.MinMaxCurve(0.045f, 0.11f);
            main.startColor = energy;
            main.gravityModifier = 0.18f;
            var emission = particles.emission;
            emission.rateOverTime = 0f;
            emission.SetBursts(new[] { new ParticleSystem.Burst(0f, (short)(heavy ? 24 : 14)) });
            var shape = particles.shape;
            shape.shapeType = ParticleSystemShapeType.Sphere;
            shape.radius = heavy ? 0.20f : 0.12f;
            var renderer = particles.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode = ParticleSystemRenderMode.Billboard;
            renderer.sharedMaterial = GetSparkMaterial();
            particles.Play(true);
            Object.Destroy(impact, 0.9f);

            SpawnDamageNumber(position + Vector3.up * 0.22f, damage, energy, heavy);
        }

        private static Material GetSparkMaterial()
        {
            if (sharedSparkMaterial != null) return sharedSparkMaterial;
            Shader shader = Shader.Find("Universal Render Pipeline/Particles/Unlit")
                ?? Shader.Find("Particles/Standard Unlit")
                ?? Shader.Find("Unlit/Color");
            if (shader == null) return null;
            sharedSparkMaterial = new Material(shader);
            return sharedSparkMaterial;
        }

        public static void SpawnCombatLabel(Vector3 position, string message, Color color)
        {
            var popup = new GameObject("Combat_Feedback_Label");
            popup.transform.position = position;
            var text = popup.AddComponent<TextMesh>();
            text.text = message;
            text.anchor = TextAnchor.MiddleCenter;
            text.alignment = TextAlignment.Center;
            text.fontSize = 54;
            text.characterSize = 0.075f;
            text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            text.color = color;
            popup.AddComponent<DamageNumberFloat>().Initialize(text, 0.82f);
            Object.Destroy(popup, 1f);
        }

        private static void SpawnDamageNumber(Vector3 position, float damage, Color color, bool heavy)
        {
            var popup = new GameObject("Damage_Number");
            popup.transform.position = position;
            var text = popup.AddComponent<TextMesh>();
            text.text = Mathf.RoundToInt(damage).ToString();
            text.anchor = TextAnchor.MiddleCenter;
            text.alignment = TextAlignment.Center;
            text.fontSize = 56;
            text.characterSize = heavy ? 0.085f : 0.068f;
            text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            text.color = color;
            popup.AddComponent<DamageNumberFloat>().Initialize(text, heavy ? 0.95f : 0.72f);
            Object.Destroy(popup, 1.15f);
        }
    }

    public sealed class DamageNumberFloat : MonoBehaviour
    {
        private TextMesh label;
        private float lifetime;
        private float startLifetime;
        private Camera targetCamera;

        public void Initialize(TextMesh text, float duration)
        {
            label = text;
            lifetime = duration;
            startLifetime = duration;
            targetCamera = Camera.main;
        }

        private void Update()
        {
            if (label == null) return;
            lifetime -= Time.deltaTime;
            transform.position += Vector3.up * (Time.deltaTime * 0.82f);
            if (targetCamera == null) targetCamera = Camera.main;
            if (targetCamera != null)
                transform.rotation = Quaternion.LookRotation(
                    targetCamera.transform.position - transform.position, targetCamera.transform.up);

            Color color = label.color;
            color.a = Mathf.Clamp01(lifetime / Mathf.Max(0.01f, startLifetime * 0.35f));
            label.color = color;
        }
    }
}

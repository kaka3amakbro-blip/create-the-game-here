using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class TransformationController : MonoBehaviour
    {
        [System.Serializable]
        private struct FormProfile
        {
            public string displayName;
            public Color aura;
            public float duration;
            public float damage;
            public float radius;
        }

        [SerializeField] private FormProfile[] forms;
        [SerializeField] private float energy = 100f;
        [SerializeField] private int unlockedForms = 1;
        private float activeUntil;
        private int activeForm = -1;
        public float Energy => energy;
        public string ActiveFormName => activeForm >= 0 ? forms[activeForm].displayName : string.Empty;
        public float DamageMultiplier => activeForm < 0 ? 1f : 1.18f + activeForm * 0.12f;
        public float SpeedMultiplier => activeForm < 0 ? 1f : 1.08f + activeForm * 0.035f;
        private GameObject auraObject;
        private ParticleSystem auraParticles;

        private void Awake()
        {
            forms = new[]
            {
                new FormProfile { displayName = "Rift Awakening", aura = new Color(0.12f, 0.82f, 1f), duration = 12f, damage = 58f, radius = 5.2f },
                new FormProfile { displayName = "Wildheart Ascension", aura = new Color(0.28f, 1f, 0.45f), duration = 14f, damage = 82f, radius = 6f },
                new FormProfile { displayName = "Astral Ascendant", aura = new Color(0.72f, 0.48f, 1f), duration = 16f, damage = 105f, radius = 6.8f },
                new FormProfile { displayName = "Rift Sovereign", aura = new Color(1f, 0.38f, 0.12f), duration = 18f, damage = 145f, radius = 7.5f }
            };
            CreateAura();
        }

        private void Update()
        {
            if (activeForm >= 0 && Time.time >= activeUntil)
            {
                activeForm = -1;
                if (auraObject != null) auraObject.SetActive(false);
            }
            if (activeForm < 0) energy = Mathf.Min(100f, energy + 4f * Time.deltaTime);
        }

        public void ActivateNextForm()
        {
            var heroHealth = GetComponent<HeroHealth>();
            if (heroHealth != null && heroHealth.IsDefeated) return;
            if (energy < 45f || activeForm >= 0) return;
            ActivateForm(Mathf.Clamp(unlockedForms - 1, 0, forms.Length - 1));
        }

        public void UnlockForm(int formIndex)
        {
            unlockedForms = Mathf.Clamp(Mathf.Max(unlockedForms, formIndex + 1), 1, forms.Length);
        }

        private void ActivateForm(int index)
        {
            FormProfile profile = forms[index];
            activeForm = index;
            activeUntil = Time.time + profile.duration;
            energy -= 45f;
            if (auraObject != null)
            {
                auraObject.SetActive(true);
                var main = auraParticles.main;
                main.startColor = profile.aura;
                auraParticles.Play(true);
            }
            Collider[] hits = Physics.OverlapSphere(transform.position, profile.radius);
            foreach (var hit in hits)
            {
                var enemy = hit.GetComponentInParent<EnemyBrain>();
                if (enemy != null && !enemy.IsDead)
                    enemy.TakeDamage(profile.damage, (enemy.transform.position - transform.position).normalized);
            }
            Debug.Log("Transformation activated: " + profile.displayName);
        }

        public void CastSignatureAbility()
        {
            var heroHealth = GetComponent<HeroHealth>();
            if (heroHealth != null && heroHealth.IsDefeated) return;
            if (activeForm < 0) ActivateNextForm();
        }

        private void CreateAura()
        {
            auraObject = new GameObject("Rift_Awakening_Aura");
            auraObject.transform.SetParent(transform, false);
            auraObject.transform.localPosition = Vector3.up * 0.8f;
            auraObject.SetActive(false);
            auraParticles = auraObject.AddComponent<ParticleSystem>();
            var main = auraParticles.main;
            main.loop = true;
            main.startLifetime = 0.9f;
            main.startSpeed = 1.25f;
            main.startSize = new ParticleSystem.MinMaxCurve(0.06f, 0.17f);
            main.startColor = new Color(0.12f, 0.82f, 1f);
            var emission = auraParticles.emission;
            emission.rateOverTime = 44f;
            var shape = auraParticles.shape;
            shape.shapeType = ParticleSystemShapeType.Cone;
            shape.angle = 22f;
            shape.radius = 0.45f;
            var renderer = auraParticles.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode = ParticleSystemRenderMode.Billboard;
            Shader particleShader = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            if (particleShader != null) renderer.material = new Material(particleShader);
        }
    }
}

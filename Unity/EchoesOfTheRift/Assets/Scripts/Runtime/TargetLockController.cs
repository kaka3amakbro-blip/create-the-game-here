using System.Collections.Generic;
using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class TargetLockController : MonoBehaviour
    {
        [SerializeField] private float acquisitionRadius = 22f;
        [SerializeField] private float releaseRadius = 28f;
        [SerializeField] private float maximumLockAngle = 105f;
        private ThirdPersonMotor motor;
        private OrbitCameraRig cameraRig;
        private EnemyBrain currentTarget;
        private Transform reticle;
        private static Material reticleMaterial;

        public EnemyBrain CurrentTarget => currentTarget != null && !currentTarget.IsDead ? currentTarget : null;
        public bool IsLocked => CurrentTarget != null;

        public void Initialize(ThirdPersonMotor playerMotor, OrbitCameraRig rig)
        {
            motor = playerMotor;
            cameraRig = rig;
        }

        private void Update()
        {
            if (currentTarget == null) return;
            if (CurrentTarget == null
                || Vector3.Distance(transform.position, currentTarget.transform.position) > releaseRadius)
                Unlock();
            else
                UpdateReticle();
        }

        public void ToggleOrCycle()
        {
            var health = GetComponent<HeroHealth>();
            if (!enabled || (health != null && health.IsDefeated)) return;
            if (CurrentTarget == null)
            {
                LockNearest();
                return;
            }

            var candidates = GetCandidates();
            candidates.Remove(CurrentTarget);
            if (candidates.Count == 0)
            {
                Unlock();
                return;
            }

            candidates.Sort((a, b) =>
                Vector3.SignedAngle(transform.forward,
                    a.transform.position - transform.position, Vector3.up)
                .CompareTo(Vector3.SignedAngle(transform.forward,
                    b.transform.position - transform.position, Vector3.up)));
            SetTarget(candidates[0]);
        }

        public void LockNearest()
        {
            var candidates = GetCandidates();
            if (candidates.Count == 0)
            {
                Unlock();
                return;
            }
            candidates.Sort((a, b) => Score(a).CompareTo(Score(b)));
            SetTarget(candidates[0]);
        }

        public void CycleTarget()
        {
            var candidates = GetCandidates();
            if (candidates.Count == 0)
            {
                Unlock();
                return;
            }

            candidates.Sort((a, b) =>
                Vector3.SignedAngle(transform.forward,
                    a.transform.position - transform.position, Vector3.up)
                .CompareTo(Vector3.SignedAngle(transform.forward,
                    b.transform.position - transform.position, Vector3.up)));

            int currentIndex = candidates.IndexOf(CurrentTarget);
            int nextIndex = currentIndex < 0 ? 0 : (currentIndex + 1) % candidates.Count;
            SetTarget(candidates[nextIndex]);
        }

        public void Unlock()
        {
            currentTarget = null;
            if (cameraRig != null) cameraRig.SetLockedTarget(null);
            if (motor != null) motor.SetCombatTarget(null);
            if (reticle != null)
            {
                Destroy(reticle.gameObject);
                reticle = null;
            }
        }

        private List<EnemyBrain> GetCandidates()
        {
            var result = new List<EnemyBrain>();
            foreach (var enemy in FindObjectsOfType<EnemyBrain>())
            {
                if (enemy == null || enemy.IsDead) continue;
                Vector3 direction = enemy.transform.position - transform.position;
                float distance = direction.magnitude;
                if (distance > acquisitionRadius || distance < 0.1f) continue;
                float angle = Vector3.Angle(transform.forward, direction);
                if (angle > maximumLockAngle) continue;
                result.Add(enemy);
            }
            return result;
        }

        private float Score(EnemyBrain enemy)
        {
            Vector3 direction = enemy.transform.position - transform.position;
            return direction.magnitude + Vector3.Angle(transform.forward, direction) * 0.035f;
        }

        private void SetTarget(EnemyBrain enemy)
        {
            currentTarget = enemy;
            if (cameraRig != null) cameraRig.SetLockedTarget(enemy.transform);
            if (motor != null) motor.SetCombatTarget(enemy.transform);
            CreateReticle();
            UpdateReticle();
        }

        private void CreateReticle()
        {
            if (reticle != null)
            {
                Destroy(reticle.gameObject);
                reticle = null;
            }

            if (currentTarget == null) return;
            var ring = new GameObject("Target_Lock_Ring");
            reticle = ring.transform;
            reticle.SetParent(currentTarget.transform, false);
            reticle.localPosition = new Vector3(0f, 0.055f, 0f);
            reticle.localRotation = Quaternion.identity;
            reticle.localScale = Vector3.one;

            var line = ring.AddComponent<LineRenderer>();
            line.useWorldSpace = false;
            line.loop = true;
            line.positionCount = 48;
            line.widthMultiplier = 0.042f;
            line.numCapVertices = 2;
            line.numCornerVertices = 2;
            line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            line.receiveShadows = false;
            for (int i = 0; i < line.positionCount; i++)
            {
                float angle = Mathf.PI * 2f * i / line.positionCount;
                line.SetPosition(i, new Vector3(Mathf.Cos(angle) * 0.58f, 0f, Mathf.Sin(angle) * 0.58f));
            }
            line.sharedMaterial = GetReticleMaterial();
            line.startColor = new Color(0.18f, 0.86f, 1f, 0.95f);
            line.endColor = new Color(0.18f, 0.86f, 1f, 0.95f);
        }

        private void UpdateReticle()
        {
            if (reticle == null || currentTarget == null) return;
            reticle.localPosition = new Vector3(0f, 0.045f, 0f);
            reticle.Rotate(Vector3.up, 105f * Time.deltaTime, Space.Self);
        }

        private static Material GetReticleMaterial()
        {
            if (reticleMaterial != null) return reticleMaterial;
            Shader shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            if (shader == null) return null;
            reticleMaterial = new Material(shader);
            Color cyan = new Color(0.18f, 0.86f, 1f);
            reticleMaterial.color = cyan;
            if (reticleMaterial.HasProperty("_EmissionColor"))
            {
                reticleMaterial.EnableKeyword("_EMISSION");
                reticleMaterial.SetColor("_EmissionColor", cyan * 1.8f);
            }
            return reticleMaterial;
        }

        private void OnDisable()
        {
            Unlock();
        }
    }
}

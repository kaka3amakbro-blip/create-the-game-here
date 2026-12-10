using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class HeroCombatController : MonoBehaviour
    {
        [SerializeField] private ThirdPersonMotor motor;
        [SerializeField] private Animator animator;
        [SerializeField] private float attackReach = 2.15f;
        [SerializeField] private float attackRadius = 0.46f;
        [SerializeField] private float lightDamage = 22f;
        [SerializeField] private float heavyDamage = 54f;
        [SerializeField] private float comboBufferOpenSeconds = 0.46f;
        [SerializeField] private float dodgeInvulnerabilitySeconds = 0.38f;
        [SerializeField, Min(0f)] private float blockStaminaDrainPerSecond = 11f;

        private readonly Collider[] hitBuffer = new Collider[32];
        private readonly HashSet<EnemyBrain> hitThisSwing = new HashSet<EnemyBrain>();
        private int comboIndex;
        private int queuedCombo;
        private float actionEndsAt;
        private float hitOpensAt;
        private float hitClosesAt;
        private float nextAttackAt;
        private float dodgeInvulnerableUntil;
        private bool actionActive;
        private bool isHeavyAttack;
        private float pendingDamage;
        private TrailRenderer swordTrail;
        private Transform swordTip;
        private TransformationController transformation;
        private TargetLockController targetLock;

        public bool IsBlocking { get; private set; }
        public bool IsInvulnerable => Time.time < dodgeInvulnerableUntil;
        private bool IsDefeated => GetComponent<HeroHealth>() != null && GetComponent<HeroHealth>().IsDefeated;

        private void Awake()
        {
            if (motor == null) motor = GetComponent<ThirdPersonMotor>();
            if (animator == null) animator = GetComponentInChildren<Animator>();
            ResolveTransformation();
        }

        private void ResolveTransformation()
        {
            if (transformation == null)
                transformation = GetComponent<TransformationController>();
            if (targetLock == null)
                targetLock = GetComponent<TargetLockController>();
        }

        public void Initialize(Transform swordRoot)
        {
            swordTrail = swordRoot != null ? swordRoot.GetComponentInChildren<TrailRenderer>(true) : null;
            swordTip = swordTrail != null ? swordTrail.transform : null;
            SetTrail(false);
        }

        private void Update()
        {
            if (IsBlocking && motor != null
                && !motor.TrySpendStamina(blockStaminaDrainPerSecond * Time.deltaTime))
                SetBlocking(false);

            if (IsBlocking && !actionActive && animator != null)
            {
                AnimatorStateInfo state = animator.GetCurrentAnimatorStateInfo(0);
                if (!state.IsName("Sword_Block") || state.normalizedTime >= 0.96f)
                    animator.CrossFadeInFixedTime("Sword_Block", 0.08f);
            }

            if (!actionActive) return;

            if (Time.time >= hitOpensAt && Time.time <= hitClosesAt)
                ApplyWeaponHit();

            if (Time.time < actionEndsAt) return;

            actionActive = false;
            SetTrail(false);
            if (queuedCombo > 0)
            {
                int next = queuedCombo;
                queuedCombo = 0;
                StartLightCombo(next);
            }
            else
            {
                motor?.EndAction();
                comboIndex = 0;
            }
        }

        public void LightAttack()
        {
            if (!enabled || IsDefeated) return;
            if (IsBlocking) SetBlocking(false);
            if (Time.time < nextAttackAt) return;

            if (actionActive)
            {
                if (comboIndex < 3 && Time.time >= actionEndsAt - comboBufferOpenSeconds)
                    queuedCombo = Mathf.Max(queuedCombo, comboIndex + 1);
                return;
            }

            StartLightCombo(1);
        }

        public void HeavyAttack()
        {
            if (!enabled || IsDefeated) return;
            if (actionActive || Time.time < nextAttackAt) return;
            if (motor != null && !motor.TrySpendStamina(18f)) return;
            if (IsBlocking) SetBlocking(false);
            comboIndex = 0;
            queuedCombo = 0;
            StartAction("Sword_Heavy", 0.92f, 0.25f, 0.58f, heavyDamage, 1.18f, true);
        }

        public void Dodge()
        {
            if (!enabled || IsDefeated) return;
            if (actionActive || Time.time < nextAttackAt) return;
            if (motor != null && !motor.TrySpendStamina(24f)) return;
            if (IsBlocking) SetBlocking(false);

            comboIndex = 0;
            queuedCombo = 0;
            actionActive = true;
            isHeavyAttack = false;
            hitThisSwing.Clear();
            actionEndsAt = Time.time + 0.58f;
            hitOpensAt = float.PositiveInfinity;
            hitClosesAt = float.NegativeInfinity;
            dodgeInvulnerableUntil = Time.time + dodgeInvulnerabilitySeconds;
            Vector3 dodgeDirection = motor != null ? motor.GetDodgeDirection() : transform.forward;

            animator?.CrossFadeInFixedTime("Sword_Dash", 0.055f);
            motor?.BeginAction(false, true, 0.58f);
            if (motor != null) StartCoroutine(DodgeMovement(dodgeDirection));
        }

        private IEnumerator DodgeMovement(Vector3 direction)
        {
            const float duration = 0.30f;
            const float speed = 5.4f;
            float elapsed = 0f;
            while (elapsed < duration)
            {
                float step = Mathf.Min(Time.deltaTime, duration - elapsed);
                motor?.MoveDodge(direction * (speed * step));
                elapsed += step;
                yield return null;
            }
        }

        public void SetBlocking(bool value)
        {
            if (!enabled || IsDefeated) return;
            if (value)
            {
                if (actionActive) return;
                IsBlocking = true;
                EnemyBrain nearest = null;
                float bestDistance = 8f;
                foreach (var enemy in FindObjectsOfType<EnemyBrain>())
                {
                    if (enemy == null || enemy.IsDead) continue;
                    float distance = (enemy.transform.position - transform.position).sqrMagnitude;
                    if (distance < bestDistance * bestDistance)
                    {
                        bestDistance = Mathf.Sqrt(distance);
                        nearest = enemy;
                    }
                }
                if (nearest != null) motor?.FaceTarget(nearest.transform.position);
                motor?.SetBlocking(true);
                animator?.CrossFadeInFixedTime("Sword_Block", 0.08f);
            }
            else if (IsBlocking)
            {
                IsBlocking = false;
                motor?.SetBlocking(false);
                animator?.CrossFadeInFixedTime("Locomotion", 0.1f);
            }
        }

        public void Block() => SetBlocking(!IsBlocking);

        public void RewardPerfectDodge()
        {
            if (!enabled || IsDefeated) return;
            motor?.RestoreStamina(7.5f);
            CombatFeedback.SpawnCombatLabel(transform.position + Vector3.up * 1.75f,
                "PERFECT DODGE", new Color(0.28f, 0.90f, 1f));
            motor?.CameraRig?.AddImpactImpulse(0.035f, 0.16f);
        }

        public void ReceiveHitReaction()
        {
            if (!enabled || IsDefeated || IsBlocking) return;
            actionActive = false;
            comboIndex = 0;
            queuedCombo = 0;
            nextAttackAt = Mathf.Max(nextAttackAt, Time.time + 0.36f);
            hitThisSwing.Clear();
            SetTrail(false);
            motor?.EndAction();
            motor?.ApplyHitStun(0.36f);
            animator?.CrossFadeInFixedTime("Hit", 0.045f);
        }

        private void StartLightCombo(int step)
        {
            comboIndex = Mathf.Clamp(step, 1, 3);
            string state = comboIndex == 1 ? "Sword_Combo_A"
                : comboIndex == 2 ? "Sword_Combo_B" : "Sword_Combo_C";
            float duration = comboIndex == 2 ? 0.72f : 0.68f;
            float lunge = comboIndex == 3 ? 1.0f : 0.8f;
            StartAction(state, duration, 0.17f, 0.44f,
                lightDamage + (comboIndex - 1) * 4f, lunge, false);
        }

        private void StartAction(string state, float duration, float hitStart, float hitEnd,
            float damage, float lunge, bool heavy)
        {
            actionActive = true;
            isHeavyAttack = heavy;
            hitThisSwing.Clear();
            actionEndsAt = Time.time + duration;
            hitOpensAt = Time.time + hitStart;
            hitClosesAt = Time.time + hitEnd;
            nextAttackAt = Time.time + 0.11f;
            ResolveTransformation();
            pendingDamage = damage * (transformation != null ? transformation.DamageMultiplier : 1f);

            if (targetLock != null && targetLock.CurrentTarget != null)
                motor?.FaceTarget(targetLock.CurrentTarget.transform.position);
            animator?.CrossFadeInFixedTime(state, 0.045f);
            motor?.BeginAction(true, false, duration);
            motor?.MoveDodge(transform.forward * lunge * 0.11f);
            SetTrail(true);
            StartCoroutine(StopTrailAfter(Mathf.Max(0.16f, hitEnd + 0.08f)));
            motor?.CameraRig?.AddImpactImpulse(heavy ? 0.065f : 0.024f, heavy ? 0.20f : 0.11f);
        }

        private IEnumerator StopTrailAfter(float delay)
        {
            yield return new WaitForSeconds(delay);
            SetTrail(false);
        }

        private void SetTrail(bool enabled)
        {
            if (swordTrail == null) return;
            if (enabled)
            {
                swordTrail.Clear();
                swordTrail.emitting = true;
            }
            else
            {
                swordTrail.emitting = false;
            }
        }

        private void ApplyWeaponHit()
        {
            Vector3 center = swordTip != null
                ? swordTip.position
                : transform.position + transform.forward * attackReach + Vector3.up * 1.05f;

            int count = Physics.OverlapSphereNonAlloc(center, attackRadius, hitBuffer,
                ~0, QueryTriggerInteraction.Ignore);

            for (int i = 0; i < count; i++)
            {
                var enemy = hitBuffer[i] != null ? hitBuffer[i].GetComponentInParent<EnemyBrain>() : null;
                if (enemy == null || enemy.IsDead || hitThisSwing.Contains(enemy)) continue;

                Vector3 toEnemy = enemy.transform.position - transform.position;
                toEnemy.y = 0f;
                if (toEnemy.sqrMagnitude > 0.01f
                    && Vector3.Dot(transform.forward, toEnemy.normalized) < 0.10f) continue;

                hitThisSwing.Add(enemy);
                Vector3 impactPoint = enemy.transform.position + Vector3.up * 1.05f;
                enemy.TakeDamage(pendingDamage, transform.forward, isHeavyAttack);
                CombatFeedback.SpawnImpact(impactPoint, transform.forward, pendingDamage, isHeavyAttack);
                motor?.CameraRig?.AddImpactImpulse(isHeavyAttack ? 0.12f : 0.052f, isHeavyAttack ? 0.25f : 0.14f);
            }
        }

        public void ResetAfterRespawn()
        {
            actionActive = false;
            isHeavyAttack = false;
            comboIndex = 0;
            queuedCombo = 0;
            pendingDamage = 0f;
            nextAttackAt = Time.time + 0.25f;
            dodgeInvulnerableUntil = 0f;
            IsBlocking = false;
            hitThisSwing.Clear();
            SetTrail(false);
        }

        public void SpecialAbility()
        {
            ResolveTransformation();
            transformation?.CastSignatureAbility();
        }

        public void Jump()
        {
            if (!enabled || IsDefeated) return;
            if (IsBlocking) SetBlocking(false);
            motor?.Jump();
        }

        private void OnDisable()
        {
            SetTrail(false);
            if (IsBlocking) SetBlocking(false);
        }
    }
}

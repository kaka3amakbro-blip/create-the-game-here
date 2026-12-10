using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class HeroCombatController : MonoBehaviour
    {
        [SerializeField] private ThirdPersonMotor motor;
        [SerializeField] private Animator animator;
        [SerializeField] private float attackReach = 2.15f;
        [SerializeField] private float attackRadius = 0.68f;
        [SerializeField] private float lightDamage = 22f;
        [SerializeField] private float heavyDamage = 54f;

        private readonly Collider[] hitBuffer = new Collider[24];
        private int comboIndex;
        private int queuedCombo;
        private float actionEndsAt;
        private float hitOpensAt;
        private float hitClosesAt;
        private float nextAttackAt;
        private bool actionActive;
        private bool hitApplied;
        private float pendingDamage;
        public bool IsBlocking { get; private set; }

        private void Awake()
        {
            if (motor == null) motor = GetComponent<ThirdPersonMotor>();
            if (animator == null) animator = GetComponentInChildren<Animator>();
        }

        private void Update()
        {
            if (IsBlocking && !actionActive && animator != null)
            {
                AnimatorStateInfo state = animator.GetCurrentAnimatorStateInfo(0);
                if (!state.IsName("Sword_Block") || state.normalizedTime >= 0.96f)
                    animator.CrossFadeInFixedTime("Sword_Block", 0.08f);
            }
            if (!actionActive) return;
            if (!hitApplied && Time.time >= hitOpensAt && Time.time <= hitClosesAt) ApplyWeaponHit();
            if (Time.time < actionEndsAt) return;

            actionActive = false;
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
            if (IsBlocking) SetBlocking(false);
            if (Time.time < nextAttackAt) return;
            if (actionActive)
            {
                if (Time.time > actionEndsAt - 0.34f)
                    queuedCombo = Mathf.Min(comboIndex + 1, 3);
                return;
            }
            StartLightCombo(1);
        }

        public void HeavyAttack()
        {
            if (IsBlocking) SetBlocking(false);
            if (actionActive || Time.time < nextAttackAt) return;
            comboIndex = 0;
            StartAction("Sword_Heavy", 0.92f, 0.28f, 0.55f, heavyDamage, 1.25f);
        }

        public void Dodge()
        {
            if (IsBlocking) SetBlocking(false);
            if (actionActive) return;
            comboIndex = 0;
            actionActive = true;
            hitApplied = true;
            actionEndsAt = Time.time + 0.58f;
            animator?.CrossFadeInFixedTime("Sword_Dash", 0.055f);
            motor?.BeginAction(false, true, 0.58f);
            StartCoroutine(DodgeMovement());
        }

        private System.Collections.IEnumerator DodgeMovement()
        {
            float duration = 0.30f;
            float elapsed = 0f;
            while (elapsed < duration)
            {
                float step = Mathf.Min(Time.deltaTime, duration - elapsed);
                motor?.MoveDodge(transform.forward * (5.2f * step));
                elapsed += step;
                yield return null;
            }
        }


        public void SetBlocking(bool value)
        {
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

        public void Block()
        {
            SetBlocking(!IsBlocking);
        }

        private void StartLightCombo(int step)
        {
            comboIndex = step;
            string state = step == 1 ? "Sword_Combo_A" : step == 2 ? "Sword_Combo_B" : "Sword_Combo_C";
            StartAction(state, step == 2 ? 0.72f : 0.68f, 0.19f, 0.42f,
                lightDamage + (step - 1) * 4f, step == 3 ? 1.0f : 0.8f);
        }

        private void StartAction(string state, float duration, float hitStart, float hitEnd, float damage, float lunge)
        {
            actionActive = true;
            hitApplied = false;
            actionEndsAt = Time.time + duration;
            hitOpensAt = Time.time + hitStart;
            hitClosesAt = Time.time + hitEnd;
            nextAttackAt = Time.time + 0.12f;
            pendingDamage = damage;
            animator?.CrossFadeInFixedTime(state, 0.055f);
            motor?.BeginAction(true, false, duration);
            motor?.MoveDodge(transform.forward * lunge * 0.12f);
        }

        private void ApplyWeaponHit()
        {
            hitApplied = true;
            Vector3 center = transform.position + transform.forward * attackReach + Vector3.up * 1.05f;
            int count = Physics.OverlapSphereNonAlloc(center, attackRadius, hitBuffer,
                ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < count; i++)
            {
                var enemy = hitBuffer[i] != null ? hitBuffer[i].GetComponentInParent<EnemyBrain>() : null;
                if (enemy == null || enemy.IsDead) continue;
                Vector3 toEnemy = enemy.transform.position - transform.position;
                toEnemy.y = 0f;
                if (toEnemy.sqrMagnitude > 0.01f && Vector3.Dot(transform.forward, toEnemy.normalized) < 0.12f) continue;
                enemy.TakeDamage(pendingDamage, transform.forward);
            }
        }

        public void SpecialAbility()
        {
            GetComponent<TransformationController>()?.CastSignatureAbility();
        }

        public void Jump() => motor?.Jump();
    }
}

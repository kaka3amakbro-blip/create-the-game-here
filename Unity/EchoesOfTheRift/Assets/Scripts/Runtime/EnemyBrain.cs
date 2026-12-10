using UnityEngine;

namespace EchoesOfTheRift
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class EnemyBrain : MonoBehaviour
    {
        private enum BrainState { Approach, Telegraph, Strike, Recover, Stagger, Dead }
        [SerializeField] private Transform target;
        [SerializeField] private Animator animator;
        [SerializeField] private float health = 190f;
        [SerializeField] private float moveSpeed = 2.4f;
        private CharacterController controller;
        private BrainState state = BrainState.Approach;
        private float stateTimer;
        private float attackCooldown = 1.3f;
        private float verticalSpeed;
        private GameObject warningRing;

        public bool IsDead => state == BrainState.Dead;
        public float CurrentHealth => Mathf.Max(0f, health);
        public float MaximumHealth => 190f;

        public void Initialize(Transform hero, Animator enemyAnimator)
        {
            target = hero;
            animator = enemyAnimator;
        }

        private void Awake()
        {
            controller = GetComponent<CharacterController>();
            controller.height = 1.82f;
            controller.radius = 0.34f;
            controller.center = new Vector3(0f, 0.91f, 0f);
        }

        private void Update()
        {
            if (state == BrainState.Dead || target == null) return;
            Vector3 delta = target.position - transform.position;
            delta.y = 0f;
            float distance = delta.magnitude;

            if (state == BrainState.Stagger || state == BrainState.Recover)
            {
                stateTimer -= Time.deltaTime;
                if (stateTimer <= 0f)
                {
                    state = BrainState.Approach;
                    attackCooldown = 0.7f;
                    animator?.CrossFadeInFixedTime("Locomotion", 0.1f);
                }
                ApplyGravity();
                return;
            }

            if (distance > 0.001f && state != BrainState.Strike)
                transform.rotation = Quaternion.Slerp(transform.rotation,
                    Quaternion.LookRotation(delta.normalized), 9f * Time.deltaTime);

            if (state == BrainState.Approach)
            {
                attackCooldown -= Time.deltaTime;
                if (distance > 2.2f)
                {
                    Vector3 move = delta.normalized * moveSpeed;
                    controller.Move(new Vector3(move.x, 0f, move.z) * Time.deltaTime);
                    animator?.SetFloat("MoveSpeed", 0.65f);
                }
                else if (attackCooldown <= 0f)
                {
                    state = BrainState.Telegraph;
                    stateTimer = 0.7f;
                    ShowWarning(true);
                    animator?.CrossFadeInFixedTime("Sword_Block", 0.08f);
                }
            }
            else if (state == BrainState.Telegraph)
            {
                stateTimer -= Time.deltaTime;
                if (stateTimer <= 0f)
                {
                    ShowWarning(false);
                    state = BrainState.Strike;
                    stateTimer = 0.24f;
                    animator?.CrossFadeInFixedTime("Sword_Heavy", 0.05f);
                    if (distance < 2.6f)
                    {
                        var playerHealth = target.GetComponent<HeroHealth>();
                        var playerCombat = target.GetComponent<HeroCombatController>();
                        Vector3 attackDirection = (transform.position - target.position).normalized;
                        bool frontalBlock = playerCombat != null && playerCombat.IsBlocking
                            && Vector3.Dot(target.forward, attackDirection) > 0.15f;
                        var playerCombat = target.GetComponent<HeroCombatController>();
                        bool dodged = playerCombat != null && playerCombat.IsInvulnerable;
                        if (playerHealth != null && !dodged)
                        {
                            playerHealth.TakeDamage(frontalBlock ? 4.5f : 18f);
                            if (frontalBlock)
                                Debug.Log("RIFT_STALKER_ATTACK_BLOCKED: damage reduced by 75 percent.");
                        }
                        else if (dodged)
                        {
                            Debug.Log("RIFT_STALKER_ATTACK_DODGED: the player avoided the strike with invulnerability frames.");
                        }
                    }
                }
            }
            else if (state == BrainState.Strike)
            {
                stateTimer -= Time.deltaTime;
                if (stateTimer <= 0f)
                {
                    state = BrainState.Recover;
                    stateTimer = 0.85f;
                    attackCooldown = 1.8f;
                    animator?.CrossFadeInFixedTime("Locomotion", 0.12f);
                }
            }

            ApplyGravity();
        }

        private void ApplyGravity()
        {
            if (controller.isGrounded && verticalSpeed < 0f) verticalSpeed = -2f;
            verticalSpeed += Physics.gravity.y * Time.deltaTime;
            controller.Move(Vector3.up * verticalSpeed * Time.deltaTime);
        }

        private void ShowWarning(bool visible)
        {
            if (visible && warningRing == null)
            {
                warningRing = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                warningRing.name = "Enemy_Attack_Telegraph";
                warningRing.transform.SetParent(transform, false);
                warningRing.transform.localPosition = new Vector3(0f, 0.035f, 0.85f);
                warningRing.transform.localScale = new Vector3(1.7f, 0.012f, 1.7f);
                var collider = warningRing.GetComponent<Collider>();
                if (collider != null) Destroy(collider);
                var renderer = warningRing.GetComponent<Renderer>();
                Shader shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
                var mat = new Material(shader);
                mat.color = new Color(1f, 0.10f, 0.08f, 0.65f);
                renderer.material = mat;
            }
            if (warningRing != null) warningRing.SetActive(visible);
        }

        public void TakeDamage(float amount, Vector3 impactDirection, bool heavy = false)
        {
            if (IsDead) return;
            health -= Mathf.Max(0f, amount);
            if (health <= 0f)
            {
                state = BrainState.Dead;
                ShowWarning(false);
                animator?.CrossFadeInFixedTime("Death", 0.08f);
                controller.enabled = false;
                return;
            }
            state = BrainState.Stagger;
            stateTimer = heavy ? 0.68f : 0.42f;
            attackCooldown = Mathf.Max(attackCooldown, stateTimer + 0.3f);
            ShowWarning(false);
            animator?.CrossFadeInFixedTime("Hit", 0.04f);
            if (impactDirection.sqrMagnitude > 0.001f && controller.enabled)
                controller.Move(impactDirection.normalized * (heavy ? 0.42f : 0.18f));
        }
    }
}

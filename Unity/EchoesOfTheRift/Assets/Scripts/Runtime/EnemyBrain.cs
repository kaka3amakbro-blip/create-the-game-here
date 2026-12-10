using UnityEngine;

namespace EchoesOfTheRift
{
    public enum EnemyArchetype
    {
        RiftStalker,
        RiftRavager,
        RiftBrute,
        RiftChampion
    }

    [RequireComponent(typeof(CharacterController))]
    public sealed class EnemyBrain : MonoBehaviour
    {
        private enum BrainState { Approach, Telegraph, Strike, Recover, Stagger, Dead }

        [SerializeField] private Transform target;
        [SerializeField] private Animator animator;
        [SerializeField] private float health = 190f;
        [SerializeField] private float moveSpeed = 2.4f;
        [SerializeField] private float attackRange = 2.2f;
        [SerializeField] private float attackDamage = 18f;
        [SerializeField] private float telegraphDuration = 0.7f;
        [SerializeField] private float strikeDuration = 0.24f;
        [SerializeField] private float recoveryDuration = 0.85f;
        [SerializeField] private float bodyScale = 1f;
        [SerializeField, Min(2f)] private float bossShockwaveRadius = 6.8f;

        private CharacterController controller;
        private BrainState state = BrainState.Approach;
        private EnemyArchetype archetype;
        private float stateTimer;
        private float attackCooldown = 1.3f;
        private float verticalSpeed;
        private GameObject warningRing;
        private LineRenderer warningRingRenderer;
        private Material warningRingMaterial;
        private float maximumHealth;
        private bool enraged;
        private bool nextAttackIsShockwave;
        private bool currentAttackIsShockwave;
        private ParticleSystem enrageAura;

        public bool IsDead => state == BrainState.Dead;
        public float CurrentHealth => Mathf.Max(0f, health);
        public float MaximumHealth => maximumHealth;
        public EnemyArchetype Archetype => archetype;
        public float BodyScale => bodyScale;
        public bool IsBoss => archetype == EnemyArchetype.RiftChampion;
        public string DisplayName
        {
            get
            {
                switch (archetype)
                {
                    case EnemyArchetype.RiftRavager: return "RIFT RAVAGER";
                    case EnemyArchetype.RiftBrute: return "RIFT BRUTE";
                    case EnemyArchetype.RiftChampion: return enraged ? "RIFT CHAMPION  •  ENRAGED" : "RIFT CHAMPION";
                    default: return "RIFT STALKER";
                }
            }
        }

        public void Initialize(Transform hero, Animator enemyAnimator, EnemyArchetype enemyType)
        {
            target = hero;
            animator = enemyAnimator;
            archetype = enemyType;

            switch (archetype)
            {
                case EnemyArchetype.RiftRavager:
                    health = 148f;
                    moveSpeed = 3.45f;
                    attackRange = 1.95f;
                    attackDamage = 13f;
                    telegraphDuration = 0.43f;
                    strikeDuration = 0.18f;
                    recoveryDuration = 0.58f;
                    bodyScale = 0.94f;
                    attackCooldown = 0.55f;
                    break;

                case EnemyArchetype.RiftBrute:
                    health = 380f;
                    moveSpeed = 1.72f;
                    attackRange = 2.65f;
                    attackDamage = 29f;
                    telegraphDuration = 1.05f;
                    strikeDuration = 0.36f;
                    recoveryDuration = 1.25f;
                    bodyScale = 1.30f;
                    attackCooldown = 1.2f;
                    break;

                case EnemyArchetype.RiftChampion:
                    health = 1150f;
                    moveSpeed = 2.2f;
                    attackRange = 3.05f;
                    attackDamage = 38f;
                    telegraphDuration = 0.92f;
                    strikeDuration = 0.34f;
                    recoveryDuration = 0.96f;
                    bodyScale = 1.58f;
                    attackCooldown = 1.4f;
                    break;

                default:
                    health = 190f;
                    moveSpeed = 2.4f;
                    attackRange = 2.2f;
                    attackDamage = 18f;
                    telegraphDuration = 0.7f;
                    strikeDuration = 0.24f;
                    recoveryDuration = 0.85f;
                    bodyScale = 1.03f;
                    attackCooldown = 1.0f;
                    break;
            }

            maximumHealth = health;
            if (controller != null)
            {
                controller.height = 1.82f * bodyScale;
                controller.radius = 0.34f * bodyScale;
                controller.center = new Vector3(0f, 0.91f * bodyScale, 0f);
            }
        }

        private void Awake()
        {
            controller = GetComponent<CharacterController>();
            maximumHealth = health;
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
                    attackCooldown = Mathf.Min(attackCooldown, 0.7f);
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
                if (distance > attackRange)
                {
                    Vector3 move = delta.normalized * moveSpeed;
                    controller.Move(new Vector3(move.x, 0f, move.z) * Time.deltaTime);
                    animator?.SetFloat("MoveSpeed", 0.65f);
                }
                else if (attackCooldown <= 0f)
                {
                    state = BrainState.Telegraph;
                    currentAttackIsShockwave = IsBoss && enraged && nextAttackIsShockwave;
                    if (IsBoss && enraged) nextAttackIsShockwave = !nextAttackIsShockwave;
                    stateTimer = telegraphDuration * (currentAttackIsShockwave ? 1.18f : 1f);
                    ShowWarning(true);
                    if (currentAttackIsShockwave)
                    {
                        CombatFeedback.SpawnCombatLabel(transform.position + Vector3.up * (2.25f * bodyScale),
                            "RIFT SLAM  •  EVADE", new Color(1f, 0.42f, 0.12f));
                    }
                    animator?.CrossFadeInFixedTime(
                        archetype == EnemyArchetype.RiftRavager ? "Sword_Combo_A" : "Sword_Block",
                        0.08f);
                }
            }
            else if (state == BrainState.Telegraph)
            {
                if (currentAttackIsShockwave && warningRing != null)
                {
                    float pulse = 1f + Mathf.Sin(Time.time * 11f) * 0.045f;
                    warningRing.transform.localScale = new Vector3(
                        bossShockwaveRadius * pulse, bossShockwaveRadius * pulse, 1f);
                    float warningPulse = 0.5f + 0.5f * Mathf.Sin(Time.time * 11f);
                    Color pulseColor = Color.Lerp(
                        new Color(0.68f, 0.035f, 0.01f, 0.92f),
                        new Color(1f, 0.22f, 0.045f, 1f), warningPulse);
                    warningRingRenderer.startColor = pulseColor;
                    warningRingRenderer.endColor = pulseColor;
                    if (warningRingMaterial != null)
                    {
                        if (warningRingMaterial.HasProperty("_BaseColor"))
                            warningRingMaterial.SetColor("_BaseColor", pulseColor);
                        else if (warningRingMaterial.HasProperty("_Color"))
                            warningRingMaterial.SetColor("_Color", pulseColor);
                    }
                }

                stateTimer -= Time.deltaTime;
                if (stateTimer <= 0f)
                {
                    ShowWarning(false);
                    state = BrainState.Strike;
                    stateTimer = strikeDuration;
                    animator?.CrossFadeInFixedTime(
                        archetype == EnemyArchetype.RiftRavager ? "Sword_Combo_B" : "Sword_Heavy",
                        0.05f);

                    bool attackConnects = currentAttackIsShockwave
                        ? distance <= bossShockwaveRadius
                        : distance < attackRange + 0.42f;
                    if (attackConnects)
                    {
                        var playerHealth = target.GetComponent<HeroHealth>();
                        var playerCombat = target.GetComponent<HeroCombatController>();
                        Vector3 attackDirection = (transform.position - target.position).normalized;
                        bool frontalBlock = playerCombat != null && playerCombat.IsBlocking
                            && Vector3.Dot(target.forward, attackDirection) > 0.15f;
                        bool dodged = playerCombat != null && playerCombat.IsInvulnerable;

                        if (playerHealth != null && !playerHealth.IsDefeated && !dodged)
                        {
                            float baseDamage = currentAttackIsShockwave ? attackDamage * 1.22f : attackDamage;
                            float damage = frontalBlock ? baseDamage * 0.25f : baseDamage;
                            playerHealth.TakeDamage(damage);
                            if (currentAttackIsShockwave)
                            {
                                CombatFeedback.SpawnImpact(target.position + Vector3.up * 0.35f,
                                    attackDirection, damage, true);
                                var cameraRig = Camera.main != null ? Camera.main.GetComponent<OrbitCameraRig>() : null;
                                cameraRig?.AddImpactImpulse(0.17f, 0.34f);
                            }
                            if (frontalBlock)
                                Debug.Log("ENEMY_ATTACK_BLOCKED: frontal guard reduced incoming damage by 75 percent.");
                        }
                        else if (dodged)
                        {
                            playerCombat?.RewardPerfectDodge();
                            Debug.Log("ENEMY_ATTACK_DODGED: player avoided " + archetype + " attack.");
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
                    stateTimer = recoveryDuration;
                    attackCooldown = recoveryDuration + (archetype == EnemyArchetype.RiftBrute ? 0.4f : 0.15f);
                    animator?.CrossFadeInFixedTime("Locomotion", 0.12f);
                }
            }

            ApplyGravity();
        }


        private void EnterEnragePhase()
        {
            enraged = true;
            nextAttackIsShockwave = true;
            moveSpeed *= 1.22f;
            attackRange += 0.48f;
            attackDamage *= 1.38f;
            telegraphDuration = Mathf.Max(0.55f, telegraphDuration * 0.76f);
            recoveryDuration *= 0.78f;
            attackCooldown = 0.1f;

            var auraRoot = new GameObject("Rift_Champion_Enrage_Aura");
            auraRoot.transform.SetParent(transform, false);
            auraRoot.transform.localPosition = Vector3.up * 0.95f;
            enrageAura = auraRoot.AddComponent<ParticleSystem>();
            var main = enrageAura.main;
            main.loop = true;
            main.startLifetime = 0.85f;
            main.startSpeed = 1.8f;
            main.startSize = new ParticleSystem.MinMaxCurve(0.08f, 0.22f);
            main.startColor = new Color(1f, 0.30f, 0.08f, 0.95f);
            var emission = enrageAura.emission;
            emission.rateOverTime = 62f;
            var shape = enrageAura.shape;
            shape.shapeType = ParticleSystemShapeType.Cone;
            shape.angle = 30f;
            shape.radius = 0.68f;
            var renderer = enrageAura.GetComponent<ParticleSystemRenderer>();
            Shader shader = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            if (shader != null) renderer.material = new Material(shader);
            enrageAura.Play(true);

            var cameraRig = Camera.main != null ? Camera.main.GetComponent<OrbitCameraRig>() : null;
            cameraRig?.AddImpactImpulse(0.095f, 0.28f);
            Debug.Log("RIFT_CHAMPION_PHASE_TWO: the boss has entered its enraged phase.");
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
                warningRing = new GameObject("Enemy_Attack_Telegraph");
                warningRing.transform.SetParent(transform, false);
                warningRingRenderer = warningRing.AddComponent<LineRenderer>();
                warningRingRenderer.useWorldSpace = false;
                warningRingRenderer.loop = true;
                warningRingRenderer.positionCount = 96;
                warningRingRenderer.alignment = LineAlignment.TransformZ;
                warningRingRenderer.textureMode = LineTextureMode.Stretch;
                warningRingRenderer.numCapVertices = 4;
                warningRingRenderer.startWidth = 0.055f;
                warningRingRenderer.endWidth = 0.035f;

                Shader shader = Shader.Find("Universal Render Pipeline/Unlit")
                    ?? Shader.Find("Unlit/Color");
                if (shader != null)
                {
                    warningRingMaterial = new Material(shader);
                    warningRingRenderer.material = warningRingMaterial;
                }

                // A thin line ring communicates the danger radius without painting a solid disk
                // over the terrain or obscuring ground details and player movement.
                for (int i = 0; i < warningRingRenderer.positionCount; i++)
                {
                    float angle = i / (float)warningRingRenderer.positionCount * Mathf.PI * 2f;
                    warningRingRenderer.SetPosition(i,
                        new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), 0f));
                }
            }

            if (warningRing == null) return;
            if (visible)
            {
                float radius = currentAttackIsShockwave
                    ? bossShockwaveRadius
                    : Mathf.Max(0.9f, attackRange);
                warningRing.transform.localPosition = Vector3.up * (0.045f * bodyScale);
                warningRing.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                warningRing.transform.localScale = new Vector3(radius, radius, 1f);

                Color warningColor = currentAttackIsShockwave
                    ? new Color(1f, 0.12f, 0.035f, 0.96f)
                    : (archetype == EnemyArchetype.RiftBrute || archetype == EnemyArchetype.RiftChampion
                        ? new Color(1f, 0.48f, 0.12f, 0.92f)
                        : new Color(1f, 0.16f, 0.10f, 0.86f));
                warningRingRenderer.startColor = warningColor;
                warningRingRenderer.endColor = warningColor;
                if (warningRingMaterial != null)
                {
                    if (warningRingMaterial.HasProperty("_BaseColor"))
                        warningRingMaterial.SetColor("_BaseColor", warningColor);
                    else if (warningRingMaterial.HasProperty("_Color"))
                        warningRingMaterial.SetColor("_Color", warningColor);
                }
            }
            warningRing.SetActive(visible);
        }

        private void OnDestroy()
        {
            if (warningRingMaterial != null) Destroy(warningRingMaterial);
        }

        public void TakeDamage(float amount, Vector3 impactDirection, bool heavy = false)
        {
            if (IsDead) return;

            float resistance = archetype == EnemyArchetype.RiftBrute || archetype == EnemyArchetype.RiftChampion
                ? 0.82f : 1f;
            health -= Mathf.Max(0f, amount * resistance);

            if (archetype == EnemyArchetype.RiftChampion && !enraged
                && health > 0f && health <= maximumHealth * 0.5f)
                EnterEnragePhase();

            if (health <= 0f)
            {
                state = BrainState.Dead;
                ShowWarning(false);
                animator?.CrossFadeInFixedTime("Death", 0.08f);
                if (controller != null) controller.enabled = false;
                Destroy(gameObject, 7f);
                return;
            }

            state = BrainState.Stagger;
            stateTimer = heavy ? 0.68f : 0.42f;
            attackCooldown = Mathf.Max(attackCooldown, stateTimer + 0.3f);
            ShowWarning(false);
            animator?.CrossFadeInFixedTime("Hit", 0.04f);
            if (impactDirection.sqrMagnitude > 0.001f && controller != null && controller.enabled)
            {
                float knockback = archetype == EnemyArchetype.RiftBrute || archetype == EnemyArchetype.RiftChampion
                    ? 0.22f : (heavy ? 0.42f : 0.18f);
                controller.Move(impactDirection.normalized * knockback);
            }
        }
    }
}

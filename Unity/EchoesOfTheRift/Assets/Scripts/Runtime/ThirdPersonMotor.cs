using UnityEngine;
using UnityEngine.InputSystem;

namespace EchoesOfTheRift
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class ThirdPersonMotor : MonoBehaviour
    {
        [SerializeField] private Transform visualRoot;
        [SerializeField] private Animator animator;
        [SerializeField] private OrbitCameraRig cameraRig;
        [SerializeField] private TouchJoystick movementStick;
        [SerializeField] private float walkSpeed = 4.4f;
        [SerializeField] private float sprintSpeed = 7.1f;
        [SerializeField] private float acceleration = 18f;
        [SerializeField] private float rotationSharpness = 16f;
        [SerializeField] private float gravity = -24f;
        [SerializeField] private float jumpHeight = 1.25f;
        [SerializeField, Min(1f)] private float maximumStamina = 100f;
        [SerializeField, Min(0f)] private float sprintStaminaDrain = 17f;
        [SerializeField, Min(0f)] private float staminaRegeneration = 22f;
        [SerializeField, Min(0f)] private float staminaRegenerationDelay = 0.72f;

        private CharacterController controller;
        private TransformationController transformation;
        private Transform combatTarget;
        private TargetLockController targetLock;
        private Vector3 planarVelocity;
        private float verticalVelocity;
        private bool sprinting;
        private bool touchSprint;
        private bool attacking;
        private bool blocking;
        private bool dodging;
        private float dodgeUntil;
        private float hitStunnedUntil;
        private float currentStamina;
        private float staminaRegenerationAt;
        private bool sprintExhausted;

        public Vector3 MoveDirection { get; private set; }
        public float MoveAmount { get; private set; }
        public bool IsGrounded => controller != null && controller.isGrounded;
        public OrbitCameraRig CameraRig => cameraRig;
        public float CurrentMoveSpeed => planarVelocity.magnitude;
        public float Stamina => currentStamina;
        public float MaximumStamina => maximumStamina;

        public void Initialize(Transform model, Animator heroAnimator, OrbitCameraRig rig, TouchJoystick stick)
        {
            visualRoot = model;
            animator = heroAnimator;
            cameraRig = rig;
            movementStick = stick;
        }

        private void Awake()
        {
            controller = GetComponent<CharacterController>();
            if (controller == null) controller = gameObject.AddComponent<CharacterController>();
            controller.height = 1.85f;
            controller.radius = 0.34f;
            controller.center = new Vector3(0f, 0.93f, 0f);
            controller.stepOffset = 0.32f;
            controller.slopeLimit = 48f;
            controller.skinWidth = 0.035f;
            currentStamina = maximumStamina;
        }

        private void Update()
        {
            if (cameraRig == null) return;

            if (transformation == null) transformation = GetComponent<TransformationController>();
            if (targetLock == null) targetLock = GetComponent<TargetLockController>();
            if (targetLock != null) combatTarget = targetLock.CurrentTarget != null ? targetLock.CurrentTarget.transform : null;
            bool hitStunned = Time.time < hitStunnedUntil;
            Vector2 input = movementStick != null ? movementStick.Value : ReadKeyboard();
            input = hitStunned ? Vector2.zero : Vector2.ClampMagnitude(input, 1f);
            Vector3 cameraForward = cameraRig.FlatForward;
            Vector3 cameraRight = cameraRig.FlatRight;
            Vector3 desired = cameraForward * input.y + cameraRight * input.x;
            if (desired.sqrMagnitude > 1f) desired.Normalize();

            MoveAmount = input.magnitude;
            MoveDirection = desired;
            bool sprintRequested = touchSprint
                || (Keyboard.current != null && Keyboard.current.leftShiftKey.isPressed);
            sprintRequested &= MoveAmount > 0.12f && !attacking && !blocking && !dodging && !hitStunned;
            if (!sprintRequested) sprintExhausted = false;
            else if (currentStamina <= 0.01f) sprintExhausted = true;

            if (sprintRequested && !sprintExhausted && currentStamina > 0.01f)
            {
                sprinting = true;
                currentStamina = Mathf.Max(0f, currentStamina - sprintStaminaDrain * Time.deltaTime);
                staminaRegenerationAt = Time.time + staminaRegenerationDelay;
                if (currentStamina <= 0.01f)
                {
                    sprinting = false;
                    sprintExhausted = true;
                }
            }
            else
            {
                sprinting = false;
                if (Time.time >= staminaRegenerationAt)
                    currentStamina = Mathf.MoveTowards(currentStamina, maximumStamina,
                        staminaRegeneration * Time.deltaTime);
            }

            float formSpeed = transformation != null ? transformation.SpeedMultiplier : 1f;
            float targetSpeed = (sprinting ? sprintSpeed : walkSpeed)
                * (blocking ? 0.32f : 1f) * formSpeed;
            Vector3 targetPlanar = desired * (targetSpeed * MoveAmount);
            float response = hitStunned ? acceleration * 3f : acceleration;
            planarVelocity = Vector3.MoveTowards(planarVelocity, targetPlanar, response * Time.deltaTime);

            if (controller.isGrounded && verticalVelocity < 0f) verticalVelocity = -2.5f;
            verticalVelocity += gravity * Time.deltaTime;

            Vector3 motion = planarVelocity;
            motion.y = verticalVelocity;
            controller.Move(motion * Time.deltaTime);

            Vector3 facingDirection = combatTarget != null
                ? combatTarget.position - transform.position
                : desired;
            facingDirection.y = 0f;
            if (facingDirection.sqrMagnitude > 0.015f && !attacking && !blocking && !dodging && !hitStunned)
            {
                Quaternion targetRotation = Quaternion.LookRotation(facingDirection.normalized, Vector3.up);
                transform.rotation = Quaternion.Slerp(transform.rotation, targetRotation,
                    1f - Mathf.Exp(-rotationSharpness * Time.deltaTime));
            }

            if (animator != null && !attacking && !blocking && !dodging && !hitStunned)
            {
                animator.SetFloat("MoveSpeed", MoveAmount * (sprinting ? 1.7f : 1f), 0.12f, Time.deltaTime);
                animator.SetBool("Grounded", controller.isGrounded);
            }

            if (dodging && Time.time >= dodgeUntil) dodging = false;
        }

        private static Vector2 ReadKeyboard()
        {
            if (Keyboard.current == null) return Vector2.zero;
            float x = (Keyboard.current.dKey.isPressed ? 1f : 0f) - (Keyboard.current.aKey.isPressed ? 1f : 0f);
            float y = (Keyboard.current.wKey.isPressed ? 1f : 0f) - (Keyboard.current.sKey.isPressed ? 1f : 0f);
            return new Vector2(x, y);
        }

        public void Jump()
        {
            if (!controller.isGrounded || attacking || dodging) return;
            verticalVelocity = Mathf.Sqrt(jumpHeight * -2f * gravity);
            animator?.CrossFadeInFixedTime("Jump", 0.06f);
        }

        public void BeginAction(bool isAttack, bool isDodge, float duration)
        {
            attacking = isAttack;
            dodging = isDodge;
            if (isDodge) dodgeUntil = Time.time + duration;
            if (isAttack) planarVelocity *= 0.42f;
        }

        public void EndAction()
        {
            attacking = false;
            if (animator != null && animator.isActiveAndEnabled)
                animator.CrossFadeInFixedTime("Locomotion", 0.1f);
        }

        public void ApplyHitStun(float duration)
        {
            if (duration <= 0f || dodging) return;
            hitStunnedUntil = Mathf.Max(hitStunnedUntil, Time.time + duration);
            planarVelocity *= 0.18f;
            touchSprint = false;
            sprinting = false;
        }

        public void SetBlocking(bool value)
        {
            blocking = value;
            if (value) planarVelocity *= 0.22f;
        }

        public void SetSprinting(bool value)
        {
            touchSprint = value;
        }

        public bool TrySpendStamina(float amount)
        {
            if (amount <= 0f) return true;
            if (currentStamina + 0.001f < amount) return false;
            currentStamina = Mathf.Max(0f, currentStamina - amount);
            staminaRegenerationAt = Time.time + staminaRegenerationDelay;
            return true;
        }

        public void RestoreStamina(float amount)
        {
            if (amount <= 0f) return;
            currentStamina = Mathf.Min(maximumStamina, currentStamina + amount);
        }

        public void ResetAfterRespawn()
        {
            // Clear both the movement state and any finger that was still holding the stick
            // when the hero was defeated. Old drag events are ignored by TouchJoystick.
            movementStick?.ResetInput();
            planarVelocity = Vector3.zero;
            verticalVelocity = -2f;
            MoveDirection = Vector3.zero;
            MoveAmount = 0f;
            sprinting = false;
            touchSprint = false;
            currentStamina = maximumStamina;
            staminaRegenerationAt = Time.time;
            sprintExhausted = false;
            attacking = false;
            blocking = false;
            dodging = false;
            dodgeUntil = 0f;
            hitStunnedUntil = 0f;
            combatTarget = null;
        }


        public Vector3 GetDodgeDirection()
        {
            if (MoveDirection.sqrMagnitude > 0.08f) return MoveDirection.normalized;
            return transform.forward;
        }

        public void MoveDodge(Vector3 displacement)
        {
            if (controller != null && controller.enabled)
                controller.Move(displacement);
        }

        public void SetCombatTarget(Transform target)
        {
            combatTarget = target;
        }

        public void FaceTarget(Vector3 position)
        {
            Vector3 direction = position - transform.position;
            direction.y = 0f;
            if (direction.sqrMagnitude < 0.001f) return;
            transform.rotation = Quaternion.LookRotation(direction.normalized, Vector3.up);
        }
    }
}

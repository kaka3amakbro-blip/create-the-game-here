using System.Collections;
using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class HeroHealth : MonoBehaviour
    {
        [SerializeField] private float maximumHealth = 240f;
        [SerializeField] private float reviveDelay = 2.4f;
        [SerializeField, Range(0.3f, 1f)] private float reviveHealthFraction = 0.72f;

        public float CurrentHealth { get; private set; }
        public float MaximumHealth => maximumHealth;
        public bool IsDefeated { get; private set; }
        public float ReviveTimeRemaining { get; private set; }
        public int DamagePulse { get; private set; }
        public float LastDamageAmount { get; private set; }

        private Vector3 checkpointPosition;
        private Quaternion checkpointRotation;
        private CharacterController characterController;
        private ThirdPersonMotor motor;
        private HeroCombatController combat;
        private TargetLockController targetLock;
        private Animator animator;

        private void Awake()
        {
            CurrentHealth = maximumHealth;
            checkpointPosition = transform.position;
            checkpointRotation = transform.rotation;
            ResolveReferences();
        }

        private void ResolveReferences()
        {
            if (characterController == null) characterController = GetComponent<CharacterController>();
            if (motor == null) motor = GetComponent<ThirdPersonMotor>();
            if (combat == null) combat = GetComponent<HeroCombatController>();
            if (targetLock == null) targetLock = GetComponent<TargetLockController>();
            if (animator == null) animator = GetComponentInChildren<Animator>();
        }

        public void SetCheckpoint(Vector3 position, Quaternion rotation)
        {
            checkpointPosition = position;
            checkpointRotation = rotation;
        }

        public void TakeDamage(float amount)
        {
            if (IsDefeated || amount <= 0f) return;
            LastDamageAmount = amount;
            DamagePulse++;
            motor?.CameraRig?.AddImpactImpulse(0.105f, 0.19f);
            if (combat != null && !combat.IsBlocking)
                combat.ReceiveHitReaction();
            CurrentHealth = Mathf.Max(0f, CurrentHealth - amount);
            if (CurrentHealth <= 0f)
            {
                IsDefeated = true;
                StartCoroutine(ReviveAtCheckpoint());
            }
        }

        public void Heal(float amount)
        {
            if (IsDefeated || amount <= 0f) return;
            CurrentHealth = Mathf.Min(maximumHealth, CurrentHealth + amount);
        }

        private IEnumerator ReviveAtCheckpoint()
        {
            ResolveReferences();
            ReviveTimeRemaining = reviveDelay;
            targetLock?.Unlock();
            // Stop held combat/movement immediately, not only after the recall countdown.
            // This also releases the virtual stick before the character controller is disabled.
            motor?.ResetAfterRespawn();
            combat?.ResetAfterRespawn();
            if (targetLock != null) targetLock.enabled = false;
            if (motor != null) motor.enabled = false;
            if (combat != null) combat.enabled = false;
            if (characterController != null) characterController.enabled = false;
            animator?.CrossFadeInFixedTime("Death", 0.08f);
            Debug.Log("HERO_DEFEATED: returning to the last checkpoint.");

            while (ReviveTimeRemaining > 0f)
            {
                ReviveTimeRemaining = Mathf.Max(0f, ReviveTimeRemaining - Time.deltaTime);
                yield return null;
            }

            transform.SetPositionAndRotation(checkpointPosition, checkpointRotation);
            if (characterController != null) characterController.enabled = true;
            motor?.ResetAfterRespawn();
            combat?.ResetAfterRespawn();
            CurrentHealth = maximumHealth * reviveHealthFraction;
            IsDefeated = false;
            if (motor != null) motor.enabled = true;
            if (combat != null) combat.enabled = true;
            if (targetLock != null) targetLock.enabled = true;
            animator?.CrossFadeInFixedTime("Locomotion", 0.12f);
            Debug.Log("HERO_RECALLED: checkpoint restored, health=" + CurrentHealth);
        }
    }
}

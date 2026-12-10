using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class HeroHealth : MonoBehaviour
    {
        [SerializeField] private float maximumHealth = 240f;
        public float CurrentHealth { get; private set; }
        public float MaximumHealth => maximumHealth;

        private void Awake() => CurrentHealth = maximumHealth;

        public void TakeDamage(float amount)
        {
            CurrentHealth = Mathf.Max(0f, CurrentHealth - Mathf.Max(0f, amount));
            if (CurrentHealth <= 0f)
            {
                GetComponentInChildren<Animator>()?.CrossFadeInFixedTime("Death", 0.08f);
                Debug.Log("Hero defeated. Recovery and checkpoint flow remains a later acceptance item.");
            }
        }
    }
}

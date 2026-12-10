using UnityEngine;
using UnityEngine.EventSystems;

namespace EchoesOfTheRift
{
    public sealed class HoldSprintButton : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        private ThirdPersonMotor motor;

        public void Initialize(ThirdPersonMotor playerMotor) => motor = playerMotor;
        public void OnPointerDown(PointerEventData eventData) => motor?.SetSprinting(true);
        public void OnPointerUp(PointerEventData eventData) => motor?.SetSprinting(false);
        public void OnPointerExit(PointerEventData eventData) => motor?.SetSprinting(false);
        private void OnDisable() => motor?.SetSprinting(false);
    }
}

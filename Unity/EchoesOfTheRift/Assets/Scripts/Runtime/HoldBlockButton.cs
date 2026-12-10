using UnityEngine;
using UnityEngine.EventSystems;

namespace EchoesOfTheRift
{
    public sealed class HoldBlockButton : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        private HeroCombatController combat;

        public void Initialize(HeroCombatController controller) => combat = controller;

        public void OnPointerDown(PointerEventData eventData) => combat?.SetBlocking(true);
        public void OnPointerUp(PointerEventData eventData) => combat?.SetBlocking(false);
        public void OnPointerExit(PointerEventData eventData) => combat?.SetBlocking(false);

        private void OnDisable() => combat?.SetBlocking(false);
    }
}

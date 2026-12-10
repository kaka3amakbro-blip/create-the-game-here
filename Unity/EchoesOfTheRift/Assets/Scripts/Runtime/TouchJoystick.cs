using UnityEngine;
using UnityEngine.EventSystems;

namespace EchoesOfTheRift
{
    public sealed class TouchJoystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        [SerializeField] private RectTransform knob;
        [SerializeField, Range(20f, 150f)] private float radius = 82f;
        public Vector2 Value { get; private set; }

        public void Configure(RectTransform knobTransform, float movementRadius)
        {
            knob = knobTransform;
            radius = Mathf.Max(20f, movementRadius);
        }

        public void OnPointerDown(PointerEventData eventData) => UpdateValue(eventData);
        public void OnDrag(PointerEventData eventData) => UpdateValue(eventData);

        public void OnPointerUp(PointerEventData eventData)
        {
            Value = Vector2.zero;
            if (knob != null) knob.anchoredPosition = Vector2.zero;
        }

        private void UpdateValue(PointerEventData eventData)
        {
            if (RectTransformUtility.ScreenPointToLocalPointInRectangle(
                    (RectTransform)transform, eventData.position, eventData.pressEventCamera, out Vector2 local))
            {
                Value = Vector2.ClampMagnitude(local / radius, 1f);
                if (knob != null) knob.anchoredPosition = Value * radius;
            }
        }
    }
}

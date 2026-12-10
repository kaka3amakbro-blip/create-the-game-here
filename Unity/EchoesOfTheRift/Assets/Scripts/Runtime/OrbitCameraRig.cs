using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.EventSystems;
using System.Collections.Generic;

namespace EchoesOfTheRift
{
    public sealed class OrbitCameraRig : MonoBehaviour
    {
        [SerializeField] private Transform target;
        [SerializeField] private Camera controlledCamera;
        [SerializeField] private float distance = 5.2f;
        [SerializeField] private float minDistance = 2.6f;
        [SerializeField] private float maxDistance = 8.5f;
        [SerializeField] private float yaw;
        [SerializeField] private float pitch = 18f;
        [SerializeField] private float dragSensitivity = 0.16f;
        [SerializeField] private float followSharpness = 14f;
        [SerializeField] private LayerMask collisionMask = ~0;
        private Vector2 previousPointer;
        private bool dragging;
        private float pinchDistance;
        private float shakeStrength;
        private float shakeUntil;
        private float shakeSeed = 17.3f;
        private Transform lockedTarget;
        [SerializeField] private float lockAssistSharpness = 5.5f;

        public Vector3 FlatForward
        {
            get
            {
                Vector3 f = controlledCamera != null ? controlledCamera.transform.forward : transform.forward;
                f.y = 0f;
                return f.sqrMagnitude > 0.001f ? f.normalized : Vector3.forward;
            }
        }
        public Vector3 FlatRight => Vector3.Cross(Vector3.up, FlatForward).normalized;

        public void AddImpactImpulse(float strength, float duration)
        {
            shakeStrength = Mathf.Max(shakeStrength, Mathf.Clamp(strength, 0f, 0.22f));
            shakeUntil = Mathf.Max(shakeUntil, Time.time + Mathf.Clamp(duration, 0.04f, 0.35f));
            shakeSeed += 11.7f;
        }

        public void Initialize(Transform followTarget, Camera cameraToControl)
        {
            target = followTarget;
            controlledCamera = cameraToControl;
        }

        public void SetLockedTarget(Transform targetTransform)
        {
            lockedTarget = targetTransform;
        }

        private void LateUpdate()
        {
            if (target == null || controlledCamera == null) return;
            ReadLookInput();
            if (lockedTarget != null)
            {
                Vector3 lockDirection = lockedTarget.position - target.position;
                lockDirection.y = 0f;
                if (lockDirection.sqrMagnitude > 0.01f)
                {
                    float desiredYaw = Quaternion.LookRotation(lockDirection.normalized, Vector3.up).eulerAngles.y;
                    yaw = Mathf.LerpAngle(yaw, desiredYaw, 1f - Mathf.Exp(-lockAssistSharpness * Time.deltaTime));
                    pitch = Mathf.Lerp(pitch, 14f, 1f - Mathf.Exp(-2.5f * Time.deltaTime));
                }
            }
            Quaternion orbit = Quaternion.Euler(pitch, yaw, 0f);
            Vector3 focus = target.position + Vector3.up * 1.45f;
            Vector3 desiredOffset = orbit * new Vector3(0f, 0f, -distance);
            Vector3 desiredPosition = focus + desiredOffset;
            Vector3 ray = desiredPosition - focus;
            float rayLength = ray.magnitude;
            if (Physics.SphereCast(focus, 0.24f, ray.normalized, out RaycastHit hit,
                    rayLength, collisionMask, QueryTriggerInteraction.Ignore))
                desiredPosition = focus + ray.normalized * Mathf.Max(0.35f, hit.distance - 0.12f);

            controlledCamera.transform.position = Vector3.Lerp(
                controlledCamera.transform.position, desiredPosition,
                1f - Mathf.Exp(-followSharpness * Time.deltaTime));

            if (Time.time < shakeUntil && shakeStrength > 0.001f)
            {
                float remaining = Mathf.Clamp01((shakeUntil - Time.time) / 0.22f);
                float noiseX = Mathf.PerlinNoise(shakeSeed, Time.time * 38f) - 0.5f;
                float noiseY = Mathf.PerlinNoise(shakeSeed + 43.1f, Time.time * 43f) - 0.5f;
                controlledCamera.transform.position +=
                    controlledCamera.transform.right * (noiseX * 2f * shakeStrength * remaining)
                    + controlledCamera.transform.up * (noiseY * 2f * shakeStrength * remaining);
            }
            else
            {
                shakeStrength = Mathf.MoveTowards(shakeStrength, 0f, Time.deltaTime * 1.8f);
            }

            controlledCamera.transform.rotation = Quaternion.LookRotation(focus - controlledCamera.transform.position, Vector3.up);
        }

        private void ReadLookInput()
        {
            if (Mouse.current != null)
            {
                Vector2 pointer = Mouse.current.position.ReadValue();
                if (Mouse.current.rightButton.wasPressedThisFrame) { previousPointer = pointer; dragging = true; }
                if (Mouse.current.rightButton.wasReleasedThisFrame) dragging = false;
                if (dragging && Mouse.current.rightButton.isPressed)
                {
                    Vector2 delta = pointer - previousPointer;
                    yaw += delta.x * dragSensitivity;
                    pitch = Mathf.Clamp(pitch - delta.y * dragSensitivity, -8f, 58f);
                    previousPointer = pointer;
                }
                distance = Mathf.Clamp(distance - Mouse.current.scroll.ReadValue().y * 0.0025f, minDistance, maxDistance);
            }

            if (Touchscreen.current == null) return;
            var touches = Touchscreen.current.touches;
            var lookTouches = new List<TouchControl>(2);
            foreach (var touch in touches)
            {
                if (!touch.press.isPressed) continue;
                Vector2 position = touch.position.ReadValue();
                if (position.x < Screen.width * 0.36f) continue;

                int pointerId = touch.touchId.ReadValue();
                if (EventSystem.current != null && EventSystem.current.IsPointerOverGameObject(pointerId))
                    continue;

                lookTouches.Add(touch);
            }

            if (lookTouches.Count >= 2)
            {
                float current = Vector2.Distance(
                    lookTouches[0].position.ReadValue(),
                    lookTouches[1].position.ReadValue());
                if (pinchDistance > 0f)
                    distance = Mathf.Clamp(distance + (pinchDistance - current) * 0.008f, minDistance, maxDistance);
                pinchDistance = current;
                dragging = false;
                return;
            }
            pinchDistance = 0f;

            if (lookTouches.Count == 1)
            {
                var touch = lookTouches[0];
                Vector2 position = touch.position.ReadValue();
                if (touch.phase.ReadValue() == UnityEngine.InputSystem.TouchPhase.Began)
                {
                    previousPointer = position;
                    dragging = true;
                }
                else if (touch.phase.ReadValue() == UnityEngine.InputSystem.TouchPhase.Moved && dragging)
                {
                    Vector2 delta = position - previousPointer;
                    yaw += delta.x * dragSensitivity * 0.75f;
                    pitch = Mathf.Clamp(pitch - delta.y * dragSensitivity * 0.75f, -8f, 58f);
                    previousPointer = position;
                }
                else if (touch.phase.ReadValue() == UnityEngine.InputSystem.TouchPhase.Ended ||
                         touch.phase.ReadValue() == UnityEngine.InputSystem.TouchPhase.Canceled)
                    dragging = false;
            }
        }
    }
}

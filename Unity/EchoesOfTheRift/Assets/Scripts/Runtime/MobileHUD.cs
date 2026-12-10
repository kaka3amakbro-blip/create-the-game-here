using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace EchoesOfTheRift
{
    public sealed class MobileHUD : MonoBehaviour
    {
        public TouchJoystick MovementStick { get; private set; }
        private HeroCombatController combat;
        private TransformationController transformation;

        public void Initialize(HeroCombatController heroCombat, TransformationController heroTransformation)
        {
            combat = heroCombat;
            transformation = heroTransformation;
            Build();
        }

        private void Build()
        {
            if (FindObjectOfType<EventSystem>() == null)
            {
                var eventRoot = new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule));
                eventRoot.GetComponent<InputSystemUIInputModule>().AssignDefaultActions();
            }

            var root = new GameObject("Mobile_HUD", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            root.transform.SetParent(transform, false);
            var canvas = root.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 20;
            var scaler = root.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(2400f, 1080f);
            scaler.matchWidthOrHeight = 0.5f;

            var left = CreateCircle("Movement_Stick", root.transform, new Vector2(0f, 0f),
                new Vector2(210f, 210f), new Vector2(210f, 175f), new Color(0.08f, 0.13f, 0.18f, 0.58f));
            var knob = CreateCircle("Stick_Knob", left, new Vector2(0.5f, 0.5f),
                new Vector2(92f, 92f), Vector2.zero, new Color(0.60f, 0.80f, 0.88f, 0.78f));
            MovementStick = left.gameObject.AddComponent<TouchJoystick>();
            MovementStick.Configure(knob, 82f);

            CreateActionButton(root.transform, "Light", new Vector2(1f, 0f), new Vector2(-245f, 205f),
                new Vector2(132f, 132f), new Color(0.15f, 0.62f, 0.88f, 0.92f), "LIGHT", () => combat?.LightAttack());
            CreateActionButton(root.transform, "Heavy", new Vector2(1f, 0f), new Vector2(-115f, 90f),
                new Vector2(145f, 145f), new Color(0.78f, 0.42f, 0.14f, 0.94f), "HEAVY", () => combat?.HeavyAttack());
            CreateActionButton(root.transform, "Dodge", new Vector2(1f, 0f), new Vector2(-390f, 85f),
                new Vector2(108f, 108f), new Color(0.20f, 0.46f, 0.34f, 0.92f), "DODGE", () => combat?.Dodge());
            CreateActionButton(root.transform, "Rift", new Vector2(1f, 0f), new Vector2(-375f, 230f),
                new Vector2(112f, 112f), new Color(0.38f, 0.28f, 0.75f, 0.94f), "RIFT", () => transformation?.ActivateNextForm());
            CreateActionButton(root.transform, "Jump", new Vector2(1f, 0f), new Vector2(-250f, 365f),
                new Vector2(95f, 95f), new Color(0.18f, 0.35f, 0.50f, 0.92f), "JUMP", () => combat?.Jump());

            var blockRect = CreateCircle("Block_Button", root.transform, new Vector2(1f, 0f),
                new Vector2(108f, 108f), new Vector2(-505f, 355f), new Color(0.24f, 0.40f, 0.48f, 0.94f));
            var blockButton = blockRect.gameObject.AddComponent<Button>();
            blockButton.targetGraphic = blockRect.GetComponent<Graphic>();
            var blockLabel = CreateText("Block_Label", blockRect, "BLOCK", 18, new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(108f, 108f), TextAnchor.MiddleCenter);
            blockLabel.raycastTarget = false;
            blockLabel.color = Color.white;
            blockLabel.fontStyle = FontStyle.Bold;
            blockRect.gameObject.AddComponent<HoldBlockButton>().Initialize(combat);

            var title = CreateText("Region_Title", root.transform, "VERDANT REACH", 28,
                new Vector2(0f, 1f), new Vector2(0f, -40f), new Vector2(620f, 54f), TextAnchor.MiddleCenter);
            title.color = new Color(0.82f, 0.93f, 0.91f, 0.96f);
        }

        private static RectTransform CreateCircle(string name, Transform parent, Vector2 anchor,
            Vector2 size, Vector2 offset, Color color)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CircleGraphic));
            go.transform.SetParent(parent, false);
            var rect = go.GetComponent<RectTransform>();
            rect.anchorMin = rect.anchorMax = anchor;
            rect.pivot = new Vector2(0.5f, 0.5f);
            rect.sizeDelta = size;
            rect.anchoredPosition = offset;
            go.GetComponent<CircleGraphic>().color = color;
            return rect;
        }

        private static void CreateActionButton(Transform parent, string name, Vector2 anchor, Vector2 offset,
            Vector2 size, Color color, string label, UnityEngine.Events.UnityAction action)
        {
            var rect = CreateCircle(name + "_Button", parent, anchor, size, offset, color);
            var button = rect.gameObject.AddComponent<Button>();
            button.targetGraphic = rect.GetComponent<Graphic>();
            button.onClick.AddListener(action);
            var text = CreateText(name + "_Label", rect, label, 21, new Vector2(0.5f, 0.5f),
                Vector2.zero, size, TextAnchor.MiddleCenter);
            text.raycastTarget = false;
            text.color = Color.white;
            text.fontStyle = FontStyle.Bold;
        }

        private static Text CreateText(string name, Transform parent, string value, int size,
            Vector2 anchor, Vector2 offset, Vector2 dimensions, TextAnchor alignment)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);
            var rect = go.GetComponent<RectTransform>();
            rect.anchorMin = rect.anchorMax = anchor;
            rect.pivot = anchor;
            rect.sizeDelta = dimensions;
            rect.anchoredPosition = offset;
            var text = go.GetComponent<Text>();
            text.text = value;
            text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            text.fontSize = size;
            text.alignment = alignment;
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            return text;
        }
    }
}

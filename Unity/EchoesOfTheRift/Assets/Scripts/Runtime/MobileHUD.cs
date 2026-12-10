using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace EchoesOfTheRift
{
    public sealed class MobileHUD : MonoBehaviour
    {
        public TouchJoystick MovementStick { get; private set; }
        private HeroCombatController combat;
        private TransformationController transformation;
        private TargetLockController targetLock;
        private EncounterDirector encounter;
        private ThirdPersonMotor motor;
        private HeroHealth heroHealth;
        private Transform heroRoot;
        private EnemyBrain enemy;
        private RectTransform enemyPanel;
        private Image heroHealthFill;
        private Image enemyHealthFill;
        private Image energyFill;
        private Image staminaFill;
        private Image damageVignette;
        private float damageVignetteAlpha;
        private int observedDamagePulse;
        private static Sprite sharedDamageVignetteSprite;
        private Text heroHealthText;
        private Text staminaText;
        private Text enemyHealthText;
        private Text enemyNameText;
        private Text energyText;
        private Text targetLockLabel;
        private Text waveStatusText;
        private Text heroNameText;
        private GameObject revivePanel;
        private Text reviveCountdownText;
        private GameObject pauseOverlay;

        public void Initialize(HeroCombatController heroCombat, TransformationController heroTransformation,
            TargetLockController heroTargetLock, EncounterDirector encounterDirector)
        {
            combat = heroCombat;
            transformation = heroTransformation;
            targetLock = heroTargetLock;
            encounter = encounterDirector;
            motor = combat != null ? combat.GetComponent<ThirdPersonMotor>() : null;
            heroHealth = combat != null ? combat.GetComponent<HeroHealth>() : null;
            heroRoot = combat != null ? combat.transform : null;
            enemy = FindObjectOfType<EnemyBrain>();
            Build();
        }

        private void Update()
        {
            if (heroHealthFill != null && heroHealth != null)
            {
                heroHealthFill.fillAmount = Mathf.Clamp01(heroHealth.CurrentHealth / heroHealth.MaximumHealth);
                heroHealthText.text = Mathf.CeilToInt(heroHealth.CurrentHealth) + " / " + Mathf.CeilToInt(heroHealth.MaximumHealth);
                if (heroNameText != null)
                    heroNameText.text = heroHealth.IsDefeated ? "RIFT WARDEN  •  FALLEN" : "RIFT WARDEN  •  LEVEL 01";
                if (revivePanel != null)
                    revivePanel.SetActive(heroHealth.IsDefeated);
                if (reviveCountdownText != null && heroHealth.IsDefeated)
                    reviveCountdownText.text = "RECALLED IN  " + Mathf.CeilToInt(heroHealth.ReviveTimeRemaining);
            }
            if (damageVignette != null && heroHealth != null)
            {
                if (heroHealth.DamagePulse != observedDamagePulse)
                {
                    observedDamagePulse = heroHealth.DamagePulse;
                    float damageRatio = heroHealth.MaximumHealth > 0f
                        ? heroHealth.LastDamageAmount / heroHealth.MaximumHealth : 0f;
                    float pulseStrength = Mathf.Clamp(0.18f + damageRatio * 0.78f, 0.20f, 0.62f);
                    damageVignetteAlpha = Mathf.Max(damageVignetteAlpha, pulseStrength);
                }

                damageVignetteAlpha = Mathf.MoveTowards(damageVignetteAlpha, 0f, 1.35f * Time.deltaTime);
                Color vignetteColor = damageVignette.color;
                vignetteColor.a = damageVignetteAlpha;
                damageVignette.color = vignetteColor;
            }
            if (staminaFill != null && motor != null)
            {
                staminaFill.fillAmount = motor.MaximumStamina > 0f
                    ? Mathf.Clamp01(motor.Stamina / motor.MaximumStamina) : 0f;
                bool staminaLow = motor.MaximumStamina > 0f
                    && motor.Stamina <= motor.MaximumStamina * 0.20f;
                staminaFill.color = staminaLow
                    ? new Color(0.90f, 0.47f, 0.20f)
                    : new Color(0.28f, 0.78f, 0.55f);
                if (staminaText != null)
                {
                    int staminaPercent = motor.MaximumStamina > 0f
                        ? Mathf.RoundToInt(motor.Stamina / motor.MaximumStamina * 100f) : 0;
                    staminaText.text = (staminaPercent <= 20 ? "LOW STAMINA  " : "STAMINA  ")
                        + staminaPercent + "%";
                }
            }
            if (energyFill != null && transformation != null)
            {
                energyFill.fillAmount = Mathf.Clamp01(transformation.Energy / 100f);
                energyText.text = "RIFT ENERGY  " + Mathf.CeilToInt(transformation.Energy) + "%";
            }
            if (targetLockLabel != null && targetLock != null)
                targetLockLabel.text = targetLock.IsLocked ? "NEXT" : "LOCK";
            if (waveStatusText != null && encounter != null)
                waveStatusText.text = encounter.StatusLabel;
            if (targetLock != null && enemyPanel != null)
            {
                enemy = targetLock.CurrentTarget;
                bool visible = enemy != null;
                enemyPanel.gameObject.SetActive(visible);
                if (visible && enemyNameText != null)
                    enemyNameText.text = enemy.DisplayName;
                if (visible && enemyHealthFill != null)
                    enemyHealthFill.fillAmount = Mathf.Clamp01(enemy.CurrentHealth / enemy.MaximumHealth);
                if (visible && enemyHealthText != null)
                    enemyHealthText.text = Mathf.CeilToInt(enemy.CurrentHealth) + " / " + Mathf.CeilToInt(enemy.MaximumHealth);
            }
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

            var sprintRect = CreateCircle("Sprint_Button", root.transform, new Vector2(0f, 0f),
                new Vector2(112f, 112f), new Vector2(415f, 95f), new Color(0.20f, 0.43f, 0.36f, 0.90f));
            var sprintButton = sprintRect.gameObject.AddComponent<Button>();
            sprintButton.targetGraphic = sprintRect.GetComponent<Graphic>();
            var sprintLabel = CreateText("Sprint_Label", sprintRect, "RUN", 20, new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(112f, 112f), TextAnchor.MiddleCenter);
            sprintLabel.raycastTarget = false;
            sprintLabel.color = Color.white;
            sprintLabel.fontStyle = FontStyle.Bold;
            sprintRect.gameObject.AddComponent<HoldSprintButton>().Initialize(motor);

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

            CreateActionButton(root.transform, "Lock", new Vector2(1f, 0f), new Vector2(-520f, 65f),
                new Vector2(106f, 106f), new Color(0.12f, 0.60f, 0.70f, 0.94f), "LOCK",
                () => targetLock?.ToggleOrCycle());
            var lockLabelTransform = root.transform.Find("Lock_Button/Lock_Label");
            if (lockLabelTransform != null) targetLockLabel = lockLabelTransform.GetComponent<Text>();

            BuildStatusPanels(root.transform);
            BuildReviveOverlay(root.transform);

            var title = CreateText("Region_Title", root.transform, "VERDANT REACH  •  AETHERIA", 26,
                new Vector2(0.5f, 1f), new Vector2(0f, -30f), new Vector2(760f, 56f), TextAnchor.MiddleCenter);
            title.color = new Color(0.82f, 0.93f, 0.91f, 0.96f);
            title.fontStyle = FontStyle.Bold;
            waveStatusText = CreateText("Encounter_Status", root.transform, "RIFT HUNT  •  WAVE I", 18,
                new Vector2(0.5f, 1f), new Vector2(0f, -72f), new Vector2(820f, 34f), TextAnchor.MiddleCenter);
            waveStatusText.color = new Color(0.55f, 0.86f, 0.94f, 0.96f);
            waveStatusText.fontStyle = FontStyle.Bold;
            BuildDamageVignette(root.transform);
            BuildPauseMenu(root.transform);
        }


        private void BuildStatusPanels(Transform parent)
        {
            var heroPanel = CreatePanel("Hero_Status_Panel", parent, new Vector2(0f, 1f),
                new Vector2(420f, 180f), new Vector2(38f, -34f), new Color(0.025f, 0.055f, 0.075f, 0.78f));
            heroNameText = CreateText("Hero_Name", heroPanel, "RIFT WARDEN  •  LEVEL 01", 19,
                new Vector2(0f, 1f), new Vector2(20f, -12f), new Vector2(370f, 30f), TextAnchor.MiddleLeft);
            heroNameText.color = new Color(0.84f, 0.93f, 0.96f);
            heroHealthFill = CreateBar("Hero_Health", heroPanel, new Vector2(0f, 1f),
                new Vector2(20f, -50f), new Vector2(380f, 17f), new Color(0.83f, 0.22f, 0.19f));
            heroHealthText = CreateText("Hero_Health_Value", heroPanel, "240 / 240", 15,
                new Vector2(1f, 1f), new Vector2(-12f, -31f), new Vector2(130f, 23f), TextAnchor.MiddleRight);
            heroHealthText.color = new Color(0.90f, 0.93f, 0.94f);
            staminaFill = CreateBar("Hero_Stamina", heroPanel, new Vector2(0f, 1f),
                new Vector2(20f, -77f), new Vector2(380f, 11f), new Color(0.28f, 0.78f, 0.55f));
            staminaText = CreateText("Hero_Stamina_Label", heroPanel, "STAMINA  100%", 13,
                new Vector2(0f, 1f), new Vector2(20f, -94f), new Vector2(360f, 18f), TextAnchor.MiddleLeft);
            staminaText.color = new Color(0.64f, 0.91f, 0.77f);
            energyFill = CreateBar("Rift_Energy", heroPanel, new Vector2(0f, 1f),
                new Vector2(20f, -121f), new Vector2(280f, 11f), new Color(0.16f, 0.76f, 0.92f));
            energyText = CreateText("Rift_Energy_Label", heroPanel, "RIFT ENERGY  100%", 13,
                new Vector2(0f, 1f), new Vector2(20f, -139f), new Vector2(360f, 20f), TextAnchor.MiddleLeft);
            energyText.color = new Color(0.54f, 0.83f, 0.91f);

            enemyPanel = CreatePanel("Enemy_Status_Panel", parent, new Vector2(1f, 1f),
                new Vector2(440f, 102f), new Vector2(-38f, -34f), new Color(0.055f, 0.025f, 0.035f, 0.82f));
            enemyNameText = CreateText("Enemy_Name", enemyPanel, "RIFT STALKER", 19,
                new Vector2(0f, 1f), new Vector2(18f, -12f), new Vector2(400f, 28f), TextAnchor.MiddleLeft);
            enemyNameText.color = new Color(0.98f, 0.78f, 0.76f);
            enemyHealthFill = CreateBar("Enemy_Health", enemyPanel, new Vector2(0f, 1f),
                new Vector2(18f, -50f), new Vector2(404f, 17f), new Color(0.78f, 0.16f, 0.20f));
            enemyHealthText = CreateText("Enemy_Health_Value", enemyPanel, "190 / 190", 14,
                new Vector2(1f, 1f), new Vector2(-12f, -72f), new Vector2(145f, 20f), TextAnchor.MiddleRight);
            enemyHealthText.color = new Color(0.93f, 0.85f, 0.85f);
            enemyPanel.gameObject.SetActive(false);
        }



        private void BuildDamageVignette(Transform parent)
        {
            var overlay = new GameObject("Damage_Vignette", typeof(RectTransform), typeof(Image));
            overlay.transform.SetParent(parent, false);
            var rect = overlay.GetComponent<RectTransform>();
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;

            damageVignette = overlay.GetComponent<Image>();
            damageVignette.sprite = GetDamageVignetteSprite();
            damageVignette.color = new Color(1f, 1f, 1f, 0f);
            damageVignette.raycastTarget = false;
        }

        private static Sprite GetDamageVignetteSprite()
        {
            if (sharedDamageVignetteSprite != null) return sharedDamageVignetteSprite;

            const int resolution = 128;
            var pixels = new Color32[resolution * resolution];
            for (int y = 0; y < resolution; y++)
            {
                for (int x = 0; x < resolution; x++)
                {
                    float nx = (x / (resolution - 1f)) * 2f - 1f;
                    float ny = (y / (resolution - 1f)) * 2f - 1f;
                    float distance = Mathf.Sqrt(nx * nx + ny * ny) * 0.7071f;
                    float edge = Mathf.InverseLerp(0.30f, 0.98f, distance);
                    float smooth = edge * edge * (3f - 2f * edge);
                    byte alpha = (byte)Mathf.RoundToInt(smooth * 218f);
                    pixels[y * resolution + x] = new Color32(132, 12, 18, alpha);
                }
            }

            var texture = new Texture2D(resolution, resolution, TextureFormat.RGBA32, false)
            {
                name = "EOTR_Damage_Vignette",
                filterMode = FilterMode.Bilinear,
                wrapMode = TextureWrapMode.Clamp
            };
            texture.SetPixels32(pixels);
            texture.Apply(false, true);
            sharedDamageVignetteSprite = Sprite.Create(texture,
                new Rect(0f, 0f, resolution, resolution), new Vector2(0.5f, 0.5f));
            sharedDamageVignetteSprite.name = "EOTR_Damage_Vignette_Sprite";
            return sharedDamageVignetteSprite;
        }

        private void BuildPauseMenu(Transform parent)
        {
            var pauseRect = CreateCircle("Pause_Button", parent, new Vector2(0.5f, 1f),
                new Vector2(82f, 82f), new Vector2(510f, -42f), new Color(0.10f, 0.22f, 0.28f, 0.92f));
            var pauseButton = pauseRect.gameObject.AddComponent<Button>();
            pauseButton.targetGraphic = pauseRect.GetComponent<Graphic>();
            pauseButton.onClick.AddListener(TogglePause);
            var pauseLabel = CreateText("Pause_Label", pauseRect, "Ⅱ", 30, new Vector2(0.5f, 0.5f),
                Vector2.zero, new Vector2(82f, 82f), TextAnchor.MiddleCenter);
            pauseLabel.raycastTarget = false;
            pauseLabel.color = Color.white;
            pauseLabel.fontStyle = FontStyle.Bold;

            var overlay = new GameObject("Pause_Overlay", typeof(RectTransform), typeof(Image));
            overlay.transform.SetParent(parent, false);
            var overlayRect = overlay.GetComponent<RectTransform>();
            overlayRect.anchorMin = Vector2.zero;
            overlayRect.anchorMax = Vector2.one;
            overlayRect.offsetMin = Vector2.zero;
            overlayRect.offsetMax = Vector2.zero;
            overlay.GetComponent<Image>().color = new Color(0.008f, 0.018f, 0.03f, 0.82f);
            pauseOverlay = overlay;

            var card = CreatePanel("Pause_Card", overlay.transform, new Vector2(0.5f, 0.5f),
                new Vector2(600f, 520f), Vector2.zero, new Color(0.025f, 0.065f, 0.085f, 0.98f));
            var title = CreateText("Pause_Title", card, "PAUSED", 36, new Vector2(0.5f, 1f),
                new Vector2(0f, -30f), new Vector2(520f, 60f), TextAnchor.MiddleCenter);
            title.color = new Color(0.83f, 0.94f, 0.97f);
            title.fontStyle = FontStyle.Bold;

            CreateWideButton(card, "Resume_Button", "RESUME", new Vector2(0f, -155f),
                new Color(0.12f, 0.48f, 0.55f, 0.98f), ResumeGame);
            CreateWideButton(card, "Restart_Button", "RESTART ENCOUNTER", new Vector2(0f, -250f),
                new Color(0.30f, 0.34f, 0.40f, 0.98f), RestartEncounter);
            CreateWideButton(card, "Quit_Button", "EXIT GAME", new Vector2(0f, -345f),
                new Color(0.42f, 0.18f, 0.20f, 0.98f), QuitGame);

            pauseOverlay.SetActive(false);
        }

        private static void CreateWideButton(Transform parent, string name, string label,
            Vector2 offset, Color color, UnityEngine.Events.UnityAction action)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var rect = go.GetComponent<RectTransform>();
            rect.anchorMin = rect.anchorMax = new Vector2(0.5f, 1f);
            rect.pivot = new Vector2(0.5f, 1f);
            rect.sizeDelta = new Vector2(440f, 70f);
            rect.anchoredPosition = offset;
            var image = go.GetComponent<Image>();
            image.color = color;
            var button = go.AddComponent<Button>();
            button.targetGraphic = image;
            button.onClick.AddListener(action);
            var text = CreateText(name + "_Label", rect, label, 21, new Vector2(0.5f, 0.5f),
                Vector2.zero, rect.sizeDelta, TextAnchor.MiddleCenter);
            text.raycastTarget = false;
            text.color = Color.white;
            text.fontStyle = FontStyle.Bold;
        }

        private void TogglePause()
        {
            if (pauseOverlay == null) return;
            if (Time.timeScale > 0f)
            {
                Time.timeScale = 0f;
                pauseOverlay.SetActive(true);
            }
            else
            {
                ResumeGame();
            }
        }

        private void ResumeGame()
        {
            if (pauseOverlay != null) pauseOverlay.SetActive(false);
            Time.timeScale = 1f;
        }

        private void RestartEncounter()
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }

        private void QuitGame()
        {
            Time.timeScale = 1f;
            Application.Quit();
        }

        private void LateUpdate()
        {
            if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
                TogglePause();
        }

        private void OnDestroy()
        {
            Time.timeScale = 1f;
        }

        private void BuildReviveOverlay(Transform parent)
        {
            revivePanel = CreatePanel("Rift_Recall_Panel", parent, new Vector2(0.5f, 0.5f),
                new Vector2(560f, 176f), Vector2.zero, new Color(0.015f, 0.035f, 0.055f, 0.91f)).gameObject;
            var title = CreateText("Rift_Recall_Title", revivePanel.transform, "RIFT RECALL", 30,
                new Vector2(0.5f, 1f), new Vector2(0f, -22f), new Vector2(500f, 48f), TextAnchor.MiddleCenter);
            title.color = new Color(0.60f, 0.88f, 0.98f);
            title.fontStyle = FontStyle.Bold;
            var subtitle = CreateText("Rift_Recall_Subtitle", revivePanel.transform,
                "THE LAST CHECKPOINT REMEMBERS YOU", 15,
                new Vector2(0.5f, 0.5f), new Vector2(0f, 8f), new Vector2(500f, 32f), TextAnchor.MiddleCenter);
            subtitle.color = new Color(0.76f, 0.83f, 0.87f);
            reviveCountdownText = CreateText("Rift_Recall_Countdown", revivePanel.transform, "RECALLED IN  3", 18,
                new Vector2(0.5f, 0f), new Vector2(0f, 20f), new Vector2(500f, 32f), TextAnchor.MiddleCenter);
            reviveCountdownText.color = new Color(0.25f, 0.82f, 0.95f);
            reviveCountdownText.fontStyle = FontStyle.Bold;
            revivePanel.SetActive(false);
        }

        private static RectTransform CreatePanel(string name, Transform parent, Vector2 anchor,
            Vector2 size, Vector2 offset, Color color)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var rect = go.GetComponent<RectTransform>();
            rect.anchorMin = rect.anchorMax = anchor;
            rect.pivot = new Vector2(anchor.x, anchor.y);
            rect.sizeDelta = size;
            rect.anchoredPosition = offset;
            go.GetComponent<Image>().color = color;
            return rect;
        }

        private static Image CreateBar(string name, Transform parent, Vector2 anchor,
            Vector2 offset, Vector2 size, Color fillColor)
        {
            var background = new GameObject(name + "_Background", typeof(RectTransform), typeof(Image));
            background.transform.SetParent(parent, false);
            var bgRect = background.GetComponent<RectTransform>();
            bgRect.anchorMin = bgRect.anchorMax = anchor;
            bgRect.pivot = new Vector2(anchor.x, anchor.y);
            bgRect.sizeDelta = size;
            bgRect.anchoredPosition = offset;
            background.GetComponent<Image>().color = new Color(0.015f, 0.025f, 0.035f, 0.94f);

            var fill = new GameObject(name + "_Fill", typeof(RectTransform), typeof(Image));
            fill.transform.SetParent(background.transform, false);
            var rect = fill.GetComponent<RectTransform>();
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = new Vector2(2f, 2f);
            rect.offsetMax = new Vector2(-2f, -2f);
            var image = fill.GetComponent<Image>();
            image.color = fillColor;
            image.type = Image.Type.Filled;
            image.fillMethod = Image.FillMethod.Horizontal;
            image.fillOrigin = (int)Image.OriginHorizontal.Left;
            image.fillAmount = 1f;
            return image;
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

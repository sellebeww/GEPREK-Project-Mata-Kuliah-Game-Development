using System.Collections.Generic;
using Geprek.Core;
using Geprek.Data;
using UnityEngine;
using UnityEngine.UI;

namespace Geprek.UI
{
    public partial class UIRoot
    {
        // ---- target harian ----
        RectTransform _objectiveBox;
        readonly List<(Text label, Image tick)> _objectiveRows = new();

        // ---- jam sibuk ----
        RectTransform _rushBanner;
        Image _rushWindow;
        float _rushTimer;
        float _objectiveRefreshTimer;
        bool _rushActive;

        const int MaxObjectiveRows = 2;

        Image _ambient;
        RawImage _vignette;
        float _dayT;

        static readonly (float t, Color c)[] AmbientKeys =
        {
            (0f,    new Color(0.62f, 0.78f, 1f,    0.10f)),
            (0.35f, new Color(1f,    1f,    1f,    0f)),
            (0.65f, new Color(1f,    0.86f, 0.60f, 0.05f)),
            (0.85f, new Color(1f,    0.62f, 0.32f, 0.14f)),
            (1f,    new Color(0.92f, 0.45f, 0.30f, 0.20f)),
        };
        static readonly Color NightAmbient = new(0.18f, 0.22f, 0.48f, 0.22f);

        void BuildDayLayer()
        {
            _ambient = UIFactory.Raw("Ambient", _screen, new Color(1f, 1f, 1f, 0f));
            UIFactory.Stretch(_ambient.rectTransform);
            _ambient.raycastTarget = false;
            _ambient.rectTransform.SetAsFirstSibling();
            var vignette = Resources.Load<Texture2D>("Art/vignette");
            if (vignette != null)
            {
                var rect = UIFactory.Rect("Vignette", _screen);
                UIFactory.Stretch(rect);
                _vignette = rect.gameObject.AddComponent<RawImage>();
                _vignette.texture = vignette;
                _vignette.raycastTarget = false;
                rect.SetAsFirstSibling();
            }
            BuildObjectiveBox();
            BuildRushBanner();
        }

        static Color AmbientAt(float t)
        {
            for (int i = 1; i < AmbientKeys.Length; i++)
                if (t <= AmbientKeys[i].t)
                    return Color.Lerp(AmbientKeys[i - 1].c, AmbientKeys[i].c,
                        Mathf.InverseLerp(AmbientKeys[i - 1].t, AmbientKeys[i].t, t));
            return AmbientKeys[^1].c;
        }

        void TickAmbient(float dt)
        {
            if (_ambient == null || Game == null) return;
            var target = new Color(1f, 1f, 1f, 0f);
            if (Game.State is GameState.DayOperating or GameState.DayClosing or GameState.Paused)
            {
                target = AmbientAt(_dayT);
                if (_rushActive) target = Color.Lerp(target, new Color(1f, 0.5f, 0.2f, target.a + 0.06f),
                                                     0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 3f));
            }
            else if (Game.State == GameState.NightHome) target = NightAmbient;
            _ambient.color = Color.Lerp(_ambient.color, target, Mathf.Clamp01(dt * 2.5f));
            if (_vignette != null)
                _vignette.enabled = Game.State is GameState.DayOperating or GameState.DayClosing or GameState.Paused
                    or GameState.NightHome or GameState.DayBriefing or GameState.DayReport;
        }

        /// <summary>Kotak target harian, tepat di bawah jam. Sengaja ringkas supaya tidak menutupi dapur.</summary>
        void BuildObjectiveBox()
        {
            var box = UIFactory.Panel("Objectives", _hud, new Color(0.16f, 0.12f, 0.10f, 0.80f));
            _objectiveBox = box.rectTransform;
            UIFactory.Anchor(_objectiveBox, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                             new Vector2(0f, -80f), new Vector2(392f, 30f));

            for (int i = 0; i < MaxObjectiveRows; i++)
            {
                var row = UIFactory.Rect($"Row{i}", _objectiveBox);
                UIFactory.Anchor(row, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                                 new Vector2(0f, -3f - i * 26f), new Vector2(376f, 24f));

                var tick = UIFactory.Icon("Tick", row, icons.check, new Vector2(18f, 18f));
                UIFactory.Anchor(tick.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f),
                                 new Vector2(2f, 0f), new Vector2(18f, 18f));

                var label = UIFactory.Label("Text", row, "", UIStyle.FontSmall, UIStyle.Cream, TextAnchor.MiddleLeft);
                UIFactory.Anchor(label.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f),
                                 new Vector2(24f, 0f), new Vector2(348f, 22f));

                row.gameObject.SetActive(false);
                _objectiveRows.Add((label, tick));
            }

            _objectiveBox.gameObject.SetActive(false);
        }

        void BuildRushBanner()
        {
            var box = UIFactory.Panel("RushBanner", _hud, UIStyle.ChiliDark);
            _rushBanner = box.rectTransform;
            UIFactory.Anchor(_rushBanner, new Vector2(0.5f, 1f), new Vector2(0.5f, 0f),
                             new Vector2(0f, -250f), new Vector2(420f, 58f));

            var label = UIFactory.Label("Text", _rushBanner, "JAM SIBUK!", UIStyle.FontHeading, Color.white,
                                        TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Stretch(label.rectTransform, 8f);
            UIFactory.Outline(label, new Color(0.35f, 0.06f, 0.05f, 0.95f), new Vector2(2f, -2f));

            _rushBanner.gameObject.SetActive(false);
        }

        // ---------------------------------------------------------------- pembaruan

        void OnDayStartedDay(DayPlanDef plan, int dayNumber)
        {
            RefreshObjectives();
            RefreshRushWindow(plan);
        }

        /// <summary>Tandai rentang jam sibuk di bilah jam supaya pemain bisa bersiap.</summary>
        void RefreshRushWindow(DayPlanDef plan)
        {
            if (_dayBarBg == null) return;

            if (_rushWindow == null)
            {
                _rushWindow = UIFactory.Raw("RushWindow", _dayBarBg.transform, new Color(1f, 0.55f, 0.25f, 0.55f));
                _rushWindow.raycastTarget = false;
                _rushWindow.rectTransform.SetAsFirstSibling();
            }

            bool on = plan != null && plan.hasLunchRush;
            _rushWindow.gameObject.SetActive(on);
            if (!on) return;

            float w = _dayBarBg.rectTransform.rect.width;
            float x0 = plan.rushStart * w;
            float x1 = plan.rushEnd * w;
            UIFactory.Anchor(_rushWindow.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f),
                             new Vector2(x0, 0f), new Vector2(Mathf.Max(4f, x1 - x0), 8f));
        }

        void RefreshObjectives()
        {
            var game = Game;
            if (_objectiveBox == null || game == null) return;

            var list = game.TodayObjectives;
            bool any = list != null && list.Count > 0;
            _objectiveBox.gameObject.SetActive(any && game.State is GameState.DayOperating or GameState.DayClosing);
            if (!any) return;

            int rows = Mathf.Min(list.Count, MaxObjectiveRows);
            _objectiveBox.sizeDelta = new Vector2(392f, 6f + rows * 26f);

            for (int i = 0; i < _objectiveRows.Count; i++)
            {
                bool show = i < rows;
                _objectiveRows[i].label.transform.parent.gameObject.SetActive(show);
                if (!show) continue;

                var obj = list[i];
                bool met = obj.IsMet(game.Today);
                _objectiveRows[i].label.text = $"{obj.Describe()}  <b>{obj.Progress(game.Today)}</b>";
                _objectiveRows[i].label.color = met ? new Color(0.62f, 0.94f, 0.62f) : UIStyle.Cream;
                _objectiveRows[i].tick.sprite = met ? icons.check : icons.alert;
                _objectiveRows[i].tick.color = met ? new Color(0.62f, 0.94f, 0.62f) : new Color(0.85f, 0.8f, 0.7f, 0.8f);
            }
        }

        void OnLunchRushChanged(bool active)
        {
            _rushActive = active;
            if (!active) return;

            _rushTimer = 2.6f;
            if (_rushBanner != null)
            {
                _rushBanner.gameObject.SetActive(true);
                _rushBanner.localScale = Vector3.one;
            }
            Audio.AudioManager.Play(SfxId.Notify);
        }

        void TickDayLayer(float dt)
        {
            TickAmbient(dt);
            // spanduk jam sibuk turun, menahan sebentar, lalu naik lagi
            if (_rushBanner != null && _rushBanner.gameObject.activeSelf)
            {
                _rushTimer -= dt;
                float slideIn = Mathf.Clamp01((2.6f - _rushTimer) / 0.28f);
                float slideOut = Mathf.Clamp01(_rushTimer / 0.3f);
                float k = Mathf.Min(slideIn, slideOut);
                _rushBanner.anchoredPosition = new Vector2(0f, Mathf.Lerp(40f, -250f, k));
                if (_rushTimer <= 0f) _rushBanner.gameObject.SetActive(false);
            }

            _objectiveRefreshTimer -= dt;
            if (_objectiveRefreshTimer <= 0f && Game != null && Game.State is GameState.DayOperating or GameState.DayClosing)
            {
                _objectiveRefreshTimer = .2f;
                RefreshObjectives();
            }
        }

    }
}

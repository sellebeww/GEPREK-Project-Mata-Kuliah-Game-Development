using UnityEngine;
using UnityEngine.UI;

namespace Geprek.UI
{
    /// <summary>
    /// Layar muat saat game dibuka: ilustrasi, logo, tips bergilir, dan bilah progres, lalu memudar
    /// ke menu utama. Memakai waktu tak-berskala supaya tetap jalan walau timeScale 0.
    /// </summary>
    public partial class UIRoot
    {
        const float LoadingHold = 1.7f;   // lama bilah terisi
        const float LoadingFade = 0.45f;  // lama memudar

        static readonly string[] LoadingTips =
        {
            "Angkat ayam saat keemasan. Terlalu lama, jadi gosong!",
            "Tahan tombol interaksi untuk menggeprek sampai sambalnya meresap.",
            "Pelanggan punya batas sabar. Layani yang paling mendesak dulu.",
            "Posting di media sosial malam hari untuk mengundang lebih banyak pelanggan.",
            "Karyawan bisa memasak, mengantar pesanan, dan menjaga kasir untukmu.",
            "Jam sibuk datang tengah hari. Siapkan bahan sebelum antrean memanjang.",
        };

        RectTransform _loading;
        CanvasGroup _loadingGroup;
        Image _loadingFill;
        float _loadingTime;

        void BuildLoading()
        {
            _loading = NewPanel("Loading", false);
            _loading.SetAsLastSibling();   // di atas semua panel lain
            _loadingGroup = _loading.gameObject.AddComponent<CanvasGroup>();

            var bg = UIFactory.Raw("Bg", _loading, new Color(0.10f, 0.06f, 0.035f));
            UIFactory.Stretch(bg.rectTransform);

            var artwork = Resources.Load<Texture2D>("Art/loading_geprek");
            if (artwork != null)
            {
                var artRect = UIFactory.Rect("Illustration", bg.transform);
                UIFactory.Stretch(artRect);
                var art = artRect.gameObject.AddComponent<RawImage>();
                art.texture = artwork;
                art.raycastTarget = false;
                var fit = artRect.gameObject.AddComponent<AspectRatioFitter>();
                fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
                fit.aspectRatio = (float)artwork.width / artwork.height;
            }

            var shade = UIFactory.Raw("Shade", _loading, new Color(0.08f, 0.045f, 0.025f, 0.78f));
            shade.rectTransform.anchorMin = Vector2.zero;
            shade.rectTransform.anchorMax = new Vector2(1f, 0f);
            shade.rectTransform.pivot = Vector2.zero;
            shade.rectTransform.sizeDelta = new Vector2(0f, 150f);
            shade.raycastTarget = false;

            var logo = UIFactory.Label("Logo", _loading, "GEPREK!", UIStyle.FontDisplay, UIStyle.Gold,
                                       TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Anchor(logo.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f),
                             new Vector2(0f, -36f), new Vector2(520f, 100f));
            UIFactory.Outline(logo, UIStyle.ChiliDark, new Vector2(2f, -3f));

            var tip = UIFactory.Label("Tip", _loading, LoadingTips[Random.Range(0, LoadingTips.Length)],
                                      UIStyle.FontBody, UIStyle.Cream, TextAnchor.MiddleCenter);
            UIFactory.Anchor(tip.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                             new Vector2(0f, 74f), new Vector2(820f, 44f));

            var track = UIFactory.Raw("Track", _loading, new Color(0.98f, 0.95f, 0.88f, 0.22f));
            UIFactory.Anchor(track.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                             new Vector2(0f, 46f), new Vector2(420f, 10f));
            track.raycastTarget = false;

            _loadingFill = UIFactory.Raw("Fill", track.transform, UIStyle.Gold);
            _loadingFill.rectTransform.anchorMin = Vector2.zero;
            _loadingFill.rectTransform.anchorMax = new Vector2(0f, 1f);
            _loadingFill.rectTransform.pivot = new Vector2(0f, 0.5f);
            _loadingFill.rectTransform.offsetMin = Vector2.zero;
            _loadingFill.rectTransform.offsetMax = Vector2.zero;
            _loadingFill.raycastTarget = false;

            _loading.gameObject.SetActive(true);
            _loadingTime = 0f;
        }

        void TickLoading(float dt)
        {
            if (_loading == null || !_loading.gameObject.activeSelf) return;
            _loadingTime += dt;
            // SetPanel menaikkan panel yang dibuka ke paling atas; layar muat harus tetap di atasnya
            if (_loading.GetSiblingIndex() != _loading.parent.childCount - 1) _loading.SetAsLastSibling();

            float fill = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(_loadingTime / LoadingHold));
            _loadingFill.rectTransform.anchorMax = new Vector2(fill, 1f);

            float fade = Mathf.Clamp01((_loadingTime - LoadingHold) / LoadingFade);
            _loadingGroup.alpha = 1f - fade;
            _loadingGroup.blocksRaycasts = fade < 1f;
            if (fade >= 1f) _loading.gameObject.SetActive(false);
        }
    }
}

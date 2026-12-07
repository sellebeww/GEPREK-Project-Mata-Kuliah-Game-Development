using UnityEngine;

namespace Geprek.UI
{
    [RequireComponent(typeof(CanvasGroup))]
    public class UIPop : MonoBehaviour
    {
        const float Duration = 0.2f;
        CanvasGroup _group;
        float _t = 1f;

        public void Play()
        {
            _group ??= GetComponent<CanvasGroup>();
            _t = 0f;
            Apply();
        }

        void Update()
        {
            if (_t >= 1f) return;
            _t = Mathf.Min(1f, _t + Time.unscaledDeltaTime / Duration);
            Apply();
        }

        void Apply()
        {
            const float back = 1.6f;
            float x = _t - 1f;
            float ease = 1f + (back + 1f) * x * x * x + back * x * x;
            transform.localScale = Vector3.one * Mathf.LerpUnclamped(0.92f, 1f, ease);
            _group.alpha = Mathf.Clamp01(_t * 1.8f);
        }
    }
}

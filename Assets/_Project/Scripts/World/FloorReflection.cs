using UnityEngine;

namespace Geprek.World
{
    public class FloorReflection : MonoBehaviour
    {
        public static float Strength;
        const int ReflectionOrder = -1975;

        SpriteRenderer _source, _mirror;

        void Awake()
        {
            _source = GetComponent<SpriteRenderer>();
            var go = new GameObject("Pantulan");
            go.transform.SetParent(transform.parent, false);
            _mirror = go.AddComponent<SpriteRenderer>();
            _mirror.sortingOrder = ReflectionOrder;
            _mirror.flipY = true;
        }

        void LateUpdate()
        {
            if (_source == null || _mirror == null) return;
            bool show = Strength > 0.01f && _source.enabled && _source.sprite != null;
            _mirror.enabled = show;
            if (!show) return;
            _mirror.sprite = _source.sprite;
            _mirror.flipX = _source.flipX;
            var p = transform.localPosition;
            _mirror.transform.localPosition = new Vector3(p.x, -p.y, 0f);
            _mirror.transform.localScale = transform.localScale;
            var c = _source.color;
            _mirror.color = new Color(c.r * 0.9f, c.g * 0.88f, c.b * 0.85f, c.a * Strength);
        }

        void OnDestroy()
        {
            if (_mirror != null) Destroy(_mirror.gameObject);
        }
    }
}

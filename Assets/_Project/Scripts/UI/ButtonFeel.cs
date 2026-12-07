using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Geprek.UI
{
    public class ButtonFeel : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, IPointerDownHandler, IPointerUpHandler
    {
        Selectable _selectable;
        bool _hover, _down;
        float _scale = 1f;

        void Awake() => _selectable = GetComponent<Selectable>();

        void OnDisable()
        {
            _hover = _down = false;
            _scale = 1f;
            transform.localScale = Vector3.one;
        }

        public void OnPointerEnter(PointerEventData e) => _hover = true;
        public void OnPointerExit(PointerEventData e) { _hover = false; _down = false; }
        public void OnPointerDown(PointerEventData e) => _down = true;
        public void OnPointerUp(PointerEventData e) => _down = false;

        void Update()
        {
            bool live = _selectable == null || _selectable.IsInteractable();
            float target = !live ? 1f : _down ? 0.95f : _hover ? 1.04f : 1f;
            _scale = Mathf.MoveTowards(_scale, target, Time.unscaledDeltaTime * 1.6f);
            transform.localScale = new Vector3(_scale, _scale, 1f);
        }
    }
}

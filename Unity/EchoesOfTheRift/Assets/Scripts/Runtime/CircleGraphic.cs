using UnityEngine;
using UnityEngine.UI;

namespace EchoesOfTheRift
{
    public sealed class CircleGraphic : Image
    {
        [SerializeField, Range(16, 96)] private int segments = 48;

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            float radius = Mathf.Min(rectTransform.rect.width, rectTransform.rect.height) * 0.5f;
            Vector2 center = rectTransform.rect.center;
            UIVertex vertex = UIVertex.simpleVert;
            vertex.color = color;
            vertex.position = center;
            vh.AddVert(vertex);
            for (int i = 0; i <= segments; i++)
            {
                float angle = Mathf.PI * 2f * i / segments;
                vertex.position = center + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * radius;
                vh.AddVert(vertex);
            }
            for (int i = 1; i <= segments; i++) vh.AddTriangle(0, i, i + 1);
        }
    }
}

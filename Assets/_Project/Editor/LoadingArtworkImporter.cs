using UnityEditor;
using UnityEngine;

namespace Geprek.EditorTools
{
    /// <summary>Ilustrasi layar muat: tekstur biasa (bukan sprite), tajam, tanpa mipmap.</summary>
    public sealed class LoadingArtworkImporter : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            if (assetPath != "Assets/_Project/Resources/Art/loading_geprek.png") return;
            var importer = (TextureImporter)assetImporter;
            importer.textureType = TextureImporterType.Default;
            importer.mipmapEnabled = false;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.filterMode = FilterMode.Bilinear;
            importer.maxTextureSize = 2048;
            importer.textureCompression = TextureImporterCompression.CompressedHQ;
        }
    }
}

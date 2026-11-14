using UnityEditor;
using UnityEngine;

namespace Geprek.EditorTools
{
    /// <summary>
    /// Aset hasil render Blender (BlenderSource/) diimpor dengan aturan yang sama seperti
    /// sprite lain: PPU 128, Point, tanpa kompresi. Lantai/dinding (awalan floor_/wall_)
    /// berpivot tengah dan FullRect agar bisa di-tile; perabot berpivot bawah-tengah seperti
    /// sheet Household.
    /// </summary>
    public sealed class BlenderArtImporter : AssetPostprocessor
    {
        public const string Folder = "Assets/_Project/Art/Blender/";

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Folder, System.StringComparison.Ordinal)
                || !assetPath.EndsWith(".png", System.StringComparison.OrdinalIgnoreCase)) return;

            var importer = (TextureImporter)assetImporter;
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = 128f;
            importer.filterMode = FilterMode.Point;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.crunchedCompression = false;
            importer.mipmapEnabled = false;
            importer.alphaIsTransparency = true;
            importer.npotScale = TextureImporterNPOTScale.None;
            importer.wrapMode = TextureWrapMode.Repeat;
            importer.maxTextureSize = 1024;

            var name = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            bool surface = name.StartsWith("floor_") || name.StartsWith("wall_");
            var settings = new TextureImporterSettings();
            importer.ReadTextureSettings(settings);
            settings.spriteMeshType = SpriteMeshType.FullRect;
            settings.spriteAlignment = (int)SpriteAlignment.Custom;
            settings.spritePivot = surface ? new Vector2(0.5f, 0.5f) : new Vector2(0.5f, 0f);
            importer.SetTextureSettings(settings);
        }
    }
}

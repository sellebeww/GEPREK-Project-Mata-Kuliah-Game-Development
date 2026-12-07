using System.Collections.Generic;
using System.Linq;
using Geprek.Customers;
using Geprek.World;
using UnityEditor;
using UnityEngine;

namespace Geprek.EditorTools
{
    public static partial class GeprekBuilder
    {
        static void BuildDecorUpgrades(Transform root, BusinessSpec spec, Layout L)
        {
            var decor = Go("DekorUpgrade", root).transform;
            float left = spec.min.x, right = spec.max.x, width = right - left;
            float wallY = L.wallBandY + 0.5f;

            var row0 = root.Find("Dining").Cast<Transform>()
                .Where(t => Mathf.Abs(t.localPosition.y - L.tableY[0]) < 0.05f)
                .Select(t => t.localPosition.x).OrderBy(x => x).ToList();
            var gaps = new List<float>();
            for (int i = 1; i < row0.Count; i++) gaps.Add((row0[i - 1] + row0[i]) * 0.5f);
            float midTable = row0.Count > 0 ? row0[row0.Count / 2] : 0f;
            float gapY = L.tableY[0] + 0.15f;

            void Item(string id, int level, string name, Sprite sprite, Vector3 pos, float scale, int order = int.MinValue)
            {
                var sr = Deco(decor, name, sprite, pos, scale, order);
                var d = sr.gameObject.AddComponent<DecorUpgrade>();
                d.upgradeId = id; d.minLevel = level;
                sr.gameObject.SetActive(false);
            }

            void Lamp(int level, float x)
            {
                Item("lampu", level, "LampuBerdiri", House("floor_lamp"), new Vector3(x, gapY, 0f), 0.8f);
                var glowGo = Go("CahayaLampu", decor, new Vector3(x, gapY + 0.3f, 0f));
                var glow = glowGo.AddComponent<SpriteRenderer>();
                glow.sprite = Ui("glow");
                glow.sortingOrder = FloorOrder + 8;
                glow.color = new Color(1f, 0.8f, 0.45f, 0.22f);
                glowGo.transform.localScale = new Vector3(2.6f, 1.9f, 1f);
                var d = glowGo.AddComponent<DecorUpgrade>();
                d.upgradeId = "lampu"; d.minLevel = level;
                glowGo.SetActive(false);
            }

            Item("tanaman", 1, "PotKiri", House("plant_small"), new Vector3(left + 0.55f, L.laneY - 1.1f, 0f), 0.75f);
            if (gaps.Count > 2) Item("tanaman", 1, "PotTengah", House("plant_small"), new Vector3(gaps[gaps.Count / 2], gapY, 0f), 0.7f);
            foreach (float f in new[] { 0.24f, 0.5f, 0.76f })
                Item("tanaman", 2, "TanamanGantung", Env("hanging_plant"), new Vector3(left + width * f, wallY + 0.15f, 0f), 0.55f, DecorOrder + 5);
            Item("tanaman", 3, "BakTanamanKiri", Env("planter"), new Vector3(left + 0.7f, L.tableY[0] - 0.9f, 0f), 0.85f);
            Item("tanaman", 3, "BakTanamanKanan", Env("planter"), new Vector3(right - 1.9f, L.tableY[0] - 0.9f, 0f), 0.85f);

            if (gaps.Count > 0) { Lamp(1, gaps[0]); Lamp(1, gaps[gaps.Count - 1]); }
            for (int i = 1; i < gaps.Count - 1; i++) if (gaps.Count < 4 || i != gaps.Count / 2) Lamp(2, gaps[i]);

            Item("hiasan", 1, "FotoDinding", Env("family_photo"), new Vector3(left + width * 0.53f, wallY, 0f), 0.5f, DecorOrder + 5);
            Item("hiasan", 1, "Cermin", Env("mirror"), new Vector3(left + width * 0.66f, wallY, 0f), 0.5f, DecorOrder + 5);
            Item("hiasan", 2, "PapanKayu", Env("sign_wood"), new Vector3(left + width * 0.4f, wallY + 0.05f, 0f), 0.55f, DecorOrder + 5);
            Item("hiasan", 2, "PapanMenuTamu", House("chalkboard"), new Vector3(right - 2.2f, L.laneY - 0.45f, 0f), 0.7f);

            Item("karpet", 1, "KarpetTengah", Env("rug_red"), new Vector3(midTable, L.tableY[0] + 0.2f, 0f), 1.6f, FloorOrder + 6);
            Item("karpet", 2, "KursiTunggu1", Env("armchair"), new Vector3(left + 0.75f, L.laneY + 0.25f, 0f), 0.6f);
            Item("karpet", 2, "KursiTunggu2", Env("armchair"), new Vector3(left + 2.6f, L.laneY + 0.25f, 0f), 0.6f);

            if (spec.reflection > 0f) MirrorDining(root, spec.reflection);
        }

        static void MirrorDining(Transform root, float strength)
        {
            foreach (Transform group in root.Find("Dining"))
            {
                var holder = Go("Pantulan", group).transform;
                foreach (string part in new[] { "Table", "StoolL", "StoolR" })
                {
                    var src = group.Find(part)?.GetComponent<SpriteRenderer>();
                    if (src == null) continue;
                    var p = src.transform.localPosition;
                    var sr = Sr(part, holder, src.sprite, new Vector3(p.x, -p.y, 0f), FloorOrder + 19);
                    sr.flipY = true;
                    sr.color = new Color(0.92f, 0.88f, 0.84f, strength * 0.8f);
                    sr.transform.localScale = src.transform.localScale;
                }
                var seat = group.GetComponentInChildren<Seat>(true);
                if (seat == null) continue;
                var so = new SerializedObject(seat);
                var visuals = so.FindProperty("visuals");
                visuals.arraySize++;
                visuals.GetArrayElementAtIndex(visuals.arraySize - 1).objectReferenceValue = holder.gameObject;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
        }
    }
}

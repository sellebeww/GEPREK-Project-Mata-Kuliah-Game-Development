using UnityEngine;

namespace Geprek.Data
{
    /// <summary>Semua angka penyetelan game dikumpulkan di sini supaya gampang di-balance.</summary>
    [CreateAssetMenu(menuName = "Geprek/Game Config", fileName = "GameConfig")]
    public class GameConfig : ScriptableObject
    {
        [Header("Waktu")]
        [Tooltip("Lama satu hari operasional dalam detik nyata.")]
        public float dayLengthSeconds = 150f;
        [Tooltip("Tambahan durasi setiap hari berikutnya.")]
        public float dayLengthStep = 30f;
        [Tooltip("Batas durasi satu hari.")]
        public float dayLengthMax = 300f;

        public float DayLengthFor(int dayNumber) =>
            Mathf.Min(dayLengthMax, dayLengthSeconds + dayLengthStep * Mathf.Max(0, dayNumber - 1));
        public int openHour = 9;
        public int closeHour = 17;
        [Tooltip("Batas waktu setelah tutup untuk menghabiskan pelanggan sisa.")]
        public float closingGraceSeconds = 45f;

        [Header("Pemain")]
        public float baseMoveSpeed = 4.2f;
        [Tooltip("Jarak maksimal untuk bisa berinteraksi dengan stasiun.")]
        public float interactRadius = 1.15f;

        [Header("Pelanggan")]
        [Tooltip("Kesabaran dasar pelanggan dalam detik, sebelum semua pengali.")]
        public float basePatience = 34f;
        [Tooltip("Lama pelanggan makan sebelum pergi.")]
        public float eatDuration = 4f;
        [Tooltip("Maksimal pelanggan mengantre saat semua kursi penuh.")]
        public int maxQueue = 3;

        [Header("Penilaian")]
        [Tooltip("Sisa kesabaran di atas nilai ini dihitung pelayanan sempurna.")]
        public float perfectThreshold = 0.6f;
        [Tooltip("Sisa kesabaran di atas nilai ini dihitung pelayanan baik.")]
        public float goodThreshold = 0.25f;
        public float perfectPayBonus = 1.35f;
        public float goodPayBonus = 1.0f;
        public float latePayBonus = 0.7f;
        [Tooltip("Penalti reputasi saat pelanggan kabur.")]
        public float reputationLossPerAbandon = 0.06f;
        [Tooltip("Tambahan reputasi saat pelayanan sempurna.")]
        public float reputationGainPerPerfect = 0.02f;

        [Header("Ekonomi")]
        public int startingMoney = 50000;
        [Tooltip("Biaya bahan harian yang dipotong otomatis saat tutup.")]
        public int dailyIngredientCost = 8000;
        [Tooltip("Bagian omzet pelanggan yang habis untuk bahan, 0.3 berarti 30%.")]
        [Range(0f, 0.8f)] public float ingredientCostPerServing = 0.3f;

        [Header("Progresi")]
        [Tooltip("XP yang dibutuhkan untuk naik ke level 2. Level berikutnya dikali growth.")]
        public int xpForLevel2 = 60;
        public float xpGrowth = 1.45f;
        public int maxLevel = 12;

        [Header("Promosi malam")]
        public int promoCost = 12000;
        [Tooltip("Tambahan reputasi tiap kali promosi medsos berhasil.")]
        public float promoReputationGain = 0.12f;

        public int vloggerCost = 40000;
        public float postReputationGain = 0.03f;
        public float promoCustomerBonus = 0.12f;
        public float discountCustomerBonus = 0.25f;
        [Tooltip("Pengali harga jual saat diskon diumumkan.")]
        public float discountPriceScale = 0.82f;

        [Header("Reputasi")]
        [Tooltip("Reputasi dipakai sebagai pengali jumlah pelanggan harian.")]
        public float reputationToCustomerBonus = 0.5f;

        [Header("Masak")]
        [Tooltip("Bagian awal jendela matang yang dihitung PAS.")]
        [Range(0.2f, 0.8f)] public float perfectFryWindow = 0.45f;

        [Header("Keluarga")]
        [Tooltip("Modal dari Ayah, sekali per arc.")]
        public int fatherGift = 25000;

        [Header("Karyawan")]
        public int staffSalary = 15000;
        public int staffMaxCount = 4;
        public int staffMaxLevel = 5;
        public int staffHireBase = 90000;
        public float staffHireGrowth = 1.55f;
        public int staffUpgradeBase = 45000;
        public float staffUpgradeGrowth = 1.7f;

        [Header("Cabang")]
        public int branchOpenBase = 260000;
        public float branchOpenGrowth = 1.75f;
        public int branchBaseIncome = 32000;
        public int branchMaxLevel = 4;
        public int branchMaxStaff = 4;
        public int branchUpgradeBase = 120000;
        public float branchUpgradeGrowth = 1.8f;
        public int branchStaffCostBase = 25000;
        public int branchCostPerLevel = 8000;
        public int branchCostPerStaff = 6000;

        public static int ScaledCost(int baseCost, float growth, int steps) =>
            Mathf.RoundToInt(baseCost * Mathf.Pow(growth, steps) / 5000f) * 5000;

        public int StaffHireCost(int hired) => ScaledCost(staffHireBase, staffHireGrowth, hired);
        public int BranchOpenCost(int opened) => ScaledCost(branchOpenBase, branchOpenGrowth, opened);

        public int XpForLevel(int level)
        {
            if (level <= 1) return 0;
            float need = xpForLevel2;
            int total = 0;
            for (int i = 2; i <= level; i++)
            {
                total += Mathf.RoundToInt(need);
                need *= xpGrowth;
            }
            return total;
        }
    }
}

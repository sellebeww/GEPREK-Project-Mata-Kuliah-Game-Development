using System;
using Geprek.Data;
using UnityEngine;

namespace Geprek.Progression
{
    /// <summary>
    /// Satu cabang yang dibuka pada Arc 3. Cabang tidak dimainkan langsung —
    /// hasilnya masuk sebagai pemasukan harian, besarnya tergantung tingkat cabang,
    /// jumlah karyawan yang ditempatkan, dan reputasi bisnis secara keseluruhan.
    /// </summary>
    [Serializable]
    public class BranchInfo
    {
        public string id;
        public string name = "Cabang";
        public int level = 1;
        public int staffAssigned = 1;

        public int UpgradeCost(GameConfig cfg) => GameConfig.ScaledCost(cfg.branchUpgradeBase, cfg.branchUpgradeGrowth, level - 1);
        public int StaffCost(GameConfig cfg) => cfg.branchStaffCostBase * (staffAssigned + 1);

        /// <summary>Pemasukan harian cabang ini.</summary>
        public int DailyIncome(GameConfig cfg, float reputation)
        {
            float staffFactor = 0.6f + 0.25f * staffAssigned;
            float repFactor = 0.7f + reputation * 0.8f;
            return Mathf.RoundToInt(cfg.branchBaseIncome * level * staffFactor * repFactor / 1000f) * 1000;
        }

        /// <summary>Biaya operasional harian cabang, dipotong bersama gaji.</summary>
        public int DailyCost(GameConfig cfg) => cfg.branchCostPerLevel * level + cfg.branchCostPerStaff * staffAssigned;
    }
}

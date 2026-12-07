using System;
using Geprek.Core;
using Geprek.Data;
using UnityEngine;

namespace Geprek.Progression
{
    /// <summary>
    /// Data satu karyawan yang direkrut. Disimpan di save file, jadi isinya hanya
    /// tipe sederhana. Peran menentukan pekerjaan apa yang diambil di lapangan.
    /// </summary>
    [Serializable]
    public class StaffMember
    {
        public string id;
        public string displayName;
        public StaffRole role = StaffRole.Server;
        public int level = 1;

        [Tooltip("Gaji harian, dipotong otomatis saat warung tutup.")]
        public int salary = 15000;

        /// <summary>Pengali kecepatan kerja. Naik seiring level.</summary>
        public float Speed => 1f + (level - 1) * 0.18f;

        public int UpgradeCost(GameConfig cfg) => GameConfig.ScaledCost(cfg.staffUpgradeBase, cfg.staffUpgradeGrowth, level - 1);

        public string RoleName => role switch
        {
            StaffRole.Cook => "Juru Masak",
            StaffRole.Server => "Pramusaji",
            StaffRole.Cashier => "Kasir",
            _ => "Karyawan"
        };

        public string RoleDetail => role switch
        {
            StaffRole.Cook => "Menggoreng, menggeprek, lalu meracik porsi sesuai pesanan.",
            StaffRole.Server => "Mengantar porsi yang sudah jadi ke pelanggan.",
            StaffRole.Cashier => "Berjaga di kasir dan meningkatkan nilai penjualan.",
            _ => ""
        };
    }
}

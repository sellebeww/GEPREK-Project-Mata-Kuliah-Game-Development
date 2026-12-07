# Changelog

## Tiga hari per arc, dekorasi, rumah, pantulan (7 Desember 2026)

- Tiap arc kini 3 hari (total 9). Hari yang dipertahankan: Hari Pertama, Jam Makan Siang,
  Ujian Pertama; Pindah ke Ruko, Jam Sibuk Ganda, Evaluasi Ruko; Buka Restoran, Akhir Pekan,
  Presentasi Akhir. Aset hari ke-4 dan ke-5 dihapus.
- Durasi hari bertahap: 2:30, naik 30 detik tiap hari, maks 5:00 (`GameConfig.dayLengthStep`,
  `dayLengthMax`, `DayPlanDef.dayLengthSeconds`). Pelanggan dan interval kedatangan diskalakan
  dengan durasi. Target disetel ulang lewat simulasi (lihat `BALANCE.md`).
- Empat upgrade dekorasi yang terlihat di tempat usaha: Tanaman Hias, Lampu Hias (dengan
  cahaya hangat), Hiasan Dinding, Karpet & Kursi Tunggu (`DecorUpgrade`,
  `GeprekBuilder.Decor.cs`).
- Toko: tab Peralatan, Dekorasi, Resep, Karyawan; kartu upgrade dengan indikator tingkat,
  label "Terlihat di tempat usaha", dan warna hijau saat maksimal.
- Rumah ditata ulang: dua jendela bertirai, pojok kamar dengan nakas dan lampu meja, meja
  makan keluarga, ruang tengah dengan karpet besar dan TV, sudut kerja dengan kursi baca,
  cahaya lampu hangat.
- Pantulan lantai mengilap: karakter (`FloorReflection`) dan meja memantul di Restoran
  (kuat), Ruko (tipis), dan rumah (sangat tipis).

## Polish UI dan visual lanjutan (7 Desember 2026)

- Semua tombol punya kedalaman (bayangan bawah), teks berbayang, membesar saat
  disorot, dan mengecil saat ditekan (`ButtonFeel`).
- Menu utama disusun ulang dengan jarak lega: badge, logo yang bergerak pelan,
  tagline dua baris, garis emas pendek, tombol berjarak rapi, kartu berbingkai
  emas dengan bayangan. Petunjuk kontrol dan nama tim pindah ke bilah bawah.
  Tombol Lanjutkan menampilkan posisi save ("Arc 2 Hari 3" atau "Tamat").
- Tombol **Menu** bergaris tiga di kanan atas HUD, menggantikan ikon jeda.
  Panel Menu: Lanjut Main, Buku Resep, Pengaturan, Simpan, Simpan & Keluar.
  Volume pindah ke Pengaturan.
- Briefing hari ditata ulang: cerita singkat, kartu "Target hari ini", satu
  baris status, dan kotak Tips terpisah. Jam sibuk dibulatkan ke 15 menit.
- Dunia: genangan cahaya lampu di atas tiap meja (warna per tingkat), bayangan
  di bawah meja, bayangan lembut di bawah meja dapur, vinyet tipis di tepi layar
  saat bermain.
- Label nama juru masak dan pramusaji tidak lagi bertumpuk.

## Tahap 8: Finalisasi (7 Desember 2026)

- Menu utama: tombol Pengaturan (volume musik dan efek, layar penuh) dan Credits
  (tim dan asal aset). Kartu menu dibuat lebih tinggi supaya muat.
- Layar tamat: tombol **Main Lagi** di samping **Ke Menu**.
- Nama produk `GEPREK!`, perusahaan `Tim Geprek` (sebelumnya `TUGAS AKHIR` /
  `DefaultCompany`).
- Performa: Restoran ramai (12 meja, 19 pelanggan, 3 karyawan) stabil 60 FPS,
  main thread sekitar 2,6 ms per frame, 242 draw call.
- Build macOS berhasil (176 MB) dan berjalan tanpa error di log pemain.
- README diperbarui: deskripsi, tim, cara menjalankan dan membuat build, sistem
  terbaru, batasan.
- Efek samping build: pemangkasan shader URP diperbarui otomatis.

## Tahap 7: Balancing (7 Desember 2026)

Detail dan tabel lengkap: [BALANCE.md](BALANCE.md). Simulasi: `Tools/balance_sim.py`.

- Biaya harian kini Rp8.000 + 30% omzet pelanggan (bahan) + sewa lokasi + gaji +
  biaya cabang. Sewa: Warung Rp0 (milik Ibu), Ruko Rp35.000, Restoran Rp80.000.
  Laporan harian menamainya "Bahan, sewa & gaji".
- Target harian dan target arc dinaikkan agar sebanding dengan omzet (dulu
  pemula meraup 2 sampai 3 kali target). Target arc: 850 ribu, 2,6 juta, 4,2 juta.
- Jumlah pelanggan Arc 2 dan 3 disesuaikan dengan kapasitas, beserta target
  "layani N pelanggan".
- Keringanan dosen: tiap gagal laporan arc, syarat omzet turun 10% (minimal 70%)
  dan syarat kepuasan turun 5 poin (minimal 30%); kembali normal setelah lulus.
  Briefing dan laporan arc menampilkan syarat yang berlaku.
- Field baru: `GameConfig.ingredientCostPerServing`, `ArcDef.dailyRent`,
  `PlayerProgress.arcAttempts`.

## Tahap 6: Audio (7 Desember 2026)

- Musik jualan naik tempo 12% dengan transisi halus selama jam sibuk, lalu
  kembali normal; reset saat keluar dari jam operasional.
- Empat SFX baru dari `Tools/synth_sfx.py`: bel meja saat pelanggan memesan
  (sebelumnya bunyi notifikasi umum), denting bintang di laporan harian (satu
  per bintang, nadanya naik), suara gosong (sebelumnya bunyi error), dan bip
  peringatan sebelum gosong serta sebelum pelanggan pergi.
- `AudioManager.Play` menerima nada opsional.
- Volume musik dan SFX sudah terpisah dan tersimpan di PlayerPrefs sejak
  sebelumnya; kini ditulis ke disk setiap kali
  diubah.
- Daftar SFX lengkap: klik, ambil, taruh, desis goreng, geprek, piring, saji,
  koin, error, naik level, upgrade, notifikasi, pelanggan marah, tutup hari,
  tidur, bel, bintang, gosong, peringatan.

## Tahap 5: Game feel dan UI/UX (7 Desember 2026)

### Gerak dan umpan balik

- Pemain berhenti lebih cepat saat tombol dilepas (perlambatan 70, percepatan 40).
- Penggorengan: saat sisa waktu aman di bawah 30%, bar berkedip merah, ada bunyi
  peringatan, dan penggorengan bergetar sekali, sebelum ayam gosong.
- Pelanggan: saat kesabaran di bawah 25%, ada bunyi peringatan, gelembung
  tersentak lalu bergetar terus sampai dilayani atau pergi.
- Panel (briefing, laporan, toko, jeda, dialog) muncul dengan animasi pop
  `UIPop` (0,2 detik, ease-out-back), tetap jalan saat game dijeda.

### Tutorial bertahap Arc 1

- Petunjuk sekali muncul saat pertama kali terjadi: pelanggan memesan, memegang
  ayam mentah, ayam matang, ayam hampir gosong, memegang ayam goreng, memegang
  geprek, piring siap antar, pelanggan hampir pergi. Hanya di Arc 1, tersimpan
  di save (`hintsSeen`) supaya tidak berulang.
- Briefing Hari 1 sampai 5 di Arc 1 memuat satu tips yang naik bertahap
  (timing PAS, prioritas pelanggan, persiapan jam sibuk, toko dan resep malam,
  target arc).

### UI/UX

- Slot "Tangan kosong" disembunyikan; slot bawaan muncul dengan pop hanya saat
  memegang sesuatu.
- Notifikasi dipindah dari tengah atas (menutupi dapur) ke bawah tengah, di atas
  kartu pesanan.
- Ikon jam berubah jingga saat sore dan menjadi bulan menjelang tutup.
- Tombol interaksi sentuh meredup saat pemain memakai keyboard, kembali penuh
  saat layar disentuh.
- Adegan kampus (pembuka dan penutup) memakai latar kelas pixel art: papan tulis
  "KEWIRAUSAHAAN / BANGUN BISNIS NYATA", meja dosen, bangku, jendela, jam.

## Tahap 4: Polish visual (7 Desember 2026)

Sebelum dan sesudah: `Screenshots/Audit20261207/` dan `Screenshots/Tahap4/`.

### Tata letak kembali ke konsep

- Lukisan latar satu gambar (`GeprekReferenceDesigns`) dilepas. Ketiga lokasi
  kini dibangun dari `BusinessSpec`: **Warung 5 meja, Ruko 8 meja, Restoran 12
  meja** (2 meja terakhir di tiap lokasi dibuka lewat upgrade kursi).
- Alat tiap tingkat aktif kembali: Ruko 2+1 penggorengan dan 2 cobek, Restoran
  3+1 penggorengan, 2 cobek, 2 meja saji. Ruko dan Restoran lebih lebar dari
  layar dan kamera mengikuti pemain.

### Lingkungan digambar ulang

- `Tools/pixel_tiles.py` menggambar lantai, dinding, dan meja dapur untuk
  Warung (semen retak, plester berpita hijau, kayu tua), Ruko (papan kayu madu,
  keramik krem), Restoran (marmer krem, marmer hitam berlis emas), dan rumah
  (tegel dua warna, dinding hijau pupus).
- Perabot render Blender diganti sprite pixel: meja dan kursi berbeda per
  tingkat.
- Pita zona berwarna dan teks zona samar di lantai dapur dihapus.
- Jam dinding dipindah ke dinding (sebelumnya menimpa kulkas), piala dan alat
  makan yang melayang dihapus, loker dan papan gabus di ruang makan diganti
  tanaman.
- Rumah dirapikan: pintu menempel di dinding, laptop di atas meja, monitor
  cabang di atas lemari kecil.
- Ruang dinding di bawah HUD: batas kamera atas dilebihkan 1,2 unit.

### Karakter

- Kembali ke sheet pixel dengan animasi jalan 4 arah. Sembilan tipe
  pelanggan kini sembilan sosok berbeda (sebelumnya tiga skin dipakai
  bergantian).
- Pelanggan duduk di belakang meja menghadap kamera; kaki tertutup meja.
- Gerak tambahan (napas saat diam, mengangguk saat memesan, menunduk saat makan,
  bergoyang saat bekerja) berlaku untuk semua karakter, tanpa rotasi sprite.
- Label staf hanya nama, lebih besar, tidak lagi bertumpuk.

### UI dan efek

- Latar menu utama dan layar muat: pemandangan depan warung saat senja,
  digambar pixel art (sebelumnya render 3D).
- Plakat stasiun: teks tidak lagi gepeng atau melebar, lebar plakat mengikuti
  teks.
- Bar kesabaran pelanggan berubah hijau, kuning, merah.
- Cahaya mengikuti jam: pagi sejuk, siang bersih, sore keemasan, berdenyut
  hangat saat jam sibuk, biru temaram saat malam di rumah. (README lama menyebut
  fitur ini, tetapi kodenya belum ada.)
- Cutscene memakai lokasi game asli dan keterangan tempat; adegan kampus tampil
  di layar gelap dengan potret dosen.

### Berkas dihapus

- `Editor/GeprekReferenceDesigns.cs`, `Scripts/World/ReferenceCounterOcclusion.cs`
- `Resources/Art/ReferenceWorld/` (lukisan lokasi, sheet karakter ilustrasi, potret)
- `Data/Skins/` (8 skin ilustrasi)
- `Art/Blender/` (14 tekstur), `BlenderSource/`, `Docs/POLISH_BLENDER.md`,
  `Editor/BlenderArtImporter.cs` (diganti `TileArtImporter.cs`)
- `Resources/Art/geprek_menu_warung.png`, `Resources/Art/loading_geprek.png`,
  `Editor/LoadingArtworkImporter.cs`
- `Art/UI/floor_tile.png`, `floor_wood.png`, `counter_top.png`,
  `floor_terrazzo.png`, `wall_plaster.png`
- Kode: sistem ilustrasi cutscene (`BeatIllustration`, `IllustrationChanged`),
  `CharacterSkin.illustrated`, pita zona dapur.

## Tahap 3: Stabilitas (7 Desember 2026)

### Bug diperbaiki

- **Game tidak bisa tamat.** `GameDatabase.GetArc` mengembalikan Arc 1 untuk
  nomor arc yang tidak ada, sehingga lulus Arc 3 membawa pemain ke "Arc 4"
  (data Arc 1 di Warung) dan cutscene tamat tidak pernah diputar. Sekarang
  mengembalikan `null`. Save yang terlanjur berisi arc di atas 3 dibuka sebagai
  tamat.
- **Alat preview menulis ke `GameConfig.asset`.** `GeprekPreview` mengubah
  panjang hari menjadi 600 detik di aset; kalau Editor crash, nilai itu ikut
  tersimpan. Penulisan ke aset dihapus.
- **Rupiah negatif** tampil `Rp-15.000`, sekarang `-Rp15.000`.

### Aturan baru: bangkrut

- Uang boleh minus karena biaya harian (bahan, gaji, cabang). Pembelian tetap
  ditolak kalau uang tidak cukup.
- Laporan harian memberi peringatan merah saat uang minus.
- Saat pulang dengan uang minus, usaha bangkrut: progres dikembalikan ke kondisi
  awal arc (uang, resep, upgrade, karyawan, level) dan arc diulang dari Hari 1.
  Briefing menampilkan keterangan bangkrut.
- Kondisi awal arc disimpan di save (`arcStartSnapshot`) saat game baru, saat
  lulus arc, dan saat mengulang arc karena gagal laporan. Save lama tanpa data
  ini memakai modal awal dari `GameConfig`.

### Diuji di Play Mode

| Skenario | Hasil |
|---|---|
| Ayam gosong: diambil, ditolak cobek dan meja saji, dibuang, tercatat sebagai bahan terbuang | Lulus |
| Jeda saat jualan: waktu berhenti, pemain terkunci, lanjut normal | Lulus |
| 25 pelanggan datang sekaligus: antrean maks 3, sisanya ditolak tanpa error | Lulus |
| Pelanggan pergi saat piringnya dipegang: piring tidak diterima, bisa diantar ke pelanggan lain dengan menu sama | Lulus |
| Simpan saat jualan lalu lanjutkan: kembali ke checkpoint awal shift | Lulus |
| Uang minus lalu pulang: bangkrut, arc diulang dengan modal awal arc | Lulus |
| Lulus Arc 1 ke 2, 2 ke 3, 3 ke tamat lewat cutscene | Lulus (setelah perbaikan) |
| Keyboard WASD/panah menggerakkan pemain | Lulus |
| Tombol sentuh interaksi mengambil ayam | Lulus |
| Joystick sentuh: geser menggerakkan, lepas berhenti, digabung keyboard tetap dibatasi kecepatan maks | Lulus |

Tes EditMode bertambah dua (snapshot arc + format rupiah negatif, arc tak
dikenal), total 20 lulus. `verify_logic.cs` 55 lulus.

## Tahap 2: Pembersihan (7 Desember 2026)

Tidak ada perubahan perilaku game. Semua tes EditMode (18) dan pemeriksaan
logika `Tools/verify_logic.cs` (55) tetap lulus, dan alur masak sampai bayar
diuji ulang di Play Mode.

### Berkas dihapus

Scene dan template bawaan Unity yang tidak dipakai:
- `Assets/Scenes/SampleScene.unity`
- `Assets/Settings/Lit2DSceneTemplate.scenetemplate`
- `Assets/Settings/Scenes/URP2DSceneTemplate.unity`

Sprite tanpa rujukan:
- `Assets/_Project/Art/UI/floor_pavement.png`
- `Assets/_Project/Art/UI/fx_badge.png`

Skrip sekali pakai dari fase visual lama (`Tools/`):
- `audit_gameplay.cs`, `audit_resolution.cs`, `capture_title_phase1.cs`,
  `capture_title_phase2.cs`, `check-unity-mcp.mjs`, `export_warung_art.cs`,
  `phase3_gameplay.cs`, `shot.sh`, `stage_visual_phase2.cs`,
  `verify_visual_phase1.cs`, `verify_visual_phase2.cs`, `verify_visual_phase3.cs`

Laporan fase lama (`Docs/`):
- `AUDIT_20261009.md`, `AUDIT_PLAYMODE_RESULTS_20261009.txt`,
  `AUDIT_TEST_RESULTS_20261009.json`, `ICON_PROMPTS.md`, `POLISH_VALIDATION.md`,
  `REFERENCE_WORLD.md`, `UNITY_TOOLING.md`, `VISUAL_AUDIT_PHASE_0.md`,
  `VISUAL_PHASE_1.md`, `VISUAL_PHASE_2.md`, `VISUAL_PHASE_3.md`
- `Validation/reference-editmode-tests.json`, `Validation/reference-playmode-restaurant.json`

Screenshot lama (`Screenshots/`), diganti `Screenshots/Audit20261207/`:
- `Audit20261009/` (9 berkas), `Polish/` (9 berkas), `ReferenceWorld/` (6 berkas)
- 23 tangkapan di akar folder: `arc2_ruko`, `arc3_restoran`, `briefing`,
  `buku_resep`, `cabang`, `cutscene_dialog`, `cutscene_judul`, `cutscene_rumah`,
  `dapur_zoning`, `efek_popup`, `gameplay`, `jam_sibuk`, `karyawan_bekerja`,
  `laporan_bintang`, `laporan_harian`, `malam`, `medsos`, `melayani`, `menu`,
  `menu_polished`, `promosi`, `toko`, `toko_karyawan`

Cadangan dan sumber yang sudah diganti:
- `ArtSource/Backups/Main-before-reference-20261001-091719.unity`
- Gambar sumber lama untuk lukisan lokasi dan menu (4 berkas)

Salinan ganda mockup di akar repo (aslinya tetap di `ArtSource/Aset/CustomerTiers/`):
- `Aset Kaya (1).png`, `Aset Menengah (1).png`, `Aset Miskin (1).png`,
  `Kaya (1).png`, `Menengah (1).png`, `Miskin (1).png`

Log sementara di `Logs/` (`reference-playtest-tier*.json`).

### Dipindah

- `Referensi Dapur 1.png`, `Referensi Dapur 2.png` dari akar repo ke
  `ArtSource/Aset/Referensi/`.

### Paket dilepas

Tidak dirujuk kode, aset, maupun setting: `com.unity.2d.animation`,
`com.unity.2d.aseprite`, `com.unity.2d.psdimporter`, `com.unity.2d.spriteshape`,
`com.unity.2d.tilemap.extras`, `com.unity.collab-proxy`,
`com.unity.multiplayer.center`, `com.unity.timeline`, `com.unity.visualscripting`.

### Kode mati dihapus

Anggota yang dideklarasikan tetapi tidak pernah dipanggil:
`StationBase.StationName`, `UIStyle.PanelDark`, `UIStyle.NightTint`,
`GameManager.TogglePause`, `WorldLabel.SetText`, `LocationManager.SpawnOf`,
`CameraFollow.SetTarget`, `MathUtil.ToClock`, `NightManager.PhoneIcon`,
`StaffMember.Efficiency`, kelas `SocialOption`, `CarriedItem.IsTrashOnly`,
`CarriedItem.Clone`, `DayObjective.IsFailable`.

### Nilai hardcode dipindah ke `GameConfig`

| Nilai | Dulu di | Field baru |
|---|---|---|
| Gaji karyawan 15.000 (ditulis dua kali) | `StaffMember`, `UIRoot.Staff` | `staffSalary` |
| Batas 4 karyawan, tingkat maks 5 | `UIRoot.Staff` | `staffMaxCount`, `staffMaxLevel` |
| Biaya rekrut 90.000 x 1,55^n | `UIRoot.Staff` | `staffHireBase`, `staffHireGrowth` |
| Biaya naik tingkat 45.000 x 1,7^n | `StaffMember` | `staffUpgradeBase`, `staffUpgradeGrowth` |
| Buka cabang 260.000 x 1,75^n | `UIRoot.Branches` | `branchOpenBase`, `branchOpenGrowth` |
| Setoran dasar cabang 32.000, tingkat maks 4, karyawan maks 4 | `BranchInfo`, `UIRoot.Branches` | `branchBaseIncome`, `branchMaxLevel`, `branchMaxStaff` |
| Naik tingkat cabang 120.000 x 1,8^n, tambah karyawan 25.000 | `BranchInfo` | `branchUpgradeBase`, `branchUpgradeGrowth`, `branchStaffCostBase` |
| Biaya harian cabang 8.000/tingkat + 6.000/karyawan | `BranchInfo` | `branchCostPerLevel`, `branchCostPerStaff` |
| Undang vlogger 40.000 | `SocialMedia` | `vloggerCost` |
| Posting +3% reputasi, promosi +12%, diskon +25% pelanggan dan -18% harga | `SocialMedia`, `UIRoot.Social` | `postReputationGain`, `promoCustomerBonus`, `discountCustomerBonus`, `discountPriceScale` |
| Hadiah Ayah 25.000 | `NightManager` (field scene) | `fatherGift` |
| Jendela goreng PAS 0,45 | `CookStation` (field scene) | `perfectFryWindow` |

Rumus pembulatan biaya ke kelipatan 5.000 yang tadinya ditulis lima kali kini
satu fungsi, `GameConfig.ScaledCost`. Teks medsos membaca persentase dari config,
jadi tidak bisa lagi berbeda dengan efek sebenarnya.

### Dokumentasi

- README: tautan ke dokumen yang sudah dihapus diganti, nama perintah
  `unity command eval_file` diperbarui, daftar tempat penyetelan dilengkapi.
- Rujukan path di `ART_GUIDE.md` dan `Docs/POLISH_BLENDER.md` disesuaikan.

## Tahap 1: Audit (7 Desember 2026)

- `ART_GUIDE.md`, `Screenshots/Audit20261207/`.

# Audit GEPREK! (Tahap 1)

Tanggal: 7 Desember 2026. Branch kerja `feature/polish-overhaul`, cadangan
`backup/sebelum-polish-20261207` (dari commit `b382de0`). Tahap ini tidak
mengubah kode, scene, atau aset. Panduan gaya ada di [ART_GUIDE.md](ART_GUIDE.md).

## Ringkasan

- **Engine:** Unity 6000.5.9f1, URP 2D, Input System baru. Satu scene
  (`Assets/_Project/Scenes/Main.unity`) yang terdaftar di Build Settings.
- **Cara jalan:** buka proyek di Unity Hub, buka `Main.unity`, tekan Play.
  Isi scene dibangun ulang lewat menu `Geprek/2. Build Everything` dari kode di
  `Assets/_Project/Editor/`.
- **Kode:** sekitar 12.900 baris C# (runtime + editor). UI seluruhnya dibuat
  lewat kode (`UIRoot.*`), data game memakai ScriptableObject.
- **Tes:** 18 dari 18 tes EditMode lulus. `Tools/verify_logic.cs` 55 dari 55
  pemeriksaan lulus. Tidak ada error kompilasi.
- **Console saat Play:** tidak ada error dari game. Satu-satunya error berulang
  (44 kali) berasal dari alat CLI yang memakai nama perintah lama
  (`com.unity.pipeline` perlu `unity pipeline upgrade`), bukan dari game.

Masalah terbesar: dua pengerjaan visual sebelumnya mengorbankan konsep. Ruko
dan Restoran kini hanya punya 5 meja, 9 tipe pelanggan cuma memakai 3 skin, dan
tiga lokasi tampak hampir sama. Gaya lingkungan (render Blender halus) juga
tidak cocok dengan referensi pixel art dan dengan sprite karakter.

Tangkapan layar kondisi sekarang: `Screenshots/Audit20261207/`
(`menu.png`, `arc1.png`, `arc2.png`, `arc3.png`).

## 1. Status fitur

| Fitur | Status | Catatan |
|---|---|---|
| Cutscene pembuka (dosen, ibu, warung) | Selesai | Naskah di `CutsceneDirector.cs` |
| Tutorial | Setengah | Satu cutscene sekali jalan di hari pertama, belum bertahap per hari |
| Alur masak ayam mentah, goreng, geprek, saji | Selesai | Diuji otomatis |
| Jendela goreng PAS, lumayan, gosong | Selesai | Ada asap saat sisa waktu di bawah 30% |
| Tahan untuk geprek (keyboard dan tombol sentuh) | Selesai | Belum diuji dengan input sungguhan |
| 8 menu dengan harga sesuai konsep | Selesai | Harga di data resep cocok dengan konsep |
| Membuka menu baru | Selesai | Lewat level, toko (beli), dan hadiah Ibu |
| 9 tipe pelanggan, kesabaran dan bayaran berbeda | Setengah | Data lengkap, tapi visual hanya 3 skin (lihat K2) |
| Food vlogger lewat medsos | Selesai | Tidak muncul acak |
| Bar kesabaran dan wajah mood | Selesai | |
| Jam 09.00 sampai 17.00 dalam 200 detik | Selesai | |
| Jam sibuk | Setengah | Pelanggan lebih rapat dan kurang sabar, ditandai di bilah jam. Musik tidak berubah. Hari 1 tanpa jam sibuk |
| Target harian dan bintang 1 sampai 3 | Selesai | |
| Briefing, laporan harian, malam di rumah | Selesai | |
| Ibu (resep), Ayah (modal dan saran) | Selesai | Hadiah Ayah tetap Rp25.000 hardcode |
| Media sosial 4 pilihan | Selesai | |
| Upgrade 7 jenis | Selesai | |
| Karyawan 3 peran (Arc 2) | Selesai | Terlihat bekerja di preview |
| Cabang (Arc 3) | Selesai | Pasif, setoran harian |
| 3 lokasi: Warung 5 meja, Ruko 8 meja, Restoran 12 meja | **Setengah** | Ketiganya hanya 5 meja (lihat K1) |
| Laporan arc ke dosen, lulus pindah lokasi | Selesai | |
| Gagal laporan arc | Selesai | Arc diulang dari hari 1, uang tetap |
| Akhir setelah arc 3 | Selesai | Cutscene tamat lalu layar "Selamat, Tamat!" |
| Simpan otomatis + cadangan `.bak` | Selesai | Checkpoint di awal shift |
| Menu utama | Setengah | Ada Mulai Baru, Lanjutkan, Keluar. Belum ada Pengaturan dan Credits |
| Layar jeda | Selesai | Lanjut, Buku Resep, Simpan, Keluar, pengatur volume |
| Volume musik dan SFX terpisah | Setengah | Bisa diatur di jeda tapi tidak tersimpan |
| CREDITS.md, CHANGELOG.md | Belum | |

## 2. Temuan berprioritas

### Kritis

**K1. Ruko dan Restoran hanya punya 5 meja.**
`BusinessSpec` di `GeprekBuilder.Scene.cs` sudah benar (5, 4+4, 6+6 meja), tapi
`GeprekReferenceDesigns.cs` membangun ulang ruang makan dengan 5 meja di setiap
lokasi karena mengikuti mockup. Dicek di scene: tiap lokasi 10 kursi. Akibatnya
konsep 8 dan 12 meja hilang, dan Arc 3 meminta 30 sampai 42 pelanggan per hari
dengan 10 kursi saja, sehingga target sangat sulit dicapai.

**K2. Sembilan tipe pelanggan hanya memakai tiga skin.**

| Skin | Dipakai oleh |
|---|---|
| Pelanggan | anak sekolah, driver ojol, nenek |
| Mahasiswi | dosen, karyawan, remaja |
| Pegawai | food vlogger, ibu muda, kakek |

Kakek dan nenek tidak terlihat tua, driver ojol tanpa helm. Sprite yang cocok
sebenarnya ada di `Character 1.png` (kakek, nenek, ojol berhelm, ibu, hijab),
dan 14 aset `Data/Customers/Skin_*.asset` lama masih ada tapi tidak dipakai.

### Penting

**P1. Tiga lokasi terasa sama.** Dapur di ketiga lokasi memakai sprite stasiun,
posisi, dan label yang identik. Bedanya hanya lantai dan dinding. Penggorengan
dan cobek tambahan ada di data (Ruko 3 penggorengan, Restoran 4 penggorengan dan
2 meja saji), tapi tersembunyi sampai upgrade dibeli.

**P2. Gaya lingkungan bertabrakan dengan referensi dan karakter.**
Lingkungan berupa render Blender halus tanpa garis luar, sedangkan karakter dan
referensi berupa pixel art bergaris luar. Selisih per elemen ada di bagian 3.

**P3. Label stasiun tidak terbaca.** Huruf dipadatkan sampai rusak ("NAII",
"MEJA SAJI" tumpang tindih). Di Warung label "AYAM" tercetak dua kali.

**P4. HUD dan tombol menutupi dunia.** Bar atas menutupi papan menu, tudung asap,
dan rak bumbu. Tombol interaksi menutupi tempat sampah dan galon. Kotak "Tangan
kosong" memakan bagian bawah tengah.

**P5. Alat preview mengubah aset config.** `GeprekPreview.Begin` menulis
`dayLengthSeconds = 600` ke `GameConfig.asset` dan baru mengembalikannya saat
keluar Play Mode. Kalau Editor crash di tengah preview, nilai 600 detik ikut
tersimpan.

**P6. Pengaturan tidak tersimpan dan tidak ada di menu utama.** Volume hanya
diubah di layar jeda dan hilang saat game ditutup. Tidak ada PlayerPrefs.

**P7. Dokumentasi tidak sesuai.** README merujuk `Arahan.md` (tidak ada) dan
perintah `unity cmd eval_file` (sudah berganti nama).

**P8. Perubahan belum di-commit di working tree.** Enam mockup di root repo
terhapus (salinannya utuh di `ArtSource/Aset/CustomerTiers/`).
`ProjectSettings/TimeManager.asset` diserialisasi ulang oleh Unity 6.5 dengan
nilai yang sama (0,02 detik).

### Nice-to-have

- **N1.** Musik tidak berubah saat jam sibuk.
- **N2.** Setelah tamat, "Lanjutkan" hanya menampilkan layar tamat; tidak ada
  opsi main lagi selain Mulai Baru yang menghapus save.
- **N3.** Peringatan sebelum gosong hanya berupa asap; belum ada bunyi atau
  kedipan. Pelanggan yang hampir pergi juga belum diberi peringatan suara.
- **N4.** Di preview, HUD menampilkan "Lv 1" padahal level diset 10 karena event
  XP tidak dipicu. Hanya terjadi di alat preview.
- **N5.** Lampu hias di menu utama menutupi tulisan "WARUNG GEPREK".

## 3. Selisih visual terhadap referensi

| Elemen | Referensi | Sekarang | Selisih |
|---|---|---|---|
| Lantai Warung | semen bernoda dan retak | papan kayu terang | Salah tingkat (kayu milik Menengah) |
| Dinding Warung | plester krem retak, pita hijau, keramik bernoda | keramik krem bersih | Kesan lusuh hilang |
| Lantai Ruko | papan kayu hangat | tegel motif oranye-hijau | Tidak ada di referensi |
| Dinding Ruko | krem bersih, keramik krem | bata krem + pita teal | Tidak ada di referensi |
| Lantai Restoran | marmer krem mengilap | parket kayu tua | Berbeda |
| Dinding Restoran | marmer krem, lis hitam-emas, LED emas | panel hijau tua + kotak catur hitam-krem | Berbeda |
| Meja dapur Restoran | marmer hitam berurat emas | krem polos | Berbeda |
| Kursi Restoran | kursi empuk krem | kursi krem + booth merah | Sebagian cocok |
| Stasiun dapur | pixel art detail (rice cooker motif, penggorengan berkeranjang, etalase berisi ayam) | bentuk sederhana render 3D; TAHU berupa lemari kosong, KEJU berupa kotak polos | Detail jauh di bawah referensi |
| Dekorasi dinding | rak bumbu, lampu gantung, papan nama, kalender, kipas, papan menu kapur | ada sebagian tetapi tertutup HUD | Tidak terlihat saat main |
| Label stasiun | plakat gelap, huruf kapital jelas | huruf rusak | Lihat P3 |
| Antrean | keset + papan "ANTRE SINI" + lingkaran di lantai | keset kuning-merah polos | Penanda antre hilang |
| Pemain dan staf | pixel art chibi bergaris luar | sama | Cocok |
| Pelanggan | 9 sosok berbeda | 3 sosok | Lihat K2 |
| Makanan | piring daun pisang, timun, kemangi | ikon sederhana | Perlu dicek di tahap visual |
| UI | panel krem, tombol merah cabai, judul kuning bergaris merah | sama | Cocok, ukuran teks label dunia terlalu kecil |

## 4. Berkas dan kode tak terpakai (kandidat Tahap 2)

Dicek dengan mencari GUID di semua scene, prefab, aset, dan ProjectSettings,
lalu mencari nama berkas di kode.

**Tidak dirujuk sama sekali:**
- `Assets/Scenes/SampleScene.unity`, `Assets/Settings/Lit2DSceneTemplate.scenetemplate`, `Assets/Settings/Scenes/URP2DSceneTemplate.unity`
- `Assets/_Project/Art/UI/floor_pavement.png`, `fx_badge.png`
- 14 aset `Assets/_Project/Data/Customers/Skin_*.asset` (**ditahan dulu**: mungkin dipakai ulang untuk K2)

**Hanya dirujuk dari skrip editor/builder, bukan dari scene** (perlu dicek satu
per satu sebelum dihapus): tekstur `Art/Blender/*`, `Art/UI/floor_tile`,
`floor_wood`, `bubble`, `counter_top`, `Sprites/Warung/menu_board`, `spice_shelf`.

**Di luar Assets:**
- `Tools/`: 12 skrip sekali pakai untuk fase visual lama (`capture_title_phase*`,
  `verify_visual_phase*`, `stage_visual_phase2`, `phase3_gameplay`, `audit_*`,
  `export_warung_art`, `shot.sh`, `check-unity-mcp.mjs`). Yang masih berguna:
  `verify_logic.cs`, `slices.json`.
- `Docs/`: 9 laporan fase lama dan folder `Validation/`.
- `Screenshots/` (43 MB): banyak tangkapan per fase.
- `ArtSource/Backups/` (scene cadangan), `ArtSource/ReferenceWorld_AI_original/`.
- `Assembly-CSharp*.csproj`, `.slnx`: buatan IDE, tidak perlu di repo.
- Paket yang tampaknya tidak dipakai: `com.unity.visualscripting`,
  `com.unity.multiplayer.center`, `com.unity.collab-proxy`. Akan dicek ulang di
  Tahap 2 sebelum dilepas.

**Kode ganda:** tata letak ruang makan ditentukan di dua tempat
(`BusinessSpec` dan `GeprekReferenceDesigns`), dan yang kedua menimpa yang
pertama.

**Nilai hardcode yang perlu dipindah ke config:** gaji karyawan 15.000 (ditulis
dua kali, `StaffMember.cs` dan `UIRoot.Staff.cs`), hadiah Ayah 25.000
(`NightManager.cs`), biaya vlogger 40.000 (`SocialMedia.cs`), setoran dasar
cabang 32.000 (`BranchInfo.cs`). Harga resep, upgrade, kesabaran, dan target
sudah berada di ScriptableObject.

## 5. Celah alur

| Pertanyaan | Jawaban di kode sekarang |
|---|---|
| Gagal laporan arc? | Arc diulang dari hari 1, uang dan progres tetap, muncul toast. Tidak ada batas percobaan |
| Setelah arc 3? | Cutscene tamat, lalu layar tamat dengan statistik dan tombol ke menu |
| Cara buka menu baru? | Original dan Sambal Merah gratis. Telur, Lalapan, Tahu Tempe, Keju dibeli di toko setelah level dan arc terpenuhi. Sambal Ijo dan Komplit hadiah Ibu |
| Efek jam sibuk? | Kedatangan lebih rapat (`rushSpawnScale` 0,62) dan kesabaran turun 5%. Hari 1 tanpa jam sibuk |
| Keluar saat laporan arc? | Lanjutkan langsung membuka laporan arc lagi |
| Keluar saat jualan? | Melanjutkan dari awal shift (checkpoint) |
| Uang habis? | Uang tidak bisa minus; biaya harian dipotong sampai 0. Tidak buntu karena Original selalu bisa dijual, tapi utang yang terpotong ikut hilang |

## 6. Balance dan kesulitan 15 hari

| Hari | Target omzet | Pelanggan | Target per pelanggan |
|---|---:|---:|---:|
| A1-1 | 55.000 | 7 | 7.900 |
| A1-5 | 170.000 | 17 | 10.000 |
| A2-1 | 180.000 | 18 | 10.000 |
| A2-5 | 320.000 | 28 | 11.400 |
| A3-1 | 360.000 | 30 | 12.000 |
| A3-5 | 600.000 | 42 | 14.300 |

Target arc: 420.000, 1.150.000, 2.200.000 (lebih kecil dari jumlah target
harian, jadi lulus arc tidak menuntut semua hari sempurna).

Catatan:
1. Kenaikan target dan jumlah pelanggan halus, tetapi kapasitas kursi tidak ikut
   naik (K1). Arc 3 dengan 42 pelanggan dan 10 kursi berisiko antrean penuh dan
   pelanggan kabur.
2. Biaya harian tetap 8.000 sepanjang game, jadi pengeluaran nyaris tidak terasa
   di Arc 3.
3. Modal awal 50.000 dan upgrade termurah 25.000: pilihan pertama sudah terbuka
   di malam hari 1. Wajar.
4. Pemotongan uang ke 0 (lihat bagian 5) menghapus konsekuensi kerugian.
5. Belum dimainkan penuh 15 hari secara manual. Angka di atas dari data, perlu
   simulasi di Tahap 7.

## 7. Performa dan struktur

- FPS belum diukur di Play Mode; dijadwalkan di Tahap 8.
- Struktur folder rapi per sistem (Core, Data, Player, Stations, Customers, UI,
  World). Partial class `UIRoot` dipecah per layar, mudah diikuti.
- Scene dibangun dari kode. Kelebihannya bisa diulang; kekurangannya,
  perubahan manual di Inspector hilang saat build ulang. Ini perlu dijaga
  selama tahap visual.
- `Logs/` sudah diabaikan git.

## 8. Usulan urutan

1. Tahap 2: bersihkan berkas di bagian 4, satukan tata letak ke `BusinessSpec`,
   pindahkan nilai hardcode ke `GameConfig`.
2. Tahap 3: K1 (meja 5/8/12) dan P5, lalu uji edge case.
3. Tahap 4: K2, P1 sampai P4, dan tabel selisih visual.

## Keputusan yang butuh persetujuanmu

1. **Jumlah meja.** Kembalikan ke konsep (5, 8, 12 meja) dengan meneruskan gaya
   mockup untuk meja tambahan? Mockup hanya menggambar 5 meja di ketiga tingkat.
2. **Pemetaan tingkat.** Warung = Miskin, Ruko = Menengah, Restoran = Kaya. Benar?
3. **Sumber gambar lingkungan.** Mockup dan lembar aset tampaknya dibuat dengan
   AI, dan commit `6f8f4d6` sengaja mengganti "lukisan AI" dengan render Blender.
   Syaratmu: aset original atau CC0/CC-BY dan tidak terasa AI. Pilihan:
   (a) gambar ulang sendiri dalam gaya pixel art yang mengikuti mockup,
   (b) pakai lembar aset di `ArtSource/Aset/CustomerTiers` langsung,
   (c) pertahankan render Blender tapi disesuaikan warna dan garis luarnya.
   Saya sarankan (a) untuk lantai, dinding, dan meja (berbasis tile, bisa dibuat
   tangan), dan stasiun digambar ulang bertahap.
4. **Enam mockup di root repo** yang sudah terhapus di working tree: commit
   penghapusannya (salinan tetap di `ArtSource/Aset/CustomerTiers/`)?
5. **Uang negatif.** Biarkan dipotong ke 0, atau izinkan utang kecil dengan
   batas supaya kerugian terasa?
6. **Branch.** Lanjut di `feature/polish-overhaul`, dan push ke GitHub hanya
   saat kamu minta?

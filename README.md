# GEPREK!

Game 2D top-down **time management + business simulation** bergaya pixel art.
Dosen kewirausahaan memberi tugas: bangun bisnis yang benar-benar jalan. Kamu
membuka lagi warung ayam geprek milik Ibu yang sudah lama tutup, pindah ke ruko,
lalu membuka restoran dengan cabang, dalam tiga arc berisi tiga hari.

**Tim:** Gading, Naufal, Vassel, Farrell (proyek mata kuliah Game Development).

![Warung](Screenshots/Tahap4/arc1.png)

- **Engine:** Unity 6000.5.9f1, URP 2D, Input System baru
- **Scene utama:** `Assets/_Project/Scenes/Main.unity`
- **Panduan art:** [ART_GUIDE.md](ART_GUIDE.md)
- **Riwayat perubahan:** [CHANGELOG.md](CHANGELOG.md)
- **Asal aset:** [CREDITS.md](CREDITS.md)
- **Keseimbangan ekonomi 9 hari:** [BALANCE.md](BALANCE.md)

---

## Cara menjalankan

**Dari Unity**

1. Pasang Unity 6000.5.9f1 lewat Unity Hub, lalu buka folder proyek ini.
2. Buka `Assets/_Project/Scenes/Main.unity`.
3. Tekan Play.

**Membuat build**

`File > Build Profiles`, pilih platform (macOS, Windows, atau Android), lalu Build.
Scene `Main.unity` satu-satunya yang terdaftar, jadi build langsung masuk ke menu
utama. Build macOS terakhir diuji berjalan pada 7 Desember 2026 (±170 MB, keluaran
di `Builds/`, folder ini diabaikan git).

> **Catatan pengembangan:** jangan me-minimize jendela Unity saat Play — Unity berhenti
> menjalankan frame dan game terlihat seperti membeku.

## Kontrol

| Aksi | Keyboard | Sentuh / mouse |
|---|---|---|
| Jalan | `WASD` atau panah | Joystick kiri bawah (muncul saat disentuh) |
| Interaksi | `E` atau `Spasi` | Tombol bulat merah kanan bawah |
| Geprek (tahan) | Tahan `E` / `Spasi` | Tahan tombol interaksi |
| Lanjut dialog | `Spasi` / `Enter` | Klik layar; klik pertama melengkapi teks |
| Jeda | `Esc` | Tombol jeda kanan atas |

Objek yang bisa dipakai ditandai **cincin emas di kakinya**, dan kata kerjanya muncul
di kotak petunjuk kanan bawah.

---

## Tata letak dan alur kerja

Dapur mengikuti gambar referensi Miskin, Menengah, dan Kaya. Deretan atas berisi
nasi, dua penggorengan, cobek, sambal, dan pelengkap. Lemari ayam ada di kanan,
sedangkan sampah, meja saji, dan kasir ada di baris tengah:

```
  [NASI] [GORENG 1/2] [GEPREK] [SAMBAL] [S.IJO] [TELUR] [TAHU] [LALAPAN] [KEJU]
  [SAMPAH]       [PREP]       [MEJA SAJI]       [CUCI]       [KASIR]     [AYAM]
 ──────────────────── lorong pelanggan ────────────────────────────────
  [pintu + keset + antrean]   [meja bernomor 1..n]
```

Alur memasak:

```
Kulkas Ayam → Penggorengan → Cobek → Meja Penyajian → Pelanggan
 (ayam mentah)  (ayam goreng)  (geprek)  (+ nasi, sambal, pelengkap)
```

Stasiun pelengkap bisa digunakan setelah resep yang memakainya terbuka. Meja prep
dan cuci menjadi dekorasi serta penghalang; proses meracik tetap dilakukan di meja saji.

### Menggoreng punya keputusan, bukan hanya timer

| Waktu angkat | Hasil | Efek |
|---|---|---|
| Di jendela awal setelah matang | **PAS** | kualitas penuh, percikan bintang |
| Setelah jendela lewat | Lumayan | kualitas turun ~18% |
| Kelewat batas aman | **GOSONG** | asap, layar bergetar, hanya bisa dibuang |

---

## Siklus permainan

```
Menu → Cutscene pembuka → Briefing hari → Jam operasional → Laporan harian
                                ^                                  │
                                │                                  v
                        Tidur ← Malam di rumah (Ibu/Ayah/Medsos/Toko/Cabang)
```

Tiap **arc berisi 3 hari**; durasi hari naik dari 2:30 sampai maksimal 5:00. Di akhir arc ada laporan ke dosen; kalau lulus, cutscene
transisi memindahkan usaha ke lokasi berikutnya.

| Arc | Lokasi | Yang berubah |
|---|---|---|
| 1 — Perintis | **Warung** (16×8) | 1–2 penggorengan, 1 cobek, 5 meja, perabot kayu sederhana |
| 2 — Pengembangan | **Ruko** (21×9) | 2–3 penggorengan, 2 cobek, 8 meja dua baris, perabot modern, karyawan terbuka |
| 3 — Restoran | **Restoran** (26×10) | 3–4 penggorengan, 2 meja penyajian, 12 meja, booth, cabang terbuka |

Ketiganya adalah peta terpisah yang dibangun dari satu pembangun yang sama
(`BusinessSpec`), jadi alur kerjanya konsisten sementara skalanya benar-benar berubah.

---

## Sistem yang berjalan

**Waktu & suasana**
- Hari operasional mulai 2 menit 30 detik nyata dan bertambah 30 detik tiap hari (maks 5 menit), ditampilkan sebagai jam 09:00–17:00.
- Warna layar bergeser pelan dari pagi yang sejuk → siang terang → sore keemasan,
  dan biru temaram saat malam di rumah.
- **Jam sibuk** di tengah hari: pelanggan datang lebih rapat, kesabaran sedikit turun.
  Rentangnya ditandai di bilah jam, musik ikut lebih cepat, dan warna layar berdenyut hangat.

**Pelanggan**
- 9 tipe dengan kesabaran, bayaran, dan bobot kemunculan berbeda.
- Alur: `masuk → antre → duduk → pesan → tunggu → senang/marah → makan → bayar → pulang`.
- Saat duduk mereka sesekali menoleh dengan jeda acak per orang; kecepatan jalannya juga
  divariasikan, jadi ruangan tidak terasa mati.
- **Food Vlogger** adalah tamu istimewa yang hanya datang kalau diundang lewat media
  sosial. Dilayani sempurna → reputasi melonjak; dibiarkan kecewa → reputasi turun.

**Target per hari**
- Selain omzet, tiap hari punya target tambahan: layani sekian pelanggan, jaga kepuasan
  di atas sekian persen, jual sekian porsi menu tertentu, batasi pelanggan yang kabur,
  atau capai sekian pelayanan sempurna.
- Laporan harian memberi **bintang 1–3**: omzet tercapai, semua target tambahan tercapai,
  dan kepuasan rata-rata di atas 80%.

**Ekonomi & progresi**
- XP dari tiap pesanan menaikkan level memasak → kualitas porsi → harga jual.
- Reputasi naik dari pelayanan sempurna dan promosi, turun saat pelanggan kabur.
- 7 upgrade peralatan (sepatu, kompor, ulekan, penggorengan tambahan, meja, kipas, branding) dan
  4 upgrade dekorasi yang terlihat di tempat usaha (tanaman, lampu, hiasan dinding, karpet & kursi tunggu).
- 8 resep: 2 gratis, 4 dibeli di toko, 2 hadiah dari Ibu.
- Biaya harian: bahan 30% omzet, sewa (Warung gratis, Ruko Rp35.000, Restoran Rp80.000),
  gaji, dan biaya cabang.
- Uang boleh minus. Kalau masih minus saat pulang, usaha bangkrut dan arc diulang dari
  Hari 1 dengan kondisi awal arc.
- Gagal laporan arc: arc diulang, dan dosen memberi keringanan target tiap kali gagal.

**Media sosial (malam)**
| Pilihan | Biaya | Efek besok |
|---|---|---|
| Posting foto | gratis | reputasi +3% |
| Promosi berbayar | Rp12.000 | pelanggan +12% |
| Umumkan diskon | gratis | pelanggan +25%, harga jual −18% |
| Undang food vlogger | Rp40.000 | tamu istimewa datang |

**Karyawan (Arc 2)**
- Tiga peran dengan tugas nyata: **Juru Masak** mengurus rantai ayam sampai geprek siap
  di meja penyajian, **Pramusaji** mengantar porsi jadi ke pelanggan yang paling mendesak,
  **Kasir** menjaga kasir dan menaikkan harga jual.
- Tiap karyawan punya tingkat, kecepatan, dan gaji harian yang dipotong saat tutup.

**Cabang (Arc 3)**
- Cabang tidak dimainkan langsung; setorannya masuk tiap hari, besarnya tergantung
  tingkat cabang, jumlah karyawan yang ditempatkan, dan reputasi.
- Bisa ditingkatkan dan ditambah karyawannya lewat monitor di rumah.

**Cerita**
- Cutscene pembuka (~30 detik): tugas dari dosen → pulang → Ibu menawarkan warungnya →
  kartu judul → hari pertama.
- Cutscene transisi Arc 1→2 dan Arc 2→3, serta penutup setelah arc terakhir.
- Dialog dengan Ibu (resep), Ayah (modal & saran), dan handphone.

**Umpan balik visual**
- Uap dan cipratan minyak di penggorengan, asap saat mulai gosong, debu tiap tumbukan
  ulekan, percikan bintang untuk hasil sempurna.
- Teks mengambang di tempat kejadian: `+Rp18.000`, `PERFECT`, `GOSONG!`, `VIRAL!`.
- Getaran kamera saat ayam gosong, sentakan skala saat porsi lengkap.

**Audio berlapis**
- Musik: menu, siang (lebih cepat saat jam sibuk), malam.
- Ambience: dengung dapur (tetap), gumam pelanggan (kerasnya mengikuti keramaian),
  suara jalanan saat malam di rumah.
- 19 efek suara, termasuk bel pesanan, denting bintang di laporan, suara gosong, dan
  peringatan sebelum ayam gosong atau pelanggan pergi.
- Volume musik dan efek diatur terpisah di Pengaturan atau layar jeda, dan tersimpan.

**Lain-lain**
- Simpan otomatis ke JSON di `Application.persistentDataPath/geprek_save.json`, dengan cadangan `.bak`.
- Save saat jam operasional melanjutkan dari awal shift (checkpoint), bukan posisi pelanggan/masakan saat itu. Save sesudah laporan melanjutkan di rumah dengan hasil hari tetap tersimpan.
- Kontrol sentuh (joystick + tombol) dan keyboard. Tombol sentuh meredup saat keyboard dipakai.
- Menu utama: Mulai Baru, Lanjutkan, Pengaturan (volume, layar penuh), Credits, Keluar.
- Arc 1 punya petunjuk bertahap yang muncul sekali saat pertama dibutuhkan.
- Setelah arc 3: cutscene penutup dan layar tamat dengan opsi Main Lagi.

---

## Tangkapan layar

| Warung | Ruko | Restoran |
|---|---|---|
| ![Warung](Screenshots/Tahap4/arc1.png) | ![Ruko](Screenshots/Tahap4/arc2.png) | ![Restoran](Screenshots/Tahap4/arc3.png) |

| Menu utama | Briefing hari | Menu dalam game |
|---|---|---|
| ![Menu utama](Screenshots/Tahap4/menu.png) | ![Briefing](Screenshots/Tahap4/briefing.png) | ![Menu dalam game](Screenshots/Tahap4/menu_dalam_game.png) |

Tampilan rumah ada di `Screenshots/Tahap4/rumah.png`. Kondisi sebelum polish ada di
`Screenshots/Audit20261207/`.

---

## Peta folder

```
Assets/_Project/
├── Art/
│   ├── Sprites/      6 sheet hasil potong (416 sprite bernama)
│   └── UI/           lantai, dinding, meja kerja, efek, bilah, balon (dibuat prosedural)
├── Audio/
│   ├── SFX/          15 efek suara
│   └── BGM/          3 musik + 3 ambience
├── Data/             ScriptableObject: item, resep, upgrade, pelanggan, hari, arc, config
├── Prefabs/          Player, Customer, Staff
├── Scenes/Main.unity
├── Scripts/
│   ├── Core/         GameManager, state, event bus, statistik harian, cutscene
│   ├── Data/         definisi ScriptableObject + target harian
│   ├── Player/       gerak, animasi, bawaan, interaksi, input
│   ├── Stations/     penggorengan, cobek, meja saji, sumber bahan, kasir, sampah, malam
│   ├── Customers/    pelanggan, spawner, kursi, balon pesanan
│   ├── Progression/  kemajuan, malam hari, medsos, karyawan, cabang
│   ├── Economy/      perhitungan bayaran
│   ├── Save/         simpan & muat
│   ├── UI/           seluruh antarmuka (dibangun lewat kode)
│   └── World/        lokasi, kamera, urutan gambar per-y, efek partikel
└── Editor/           alat build: potong sprite + bangun data/prefab/scene
```

---

## Membangun ulang isi game

Tekstur lantai, dinding, meja dapur, dan latar menu digambar oleh
`python3 Tools/pixel_tiles.py` (Python 3 tanpa pustaka tambahan). Jalankan ulang
hanya kalau ingin mengubah gambarnya. Empat efek suara tambahan (bel, bintang,
gosong, peringatan) dibuat dengan cara yang sama oleh `python3 Tools/synth_sfx.py`.

Lalu dua menu di menubar Unity, dijalankan berurutan **saat tidak sedang Play**:

1. **`Geprek/1. Setup Sprite Sheets`** — mengatur import setting (Point filter, PPU 128,
   tanpa kompresi) dan memotong keenam sheet memakai daftar kotak di `Tools/slices.json`.
2. **`Geprek/2. Build Everything`** — membuat ulang seluruh aset data, prefab, dan scene,
   termasuk ketiga lokasi usaha dan rumah.

Keduanya *idempotent*: aman dijalankan berkali-kali. Artinya isi game diubah lewat kode
di `Assets/_Project/Editor/` lalu dibangun ulang, bukan ditata manual di Inspector.

`Tools/verify_logic.cs` berisi **55 pemeriksaan logika** — pencocokan resep, perhitungan
bayaran, kurva XP, target harian, jam sibuk, tiga lokasi arc, gaji karyawan, setoran
cabang, dan efek diskon. Jalankan dengan:

```
unity command eval_file --file Tools/verify_logic.cs
```

## Menyetel keseimbangan

Simulasi 9 hari untuk empat tipe pemain: `python3 Tools/balance_sim.py`. Hasil dan
alasan tiap angka ada di [BALANCE.md](BALANCE.md).

- `Assets/_Project/Data/Config/GameConfig.asset` — panjang hari, kesabaran dasar, ambang
  penilaian, jendela goreng PAS, modal awal, kurva XP, medsos (promosi, diskon, vlogger),
  hadiah Ayah, gaji dan biaya karyawan, serta biaya dan setoran cabang.
- `Assets/_Project/Data/Recipes`, `Ingredients`, `Upgrades`, `Customers` — harga menu,
  lama masak tiap bahan, biaya upgrade, kesabaran dan bayaran tiap tipe pelanggan.
- `Assets/_Project/Data/Levels/Arc_*.asset` — target omzet dan kepuasan laporan arc.
- `Assets/_Project/Data/Levels/Day_A*_*.asset` — target omzet, target tambahan, jumlah
  pelanggan, kecepatan kedatangan, dan rentang jam sibuk per hari.
- Ukuran dan isi tiap lokasi ada di `BusinessSpec` (`GeprekBuilder.Scene.cs`).

Mengubah aset lewat Inspector langsung berpengaruh; mengubah `BusinessSpec` perlu
menjalankan ulang build.

---

## Catatan & batasan

- **Aset asli** ada di `ArtSource/` (di luar `Assets/`, tidak ikut di-import). Sprite yang
  dipakai game adalah versi yang sudah dibersihkan: halo semi-transparan di tepi gambar dibuang,
  alpha dinormalkan, warna tepi dirambatkan keluar.
- **Audio dibuat prosedural** (sintesis sederhana), bukan rekaman. Cukup untuk prototipe;
  timpa file di `Audio/SFX` dan `Audio/BGM` dengan nama sama kalau mau diganti.
- **Kontrol** sudah diuji lewat input simulasi (gerak keyboard, tombol dan joystick sentuh);
  rasa kontrol di perangkat sungguhan sebaiknya dicek dengan bermain normal.
- **Angka ekonomi** berasal dari simulasi (`Tools/balance_sim.py`) dan perlu dicocokkan
  dengan bermain sungguhan.
- **Cabang bersifat pasif**: menghasilkan setoran harian, bukan peta yang bisa dimasuki.
- **Foto keluarga** sebagai penanda kenangan baru muncul di lokasi ber-`modernDecor`
  (ruko dan restoran); versi di rumah belum berpindah mengikuti arc.

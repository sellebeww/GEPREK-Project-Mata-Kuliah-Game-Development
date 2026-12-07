# Polish visual lewat Blender (tahap 1)

Dokumen ini mencatat apa yang benar-benar diubah, cara membuat ulang asetnya, dan apa yang
belum dikerjakan. Pekerjaan berada di branch `feature/polish-overhaul`; baseline sebelum
perubahan adalah commit `d65e9ab`.

## Masalah yang ditemukan

Latar Warung, Ruko, dan Restoran di game adalah **tiga lukisan penuh hasil AI**
(`Resources/Art/ReferenceWorld/{warung,ruko,restaurant}.png`) dengan teks dan peralatan sudah
tergambar di dalamnya. Akibatnya ketiga tahap terlihat hampir sama, dan menu utama juga memakai
lukisan makanan AI. Titik gameplay (stasiun, kursi, antrean) disejajarkan ke koordinat piksel lukisan.

## Yang diubah

| Area | Sebelum | Sesudah |
|---|---|---|
| Latar Warung | lukisan AI | render 3D Blender: papan jati, bangku merah, ubin putih |
| Latar Ruko | lukisan AI (hampir sama dengan Warung) | tegel semen bermotif, bata putih, kursi teal, lampu gantung |
| Latar Restoran | lukisan AI | parket walnut, panel hijau berlis kuning, meja marmer, booth merah, kandelir |
| Menu utama | lukisan makanan AI | fasad warung senja (3D) |
| Layar muat | tidak ada | baru: ilustrasi 3D, logo, tips bergilir, bilah progres (`UIRoot.Loading.cs`) |
| Oklusi konter | kotak mengikuti lukisan lama | kotak disesuaikan ke objek pulau baru (`ReferenceCounterOcclusion.cs`) |

Koordinat gameplay **tidak diubah**: objek penting di render ditaruh pada piksel yang sama
dengan lukisan lama (`Pixel(x,y) = ((x-836.5)/100, (470-y)/100)`), sehingga
`GeprekReferenceDesigns.cs` tetap berlaku apa adanya.

## Aset Blender

Sumber ada di `BlenderSource/` (di luar `Assets/`):

- `scripts/common.py` pustaka bersama: kamera ortografik miring, render transparan, turun-skala,
  kuantisasi warna, outline cokelat tua, crop rapat.
- `scripts/floors.py` 9 tekstur lantai/dinding yang bisa di-tile (256 px = 2 unit).
- `scripts/furniture.py` meja, kursi, booth Ruko dan Restoran (sprite dengan pivot bawah-tengah).
- `scripts/rooms.py` membangun dan merender ketiga latar penuh 1673 x 940.
- `scripts/loading_art.py` fasad warung untuk layar muat dan menu (`-- menu` untuk varian menu).
- `scripts/menu_art.py` percobaan hero makanan 3D. **Tidak dipakai**: hasilnya (ayam dan sambal)
  belum layak dibanding lukisan lama, jadi tidak dipasang. Disimpan sebagai titik awal.
- `renders/` hasil akhir; `renders/_preview/` pratinjau lokal (diabaikan git).

### Alur ekspor

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
$B --background --factory-startup --python BlenderSource/scripts/floors.py
$B --background --factory-startup --python BlenderSource/scripts/furniture.py
$B --background --factory-startup --python BlenderSource/scripts/rooms.py -- 1 2 3   # ~2-3 menit/ruangan
$B --background --factory-startup --python BlenderSource/scripts/loading_art.py
$B --background --factory-startup --python BlenderSource/scripts/loading_art.py -- menu
```

Lalu salin hasilnya:

- `renders/room_warung.png`, `room_ruko.png`, `room_restaurant.png` ke
  `Assets/_Project/Resources/Art/ReferenceWorld/{warung,ruko,restaurant}.png`
- `renders/loading_geprek.png` ke `Assets/_Project/Resources/Art/loading_geprek.png`
- `renders/menu_facade.png` ke `Assets/_Project/Resources/Art/geprek_menu_warung.png`
- `BlenderSource/export_to_unity.sh` menyalin lantai dan perabot ke `Assets/_Project/Art/Blender/`
  (diimpor oleh `BlenderArtImporter.cs`: PPU 128, Point, tanpa kompresi).

Nama file lama dipertahankan agar GUID dan referensi scene tidak putus. Lukisan asli dicadangkan di
`ArtSource/ReferenceWorld_AI_original/`.

`GeprekBuilder` kini memakai sprite Blender bila ada (`Bl()`, `Furn()`, `Surface()`) dan jatuh balik
ke sprite lama bila tidak; Ruko dan Restoran memakai tekstur dan perabot baru lewat `BusinessSpec`.
Pada tahap ini latar yang tampil tetap berasal dari render penuh (installer referensi menggantikan
lantai builder), jadi tekstur dan perabot builder berfungsi sebagai cadangan.

## Hasil uji (benar-benar dijalankan)

| Pemeriksaan | Hasil |
|---|---|
| `Tools/verify_logic.cs` | 55 dari 55 lulus |
| Edit Mode tests | 18 dari 18 lulus |
| Kompilasi | berhasil, 0 error |
| Console setelah sesi | 0 error; 2 warning berasal dari tes save rusak yang disengaja |
| Ruko + karyawan (preview, 4x kecepatan, ~50 dtk) | 6 dilayani, Rp159.500, 0 salah pesanan |
| Restoran + karyawan (preview, 4x kecepatan, ~55 dtk) | 8 dilayani, Rp163.500, 0 salah pesanan |

Pelanggan melewati status duduk, pesan, tunggu, makan, bayar, pergi (dan marah di Restoran);
karyawan menggoreng, menggeprek, menyiapkan, meracik, mengantar, dan menjaga kasir.
Screenshot lama sudah dihapus di pembersihan Tahap 2; pembanding terbaru ada di `Screenshots/Audit20261207/`.

## Batasan yang diketahui

- **Karakter dan sprite makanan masih dari sheet AI lama** (`Character 1/2.png`, `Foods.png`). Belum diganti.
- **Seni menu hero makanan 3D tidak berhasil** dan tidak dipakai.
- Karena latar adalah gambar tunggal, **upgrade alat/kursi tidak muncul sebagai objek baru** di latar
  (sama seperti sebelumnya dengan lukisan).
- Latar Warung masih sederhana dibanding versi lukisan lama; dekorasi dinding bisa diperkaya.
- Kotak oklusi konter dihitung manual dari render; bila objek pulau digeser, ubah
  `ReferenceCounterOcclusion.cs`.
- **Belum dikerjakan**: audio baru, redesain UI, animasi karakter, profil performa, uji perangkat
  sentuh, uji kompatibilitas save lama, dan regresi 20 langkah penuh (hanya sesi preview otomatis).
- Perlu dicek manual: tampilan di resolusi non-16:9 dan rasa kontrol saat dimainkan langsung.

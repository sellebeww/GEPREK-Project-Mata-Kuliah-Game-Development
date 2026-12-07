# Balance GEPREK!

Disusun 7 Desember 2026 dari `Tools/balance_sim.py`, yang membaca data asli game
(`GameConfig`, resep, hari, arc, pelanggan, upgrade). Jalankan ulang dengan
`python3 Tools/balance_sim.py` setelah mengubah angka; argumen opsional memilih
profil (`pemula`, `rata-rata`, `mahir`, `kesulitan`).

## Prinsip

1. Target harian naik setiap hari. Pemain rata-rata hampir selalu mencapainya,
   pemula kadang meleset.
2. Target arc sekitar 80% dari omzet pemula selama lima hari, jadi satu hari
   buruk tidak menggagalkan arc.
3. Pindah lokasi terasa sebagai langkah besar: meja dan alat bertambah, tetapi
   sewa juga muncul.
4. Uang tidak menumpuk tanpa arti: bahan memakan 30% omzet, gaji dan sewa
   dipotong setiap hari.
5. Tidak ada jalan buntu: gagal laporan memberi keringanan, bangkrut mengulang
   arc dengan modal awal arc.

## Ringkasan simulasi

| Profil | Detik per porsi | Target harian tercapai | Laporan arc | Uang di akhir |
|---|---:|---:|---|---:|
| pemula | 20 | 14/15 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 1.874.500 |
| rata-rata | 15 | 15/15 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 2.448.000 |
| mahir | 11 | 15/15 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 5.205.000 |
| kesulitan | 26 | 16/35 | Arc 1: lulus percobaan ke-2, Arc 2: lulus percobaan ke-2, Arc 3: lulus percobaan ke-3 | 4.246.500 |

Pemula lulus syarat kepuasan dengan tipis (Arc 1: 51% dari minimal 45%).
Profil kesulitan (26 detik per porsi, 40% pesanan telat) awalnya tidak pernah
lulus karena kepuasannya di bawah syarat; dengan keringanan dosen ia lulus di
percobaan kedua atau ketiga. Tidak ada profil yang bangkrut dengan pola belanja
wajar.

## Model simulasi

| Parameter | Nilai |
|---|---|
| Lama hari efektif | 200 detik + separuh waktu tutup 40 detik |
| Kapasitas pemain | durasi hari / detik per porsi, dipercepat upgrade sepatu, kompor, ulekan, penggorengan kedua |
| Jam sibuk | kapasitas x 0,9 |
| Karyawan | juru masak +0,6 porsi per 12 detik, pramusaji +0,3, kasir +6% harga |
| Kursi | Warung 3, Ruko 6, Restoran 10, masing-masing +2 dari upgrade |
| Pelanggan | target hari x (1 + reputasi x 0,55) |
| Bayaran | harga rata-rata menu terbuka x bonus waktu x (0,75 + 0,35 x kualitas) x bonus harga x rata-rata pengali pelanggan |
| Belanja malam | resep termurah yang bisa dibeli, lalu karyawan (Arc 2+), cabang (Arc 3), lalu upgrade berurutan; sisakan uang untuk biaya besok |

Model ini optimis: tidak menghitung salah menu, jalan bolak-balik karena lupa
bahan, atau pesanan yang ditolak. Angkanya perlu dicocokkan dengan bermain
sungguhan.

## Perubahan angka

| Item | Sebelum | Sesudah | Alasan |
|---|---|---|---|
| Biaya bahan | tetap Rp8.000/hari | Rp8.000 + 30% omzet pelanggan | uang sebelumnya menumpuk sampai jutaan di Arc 1 |
| Sewa | tidak ada | Warung Rp0 (milik Ibu), Ruko Rp35.000, Restoran Rp80.000 per hari | pindah lokasi punya konsekuensi |
| Target harian Arc 1 | 55-170 ribu | 90 / 140 / 175 / 205 / 225 ribu | pemula dulu meraup 2 kali target |
| Target harian Arc 2 | 180-320 ribu | 240 / 420 / 600 / 720 / 800 ribu | menu premium dan karyawan melipatgandakan omzet |
| Target harian Arc 3 | 360-600 ribu | 800 / 860 / 920 / 1.000 / 1.100 ribu | |
| Target arc | 420 ribu / 1,15 juta / 2,2 juta | 850 ribu / 2,6 juta / 4,2 juta | sekitar 80% omzet pemula |
| Pelanggan Arc 2 | 18-28 | 17 / 19 / 22 / 25 / 28 | menyesuaikan kapasitas |
| Pelanggan Arc 3 | 30-42 | 28 / 30 / 32 / 34 / 36 | dulu 10-15 pelanggan kabur tiap hari dan reputasi anjlok ke nol |
| Target "layani N" | 15, 24, 26, 36 | 14, 22, 24, 30 | mengikuti jumlah pelanggan baru |
| Gagal laporan arc | ulang dengan syarat sama | syarat omzet -10% per kegagalan (minimal 70%), kepuasan -5 poin (minimal 30%) | menghapus jalan buntu bagi pemain yang kesulitan |

## Harga dan biaya

| Menu | Harga | Dibuka |
|---|---:|---|
| Original | 15.000 | awal |
| Sambal Merah | 18.000 | awal |
| Telur Ceplok | 22.000 | beli 30.000, level 2 |
| Lalapan | 24.000 | beli 45.000, level 3 |
| Sambal Ijo | 26.000 | hadiah Ibu, level 4 |
| Tahu Tempe | 27.000 | beli 70.000, level 5, Arc 2 |
| Keju Leleh | 32.000 | beli 110.000, level 6, Arc 2 |
| Komplit | 38.000 | hadiah Ibu, level 7, Arc 2 |

| Upgrade | Biaya per tingkat | Efek per tingkat |
|---|---|---|
| Sepatu | 25.000 / 40.000 / 70.000 | jalan +12% |
| Kompor | 35.000 / 60.000 / 100.000 | goreng +15% |
| Ulekan | 30.000 / 50.000 / 85.000 | geprek +20% |
| Penggorengan kedua | 60.000 | +1 penggorengan |
| Kursi | 55.000 / 105.000 | +1 meja |
| Kipas | 40.000 / 70.000 / 130.000 | kesabaran +10% |
| Branding | 70.000 / 125.000 / 225.000 | harga +8% |

| Karyawan dan cabang | Angka |
|---|---|
| Rekrut | 90.000 x 1,55^n (90 / 140 / 215 / 335 ribu) |
| Gaji | 15.000 x tingkat per hari |
| Buka cabang | 260.000 x 1,75^n |
| Setoran cabang | 32.000 x tingkat x faktor karyawan x faktor reputasi |
| Biaya cabang | 8.000 per tingkat + 6.000 per karyawan per hari |

Semua angka ini ada di `GameConfig.asset` dan aset data, dan ditulis oleh
`GeprekBuilder.Data.cs` saat `Build Everything`.

## Contoh 15 hari pemain rata-rata

| Arc | Hari | Target | Pelanggan | Dilayani | Omzet | Uang akhir | Bintang | Catatan malam |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 90.000 | 8 | 8 | 132.000 | 104.500 | 2 | modal Ayah, resep telur, sepatu 1 |
| 1 | 2 | 140.000 | 10 | 10 | 210.000 | 158.500 | 2 | resep lalapan, sepatu 2 |
| 1 | 3 | 175.000 | 14 | 14 | 315.000 | 301.000 | 2 | resep sambal_ijo (Ibu), sepatu 3 |
| 1 | 4 | 205.000 | 18 | 14 | 343.000 | 498.000 | 1 | kompor 1 |
| 1 | 5 | 225.000 | 22 | 15 | 375.000 | 692.500 | 1 | kompor 2 |
| 1 | lapor | 850.000 |  |  | 1.375.000 | 692.500 |  | LULUS (kepuasan 58%) |
| 2 | 1 | 240.000 | 21 | 15 | 390.000 | 577.500 | 1 | modal Ayah, resep tahu_tempe, resep keju, rekrut cook, kompor 3 |
| 2 | 2 | 420.000 | 23 | 23 | 667.000 | 791.500 | 2 | resep komplit (Ibu), rekrut server, kursi 1 |
| 2 | 3 | 600.000 | 30 | 30 | 945.000 | 1.060.000 | 2 | rekrut cashier, kursi 2 |
| 2 | 4 | 720.000 | 38 | 31 | 1.054.000 | 1.680.000 | 1 | ulekan 1 |
| 2 | 5 | 800.000 | 43 | 31 | 1.069.500 | 2.290.500 | 1 | ulekan 2 |
| 2 | lapor | 2.600.000 |  |  | 4.125.500 | 2.290.500 |  | LULUS (kepuasan 62%) |
| 3 | 1 | 800.000 | 42 | 31 | 1.085.000 | 2.857.000 | 1 | modal Ayah, ulekan 3 |
| 3 | 2 | 860.000 | 44 | 31 | 1.085.000 | 3.153.500 | 1 | buka cabang, branding 1 |
| 3 | 3 | 920.000 | 45 | 31 | 1.198.500 | 3.276.000 | 1 | buka cabang, branding 2 |
| 3 | 4 | 1.000.000 | 45 | 31 | 1.319.500 | 3.038.000 | 1 | buka cabang, branding 3 |
| 3 | 5 | 1.100.000 | 45 | 31 | 1.420.000 | 2.448.000 | 1 | buka cabang, kipas 1 |
| 3 | lapor | 4.200.000 |  |  | 6.108.000 | 2.448.000 |  | LULUS (kepuasan 65%) |

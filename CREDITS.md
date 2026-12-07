# Credits

## Tim

Gading, Naufal, Vassel, Farrell. Proyek mata kuliah Game Development.

## Aset visual

| Aset | Asal | Lokasi |
|---|---|---|
| Sheet karakter (16 tokoh, 4 arah), perabot, peralatan dapur, makanan, ikon | Sheet milik tim | `ArtSource/*.png`, dipotong ke `Assets/_Project/Art/Sprites/` lewat `Tools/slices.json` |
| Balon pesanan, ikon suasana hati, bingkai kesabaran, papan menu | Sheet milik tim, diekspor ulang ke 128 px | `ArtSource/Aset/WarungPhase2/` ke `Assets/Sprites/Warung/` |
| Lantai, dinding, dan meja dapur Warung, Ruko, Restoran, serta rumah | Digambar lewat kode oleh tim | `Tools/pixel_tiles.py` ke `Assets/_Project/Art/Tiles/` |
| Latar menu utama dan layar muat (depan warung saat senja) | Digambar lewat kode oleh tim | `Tools/pixel_tiles.py` ke `Assets/_Project/Resources/Art/menu_warung.png` |
| Latar kelas untuk adegan kampus | Digambar lewat kode oleh tim | `Tools/pixel_tiles.py` ke `Assets/_Project/Resources/Art/campus.png` |
| Efek (uap, percikan, cincin), bayangan, bilah, plakat | Dibuat prosedural oleh tim | `Assets/_Project/Art/UI/` |
| Mockup dan lembar referensi dapur | Referensi desain, tidak dipakai langsung di game | `ArtSource/Aset/CustomerTiers/`, `ArtSource/Aset/Referensi/` |

## Audio

Seluruh musik, ambience, dan efek suara disintesis sederhana oleh tim
(`Assets/_Project/Audio/`). Tidak ada rekaman pihak ketiga. Bel pesanan, denting
bintang, suara gosong, dan bip peringatan dibuat oleh `Tools/synth_sfx.py`.

## Font

Font bawaan Unity (`LegacyRuntime.ttf`). Bila tidak tersedia, game memakai font
sistem Helvetica.

## Perangkat

Unity 6000.5.9f1 (URP 2D, Input System), Python 3 (pustaka standar saja) untuk
generator tile.

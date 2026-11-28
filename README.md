# Bikin Game Python dari HP — Pygame

Game ular (Snake) sederhana yang dibuat **dari HP**, untuk tutorial YouTube #16
**"Bikin Game Python dari HP — Pygame"**.

> 🎬 Video tutorial: (tautan video menyusul — akan diisi setelah video terbit)
>
> Video ini dibuat dengan bantuan AI (Muse) dan kode diperiksa.

## Cara main

- Gerakkan ular dengan **tombol panah keyboard** atau **WASD**.
- Atau ketuk **4 tombol panah di panel bawah** (layar sentuh).
- Makan **buah merah**: skor +1, ular memanjang 1 kotak, ular makin cepat.
- Tabrak **dinding** atau **badan sendiri** = game over.
- Main lagi: tekan **R** atau ketuk tombol **"Main Lagi"** di panel bawah.

## Cara install di HP

### Termux (Android)
```bash
pkg install python
pkg install x11-repo
pkg install sdl2 sdl2-gfx sdl2-image sdl2-mixer sdl2-ttf
pkg install xorgproto
pip install pygame
```
Termux berbasis teks, jadi untuk **melihat jendela game** butuh aplikasi
**XServer XSDL** (gratis) sebagai layar X. Jalankan game dari Termux,
tampilannya muncul di XServer XSDL.

### Pydroid 3 (Android, alternatif)
Pydroid 3 mencantumkan dukungan **pygame 2** di Play Store. Install Pydroid 3,
install pygame dari repositori bawaannya, lalu buka `snake.py` dan jalankan.

### Komputer (untuk mencoba dulu)
```bash
pip install -r requirements.txt
python3 snake.py
```

## File di repo ini

| File | Isi |
| --- | --- |
| `snake.py` | Game lengkap (versi final di video) |
| `snake_tahap1.py` | Tahap 1: ular bergerak saja |
| `snake_tahap2.py` | Tahap 2: ular + buah + skor |
| `test_snake.py` | Pengujian headless (tanpa jendela) |
| `PANDUAN.md` | Panduan langkah demi langkah mengikuti video |
| `requirements.txt` | `pygame` |

## Struktur kode (`snake.py`)

- **Class `Permainan`** — logika game murni Python, tanpa jendela: `langkah()`
  (gerak 1 kotak), `ubah_arah()` (tolak arah berlawanan), `makan()`
  (skor +1, ular memanjang), `tabrak()` (dinding / badan sendiri),
  `mulai_ulang()`. Sengaja dipisah supaya bisa diuji tanpa membuka jendela.
- **`main()`** — jendela Pygame 480x640: arena 480x480 di atas
  (grid 20 px, 24x24 kotak), panel kontrol 160 px di bawah.
- **Tombol sentuh** — `tombol_panah()` dan `tombol_main_lagi()` mengembalikan
  `pygame.Rect`; ketukan dideteksi lewat `MOUSEBUTTONDOWN` (`tangani_klik()`).
- **Kecepatan** — `jam.tick(10)` di awal, +1 tiap buah dimakan, maks 18.

Jalankan pengujian headless:
```bash
SDL_VIDEODRIVER=dummy python3 test_snake.py
```

## Apa yang sudah / belum diuji

**SUDAH diuji** (di VM, 29 Nov 2026):
- `python3 -m py_compile` semua file `.py` lolos.
- Logika game headless (`SDL_VIDEODRIVER=dummy`): ular bergerak sesuai arah,
  makan buah → skor +1 dan ular memanjang, tabrakan dinding → game over,
  restart (R) → skor 0 dan ular kembali ke posisi awal, arah berlawanan
  ditolak, tombol sentuh (panah + Main Lagi) merespons klik sintetis.
- `snake_tahap1.py` dan `snake_tahap2.py` jalan headless tanpa error.

**BELUM diuji**:
- Main di **HP sungguhan** (Termux / Pydroid 3).
- Kontrol sentuh di **layar HP sungguhan**.

Ditulis plainly: kalau kamu coba di HP dan ada yang tidak jalan, laporkan
lewat Issues di repo ini.

## Lisensi

MIT — lihat `LICENSE`.

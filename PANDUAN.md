# Panduan — Bikin Game Python dari HP (Pygame)

Panduan langkah demi langkah mengikuti video tutorial YouTube #16.
Semua perintah di bawah diketik di HP (Termux atau Pydroid 3).

> Video ini dibuat dengan bantuan AI (Muse) dan kode diperiksa.

## 0. Persiapan di HP

**Termux:**
```bash
pkg install python
pkg install x11-repo
pkg install sdl2 sdl2-gfx sdl2-image sdl2-mixer sdl2-ttf
pkg install xorgproto
pip install pygame
```
Install juga aplikasi **XServer XSDL** (gratis) — Termux berbasis teks,
jadi jendela game tampil di XServer XSDL.

**Pydroid 3 (alternatif):** install Pydroid 3, lalu install pygame dari
repositori bawaannya (mencantumkan dukungan pygame 2 di Play Store).

**Ambil kodenya:**
```bash
git clone https://github.com/buahrasa01-hub/game-python-dari-hp.git
cd game-python-dari-hp
```

## 1. Tahap 1 — ular bergerak saja

Buka `snake_tahap1.py`. Isinya:
- Jendela 480x640, arena 480x480 di atas, panel 160 px di bawah.
- Ular hijau 3 kotak, mulai di tengah, bergerak ke kanan.
- `jam.tick(10)` — game berjalan 10 langkah per detik.
- Tombol panah / WASD mengubah arah; arah berlawanan ditolak
  (ular tidak boleh langsung putar balik).
- Tabrak dinding atau badan sendiri = game over; tekan **R** untuk ulang.

Jalankan:
```bash
python3 snake_tahap1.py
```

## 2. Tahap 2 — tambah buah dan skor

Buka `snake_tahap2.py`. Yang baru dibanding tahap 1:
- Buah merah muncul di kotak kosong acak (`buat_buah()`).
- Makan buah: skor +1, ular memanjang 1 kotak, buah muncul lagi.
- Skor tampil di panel bawah.

Jalankan:
```bash
python3 snake_tahap2.py
```

## 3. Versi lengkap — tombol sentuh dan makin cepat

Buka `snake.py`. Yang baru dibanding tahap 2:
- **4 tombol panah di panel bawah** — ketukan dideteksi lewat
  `MOUSEBUTTONDOWN` pada `pygame.Rect` tiap tombol (`tombol_panah()`).
  Inilah yang membuat game bisa dimainkan dengan jari di layar HP.
- **Tombol "Main Lagi"** muncul di panel saat game over; bisa juga
  tekan **R** di keyboard.
- **Kecepatan naik**: mulai `jam.tick(10)`, +1 tiap buah dimakan,
  maksimal 18.
- Pesan game over menampilkan skor akhir + "Tekan R atau ketuk Main Lagi".

Jalankan:
```bash
python3 snake.py
```

## 4. Kontrol lengkap

| Input | Fungsi |
| --- | --- |
| Panah atas / W | Ular ke atas |
| Panah bawah / S | Ular ke bawah |
| Panah kiri / A | Ular ke kiri |
| Panah kanan / D | Ular ke kanan |
| Ketuk panah di panel | Sama seperti tombol keyboard |
| R / ketuk "Main Lagi" | Main lagi setelah game over |

## 5. Struktur kode (`snake.py`)

- `class Game` — logika game, tanpa jendela. Method penting:
  `langkah()`, `ubah_arah()`, `makan()`, `tabrak()`, `mulai_ulang()`,
  `buat_buah()`. Karena terpisah dari jendela, logika ini bisa diuji
  tanpa membuka game — lihat `test_snake.py`.
- `tombol_panah()`, `tombol_main_lagi()` — posisi tombol sentuh.
- `tangani_klik()`, `tangani_tombol()` — mengubah ketukan/tombol
  menjadi aksi game.
- `main()` — loop utama Pygame: baca input, gerakkan ular, gambar
  arena + ular + buah + panel, `jam.tick(permainan.kecepatan)`.

## 6. Menguji tanpa membuka jendela (opsional)

Di komputer/VM, dengan driver video dummy:
```bash
SDL_VIDEODRIVER=dummy python3 test_snake.py
```
Menguji gerak, makan, skor, game over, restart, arah berlawanan,
dan tombol sentuh — semuanya tanpa jendela.

## Apa yang sudah / belum diuji

**SUDAH diuji** (di VM, 29 Nov 2026): `py_compile` semua file `.py`;
logika headless (gerak, makan, skor, game over, restart, arah berlawanan,
tombol sentuh); `snake_tahap1.py` dan `snake_tahap2.py` jalan headless
tanpa error.

**BELUM diuji**: main di HP sungguhan (Termux / Pydroid 3) dan kontrol
sentuh di layar HP sungguhan. Kalau kamu yang pertama mencoba di HP,
kabari hasilnya lewat Issues di repo ini.

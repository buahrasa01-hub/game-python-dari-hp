"""Pengujian headless game ular (snake.py).

Jalankan dengan driver video dummy — tanpa jendela sungguhan:
    SDL_VIDEODRIVER=dummy python3 test_snake.py

Menguji:
  (1) ular bergerak sesuai arah
  (2) makan buah -> skor +1 dan ular memanjang
  (3) tabrakan dinding -> game over
  (4) restart (R) -> skor 0 dan ular kembali ke posisi awal
  (5) arah berlawanan ditolak
  (6) tombol sentuh (kotak panah + Main Lagi) ada dan merespons klik sintetis
Plus tambahan: tabrakan badan sendiri, dan kecepatan naik tiap buah (maks 18).
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from snake import Permainan, tangani_klik, tangani_tombol, tombol_main_lagi, tombol_panah  # noqa: E402

PASSED = []


def cek(nama, kondisi, detail=""):
    status = "LOLOS" if kondisi else "GAGAL"
    print(f"[{status}] {nama}" + (f" — {detail}" if detail else ""))
    if kondisi:
        PASSED.append(nama)
    else:
        raise AssertionError(f"{nama} GAGAL: {detail}")


def test_1_bergerak():
    g = Permainan(seed=1)
    awal = g.ular[0]
    g.langkah()
    cek("(1) ular bergerak sesuai arah", g.ular[0] == (awal[0] + 1, awal[1]),
        f"kepala {awal} -> {g.ular[0]}")
    g.ubah_arah(0, -1)
    g.langkah()
    cek("(1b) ular belok ke atas", g.ular[0] == (awal[0] + 1, awal[1] - 1),
        f"kepala {g.ular[0]}")


def test_2_makan():
    g = Permainan(seed=1)
    kepala = g.ular[0]
    g.buah = (kepala[0] + 1, kepala[1])  # letakkan buah tepat di depan
    panjang_awal = len(g.ular)
    g.langkah()
    cek("(2) makan buah -> skor +1", g.skor == 1, f"skor={g.skor}")
    cek("(2b) ular memanjang 1 kotak", len(g.ular) == panjang_awal + 1,
        f"panjang {panjang_awal} -> {len(g.ular)}")
    cek("(2c) buah muncul lagi di kotak kosong",
        g.buah not in g.ular and 0 <= g.buah[0] < 24 and 0 <= g.buah[1] < 24,
        f"buah baru {g.buah}")


def test_3_tabrak_dinding():
    g = Permainan(seed=1)
    g.ular = [(23, 12), (22, 12), (21, 12)]  # kepala di tepi kanan
    g.arah = (1, 0)
    g.langkah()
    cek("(3) tabrakan dinding -> game over", g.game_over is True,
        f"game_over={g.game_over}")


def test_3b_tabrak_badan():
    g = Permainan(seed=1)
    # Ular melingkar: kepala di (12,12) bergerak ke bawah ke (12,13) yang
    # ditempati badan (bukan ekor) -> tabrakan.
    g.ular = [(12, 12), (12, 13), (13, 13), (13, 12)]
    g.arah = (0, 1)
    g.langkah()
    cek("(3b) tabrakan badan sendiri -> game over", g.game_over is True,
        f"game_over={g.game_over}")


def test_4_restart():
    g = Permainan(seed=1)
    g.ular = [(23, 12), (22, 12), (21, 12)]
    g.arah = (1, 0)
    g.skor = 5
    g.langkah()  # game over
    assert g.game_over
    hasil = tangani_tombol(pygame.K_r, g)  # tekan R
    cek("(4) restart (R) -> skor 0", g.skor == 0 and hasil == "restart",
        f"skor={g.skor}, hasil={hasil}")
    cek("(4b) restart -> ular kembali ke posisi awal",
        g.ular == [(12, 12), (11, 12), (10, 12)] and g.game_over is False,
        f"ular={g.ular}, game_over={g.game_over}")
    cek("(4c) restart -> kecepatan kembali 10", g.kecepatan == 10,
        f"kecepatan={g.kecepatan}")


def test_5_arah_berlawanan_ditolak():
    g = Permainan(seed=1)
    hasil = g.ubah_arah(-1, 0)  # dari kanan langsung ke kiri
    cek("(5) arah berlawanan ditolak", hasil is False and g.arah == (1, 0),
        f"arah={g.arah}, hasil={hasil}")


def test_6_tombol_sentuh():
    tombol = tombol_panah()
    cek("(6) 4 tombol panah ada", set(tombol) == {"atas", "bawah", "kiri", "kanan"},
        f"tombol={sorted(tombol)}")
    cek("(6b) semua tombol panah di dalam panel bawah (y 480-640)",
        all(480 <= r.top and r.bottom <= 640 and 0 <= r.left and r.right <= 480
            for r in tombol.values()),
        f"kotak atas={tombol['atas']}")
    g = Permainan(seed=1)
    hasil = tangani_klik(tombol["atas"].center, g)  # ketuk tombol atas
    cek("(6c) ketuk tombol atas -> ular belok ke atas",
        hasil == "arah" and g.arah == (0, -1), f"arah={g.arah}, hasil={hasil}")
    # Tombol Main Lagi: hanya saat game over
    g.game_over = True
    g.skor = 7
    kotak = tombol_main_lagi()
    cek("(6d) tombol Main Lagi ada & di panel bawah",
        480 <= kotak.top and kotak.bottom <= 640, f"kotak={kotak}")
    hasil = tangani_klik(kotak.center, g)
    cek("(6e) ketuk Main Lagi -> restart (skor 0)",
        hasil == "main_lagi" and g.skor == 0 and g.game_over is False,
        f"skor={g.skor}, hasil={hasil}")


def test_7_kecepatan():
    g = Permainan(seed=1)
    cek("(7) kecepatan awal 10", g.kecepatan == 10, f"kecepatan={g.kecepatan}")
    for _ in range(8):  # makan 8 buah
        kepala = g.ular[0]
        g.buah = (kepala[0] + 1, kepala[1]) if kepala[0] < 23 else (kepala[0] - 1, kepala[1])
        if kepala[0] >= 23:
            g.arah = (-1, 0)
        g.langkah()
    cek("(7b) kecepatan naik +1 per buah (maks 18)",
        g.kecepatan == 18 and g.skor == 8,
        f"skor={g.skor}, kecepatan={g.kecepatan}")


if __name__ == "__main__":
    pygame.init()
    try:
        test_1_bergerak()
        test_2_makan()
        test_3_tabrak_dinding()
        test_3b_tabrak_badan()
        test_4_restart()
        test_5_arah_berlawanan_ditolak()
        test_6_tombol_sentuh()
        test_7_kecepatan()
    finally:
        pygame.quit()
    print(f"\nSEMUA {len(PASSED)} PENGUJIAN LOLOS")

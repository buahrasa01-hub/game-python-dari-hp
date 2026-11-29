"""Unit test baru untuk logika game ular (snake.py) — gaya unittest.

Jalankan dari root repo:
    SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ../venv-snake/bin/python -m unittest discover -s tests -v

Driver SDL dummy dipasang SEBELUM import pygame supaya tidak butuh
jendela/layar sungguhan (pola yang sama seperti test_snake.py).
"""

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from snake import (  # noqa: E402
    GRID,
    KECEPATAN_AWAL,
    KECEPATAN_MAKS,
    LEBAR,
    TINGGI,
    Permainan,
    gambar_tombol,
    tangani_klik,
    tangani_tombol,
    tombol_main_lagi,
    tombol_panah,
    utama,
)


class TestTabrak(unittest.TestCase):
    """test_tabrak: memeriksa fungsi tabrak() langsung."""

    def test_tabrak(self):
        g = Permainan(seed=1)

        # Keempat dinding: kiri, kanan, atas, bawah -> True.
        self.assertTrue(g.tabrak((-1, 12)))
        self.assertTrue(g.tabrak((GRID, 12)))
        self.assertTrue(g.tabrak((12, -1)))
        self.assertTrue(g.tabrak((12, GRID)))

        # Kotak di dalam arena yang kosong (tidak ada ular) -> False.
        # Cari kotak yang bukan bagian dari ular.
        kotak_kosong = None
        for x in range(GRID):
            for y in range(GRID):
                if (x, y) not in g.ular:
                    kotak_kosong = (x, y)
                    break
            if kotak_kosong is not None:
                break
        self.assertIsNotNone(kotak_kosong)
        self.assertFalse(g.tabrak(kotak_kosong))

        # Badan sendiri -> True, KECUALI sel ekor (ekor dikecualikan karena
        # akan bergeser maju pada langkah berikutnya).
        self.assertTrue(g.tabrak(g.ular[1]))
        self.assertFalse(g.tabrak(g.ular[-1]))

    def test_langkah_ke_ekor(self):
        # Ular melingkar: kepala (12,12), ekor (13,12). Bergerak ke kanan
        # (langsung ke sel ekor) TIDAK boleh game over karena ekor bergeser.
        g = Permainan(seed=1)
        g.ular = [(12, 12), (12, 13), (13, 13), (13, 12)]
        g.arah = (1, 0)
        g.langkah()
        self.assertFalse(g.game_over)
        self.assertEqual(g.ular[0], (13, 12))
        self.assertEqual(len(g.ular), 4)


class TestBekuSetelahGameOver(unittest.TestCase):
    """test_beku_setelah_game_over: setelah game over, langkah() beku."""

    def test_beku_setelah_game_over(self):
        g = Permainan(seed=1)
        g.ular = [(23, 12), (22, 12), (21, 12)]
        g.arah = (1, 0)
        g.langkah()  # tabrak dinding kanan -> game over
        self.assertTrue(g.game_over)

        ular_sebelum = list(g.ular)
        skor_sebelum = g.skor
        for _ in range(50):  # langkah() berkali-kali
            g.langkah()

        self.assertEqual(g.ular, ular_sebelum)
        self.assertEqual(g.skor, skor_sebelum)
        self.assertTrue(g.game_over)


class TestBuah(unittest.TestCase):
    """test_buah: posisi buah selalu valid dan deterministik per seed."""

    def test_buah(self):
        # 50 game berbeda dengan seed acak: buah tidak pernah muncul
        # di atas ular dan selalu berada di dalam grid 0..23.
        for seed in range(50):
            g = Permainan(seed=seed)
            self.assertNotIn(g.buah, g.ular,
                             msg=f"seed {seed}: buah {g.buah} menimpa ular")
            self.assertTrue(0 <= g.buah[0] < GRID and 0 <= g.buah[1] < GRID,
                            msg=f"seed {seed}: buah {g.buah} di luar grid")

        # Dua Permainan(seed=42) menghasilkan buah pertama yang sama
        # (deterministik), sedangkan seed berbeda boleh berbeda.
        a = Permainan(seed=42)
        b = Permainan(seed=42)
        self.assertEqual(a.buah, b.buah)

        # Seed berbeda boleh berbeda: kumpulan buah dari banyak seed tidak
        # boleh semuanya identik.
        buah_seed = {Permainan(seed=s).buah for s in range(50)}
        self.assertGreater(len(buah_seed), 1,
                           "seed berbeda tidak boleh selalu menghasilkan "
                           "buah yang sama")


class TestBatasKecepatan(unittest.TestCase):
    """test_batas_kecepatan: kecepatan tidak pernah melebihi 18."""

    def test_batas_kecepatan(self):
        g = Permainan(seed=1)
        for i in range(15):  # makan 15 buah berturut-turut
            kepala = g.ular[0]
            # Bergerak ke kanan sampai x=22, lalu belok ke atas, supaya
            # ular tidak menabrak dinding maupun badannya sendiri.
            if kepala[0] < GRID - 1 and g.arah == (1, 0):
                g.arah = (1, 0)
                g.buah = (kepala[0] + 1, kepala[1])
            else:
                g.arah = (0, -1)
                g.buah = (kepala[0], kepala[1] - 1)
            g.langkah()
            self.assertFalse(g.game_over,
                             msg=f"game over pada langkah makan ke-{i + 1}")

        self.assertEqual(g.skor, 15)
        self.assertEqual(g.kecepatan, KECEPATAN_MAKS)
        self.assertLessEqual(g.kecepatan, KECEPATAN_MAKS)


class TestUbahArah(unittest.TestCase):
    """test_ubah_arah: aturan ganti arah (tidak boleh putar balik)."""

    def test_ubah_arah(self):
        g = Permainan(seed=1)
        self.assertEqual(g.arah, (1, 0))

        # Arah sama (1,0) -> False.
        self.assertFalse(g.ubah_arah(1, 0))
        # Arah (0,0) -> False.
        self.assertFalse(g.ubah_arah(0, 0))

        # Belok 90 derajat ke atas -> True.
        self.assertTrue(g.ubah_arah(0, -1))
        self.assertEqual(g.arah, (0, -1))

        # Setelah menghadap ke atas, belok ke kiri diperbolehkan
        # (bukan kebalikan dari arah saat itu).
        self.assertTrue(g.ubah_arah(-1, 0))
        self.assertEqual(g.arah, (-1, 0))

        # Putar balik dari arah baru ditolak (kebalikan (-1,0) = (1,0)).
        self.assertFalse(g.ubah_arah(1, 0))
        self.assertEqual(g.arah, (-1, 0))


class TestTombolKeyboard(unittest.TestCase):
    """test_tombol_keyboard: WASD, R saat belum game over, tombol tak dikenal."""

    def test_tombol_keyboard(self):
        # WASD mengubah arah seperti panah.
        g = Permainan(seed=1)
        self.assertEqual(tangani_tombol(pygame.K_w, g), "arah")
        self.assertEqual(g.arah, (0, -1))
        self.assertEqual(tangani_tombol(pygame.K_a, g), "arah")
        self.assertEqual(g.arah, (-1, 0))
        self.assertEqual(tangani_tombol(pygame.K_s, g), "arah")
        self.assertEqual(g.arah, (0, 1))
        self.assertEqual(tangani_tombol(pygame.K_d, g), "arah")
        self.assertEqual(g.arah, (1, 0))

        # Tombol R saat game BELUM over -> None dan skor/ular tidak berubah.
        g = Permainan(seed=1)
        g.skor = 7
        ular_sebelum = list(g.ular)
        hasil = tangani_tombol(pygame.K_r, g)
        self.assertIsNone(hasil)
        self.assertEqual(g.skor, 7)
        self.assertEqual(g.ular, ular_sebelum)
        self.assertFalse(g.game_over)

        # Tombol tak dikenal (mis. K_SPACE) -> None.
        hasil = tangani_tombol(pygame.K_SPACE, g)
        self.assertIsNone(hasil)
        self.assertEqual(g.arah, (1, 0))

        # Tombol panah keyboard -> "arah".
        g2 = Permainan(seed=2)
        self.assertEqual(tangani_tombol(pygame.K_UP, g2), "arah")
        self.assertEqual(g2.arah, (0, -1))
        self.assertEqual(tangani_tombol(pygame.K_LEFT, g2), "arah")
        self.assertEqual(g2.arah, (-1, 0))


class TestKlik(unittest.TestCase):
    """test_klik: klik di arena kosong, Main Lagi belum game over, panah."""

    def test_klik(self):
        # Klik di area kosong (10,10) di dalam arena -> None.
        g = Permainan(seed=1)
        self.assertIsNone(tangani_klik((10, 10), g))

        # Klik tombol Main Lagi saat game BELUM over -> bukan "main_lagi"
        # dan tidak merestart.
        g.skor = 7
        kotak = tombol_main_lagi()
        hasil = tangani_klik(kotak.center, g)
        self.assertNotEqual(hasil, "main_lagi")
        self.assertEqual(g.skor, 7)
        self.assertFalse(g.game_over)

        # Klik tombol panah saat game over -> "arah".
        g.game_over = True
        hasil = tangani_klik(tombol_panah()["atas"].center, g)
        self.assertEqual(hasil, "arah")
        self.assertEqual(g.arah, (0, -1))


class TestMulaiUlang(unittest.TestCase):
    """test_mulai_ulang: setelah game over, mulai_ulang() mereset semuanya."""

    def test_mulai_ulang(self):
        g = Permainan(seed=1)
        g.ular = [(23, 12), (22, 12), (21, 12)]
        g.arah = (1, 0)
        g.skor = 99
        g.langkah()  # game over
        self.assertTrue(g.game_over)

        g.mulai_ulang()

        self.assertEqual(g.arah, (1, 0))
        self.assertEqual(g.skor, 0)
        self.assertEqual(g.kecepatan, KECEPATAN_AWAL)
        self.assertFalse(g.game_over)
        tengah = GRID // 2
        self.assertEqual(g.ular, [(tengah, tengah), (tengah - 1, tengah),
                                  (tengah - 2, tengah)])
        self.assertTrue(0 <= g.buah[0] < GRID and 0 <= g.buah[1] < GRID)
        self.assertNotIn(g.buah, g.ular)


class TestPanjangUlar(unittest.TestCase):
    """test_panjang_ular: panjang tetap tanpa makan, +1 per buah."""

    def test_panjang_ular(self):
        g = Permainan(seed=1)
        # 10 langkah tanpa makan -> panjang tetap 3.
        for _ in range(10):
            g.langkah()
        self.assertEqual(len(g.ular), 3)

        # Makan 3 buah -> panjang 6 (bertambah tepat 1 per buah).
        g2 = Permainan(seed=2)
        for _ in range(3):
            kepala = g2.ular[0]
            if kepala[0] < GRID - 1:
                g2.arah = (1, 0)
                g2.buah = (kepala[0] + 1, kepala[1])
            else:
                g2.arah = (0, -1)
                g2.buah = (kepala[0], kepala[1] - 1)
            g2.langkah()
            self.assertFalse(g2.game_over)
        self.assertEqual(g2.skor, 3)
        self.assertEqual(len(g2.ular), 6)


class TestKonstanta(unittest.TestCase):
    """test_konstanta: ukuran grid dan kecepatan sesuai spesifikasi."""

    def test_konstanta(self):
        self.assertEqual(GRID, 24)
        self.assertEqual(KECEPATAN_AWAL, 10)
        self.assertEqual(KECEPATAN_MAKS, 18)
        self.assertEqual(LEBAR, 480)
        self.assertEqual(TINGGI, 640)


class TestGambarDanUtama(unittest.TestCase):
    """test_gambar_dan_utama: smoke test headless untuk gambar_tombol() & utama()."""

    def test_gambar_dan_utama(self):
        pygame.init()
        try:
            layar = pygame.Surface((LEBAR, TINGGI))
            huruf = pygame.font.Font(None, 28)
            gambar_tombol(layar, huruf)  # tidak boleh melempar exception

            # utama() dengan SNAKE_MAX_FRAMES=5 berjalan sampai selesai.
            os.environ["SNAKE_MAX_FRAMES"] = "5"
            utama()
            del os.environ["SNAKE_MAX_FRAMES"]
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main()

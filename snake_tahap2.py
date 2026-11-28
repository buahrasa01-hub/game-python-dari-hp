"""
Bikin Permainan Python dari HP — Pygame (TAHAP 2: ular + buah + skor)
Tutorial YouTube #16 — repo: buahrasa01-hub/game-python-dari-hp

Tahap 2 = tahap 1 + buah merah dan skor. Makan buah: skor +1,
ular memanjang 1 kotak, buah muncul lagi di kotak kosong acak.
Tabrak dinding atau badan sendiri = game over, tekan R untuk ulang.
(Belum ada tombol sentuh & tombol "Main Lagi" — itu di snake.py.)
"""

import os
import random

import pygame

LEBAR = 480
TINGGI = 640
ARENA = 480
UKURAN_KOTAK = 20
GRID = ARENA // UKURAN_KOTAK   # 24 x 24 kotak

WARNA_LATAR = (20, 20, 40)
WARNA_PANEL = (30, 30, 55)
WARNA_ULAR = (40, 180, 80)
WARNA_KEPALA = (110, 230, 130)
WARNA_BUAH = (230, 60, 60)
WARNA_TEKS = (255, 255, 255)


class Permainan:
    """Logika tahap 2: ular + buah + skor."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.mulai_ulang()

    def mulai_ulang(self):
        tengah = GRID // 2
        self.ular = [(tengah, tengah), (tengah - 1, tengah), (tengah - 2, tengah)]
        self.arah = (1, 0)
        self.skor = 0
        self.game_over = False
        self.buah = self.buat_buah()

    def buat_buah(self):
        kosong = [(x, y) for x in range(GRID) for y in range(GRID)
                  if (x, y) not in self.ular]
        return self.rng.choice(kosong)

    def ubah_arah(self, dx, dy):
        if (dx, dy) == (-self.arah[0], -self.arah[1]):
            return False
        if (dx, dy) == (0, 0) or (dx, dy) == self.arah:
            return False
        self.arah = (dx, dy)
        return True

    def tabrak(self, posisi):
        x, y = posisi
        if x < 0 or x >= GRID or y < 0 or y >= GRID:
            return True
        if posisi in self.ular[:-1]:
            return True
        return False

    def makan(self):
        self.skor += 1
        self.buah = self.buat_buah()

    def langkah(self):
        if self.game_over:
            return
        kepala = self.ular[0]
        kepala_baru = (kepala[0] + self.arah[0], kepala[1] + self.arah[1])
        if self.tabrak(kepala_baru):
            self.game_over = True
            return
        makan_buah = kepala_baru == self.buah
        self.ular.insert(0, kepala_baru)
        if makan_buah:
            self.makan()
        else:
            self.ular.pop()


ARAH_PAPAN_KETIK = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def utama():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("Ular Pygame — Tahap 2")
    huruf = pygame.font.Font(None, 28)
    huruf_besar = pygame.font.Font(None, 40)
    jam = pygame.time.Clock()
    permainan = Permainan()

    maks_bingkai = int(os.environ.get("SNAKE_MAX_FRAMES", "0") or 0)
    bingkai = 0

    berjalan = True
    while berjalan:
        for kejadian in pygame.event.get():
            if kejadian.type == pygame.QUIT:
                berjalan = False
            elif kejadian.type == pygame.KEYDOWN:
                if kejadian.key == pygame.K_r and permainan.game_over:
                    permainan.mulai_ulang()
                elif kejadian.key in ARAH_PAPAN_KETIK:
                    permainan.ubah_arah(*ARAH_PAPAN_KETIK[kejadian.key])

        permainan.langkah()

        layar.fill(WARNA_LATAR)
        for x, y in permainan.ular:
            warna = WARNA_KEPALA if (x, y) == permainan.ular[0] else WARNA_ULAR
            pygame.draw.rect(layar, warna,
                             (x * UKURAN_KOTAK, y * UKURAN_KOTAK,
                              UKURAN_KOTAK - 1, UKURAN_KOTAK - 1))
        buah_x, buah_y = permainan.buah
        pygame.draw.rect(layar, WARNA_BUAH,
                         (buah_x * UKURAN_KOTAK, buah_y * UKURAN_KOTAK,
                          UKURAN_KOTAK - 1, UKURAN_KOTAK - 1))
        pygame.draw.rect(layar, WARNA_PANEL, (0, ARENA, LEBAR, TINGGI - ARENA))
        teks = huruf.render(f"Skor: {permainan.skor}", True, WARNA_TEKS)
        layar.blit(teks, (20, 500))
        if permainan.game_over:
            teks = huruf_besar.render("GAME OVER", True, WARNA_TEKS)
            layar.blit(teks, teks.get_rect(center=(LEBAR // 2, 200)))
            teks2 = huruf.render(f"Skor akhir: {permainan.skor}", True, WARNA_TEKS)
            layar.blit(teks2, teks2.get_rect(center=(LEBAR // 2, 250)))
            teks3 = huruf.render("Tekan R untuk utama lagi", True, WARNA_TEKS)
            layar.blit(teks3, teks3.get_rect(center=(LEBAR // 2, 290)))

        pygame.display.flip()
        jam.tick(10)
        bingkai += 1
        if maks_bingkai and bingkai >= maks_bingkai:
            berjalan = False

    pygame.quit()


if __name__ == "__main__":
    utama()

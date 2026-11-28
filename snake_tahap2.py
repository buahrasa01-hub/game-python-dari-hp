"""
Bikin Game Python dari HP — Pygame (TAHAP 2: ular + buah + skor)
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


class Game:
    """Logika tahap 2: ular + buah + skor."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.reset()

    def reset(self):
        tengah = GRID // 2
        self.ular = [(tengah, tengah), (tengah - 1, tengah), (tengah - 2, tengah)]
        self.arah = (1, 0)
        self.skor = 0
        self.game_over = False
        self.buah = self.buah_baru()

    def buah_baru(self):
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

    def tabrak(self, pos):
        x, y = pos
        if x < 0 or x >= GRID or y < 0 or y >= GRID:
            return True
        if pos in self.ular[:-1]:
            return True
        return False

    def makan(self):
        self.skor += 1
        self.buah = self.buah_baru()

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


ARAH_KEYBOARD = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def main():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("Ular Pygame — Tahap 2")
    font = pygame.font.Font(None, 28)
    font_besar = pygame.font.Font(None, 40)
    clock = pygame.time.Clock()
    game = Game()

    maks_frame = int(os.environ.get("SNAKE_MAX_FRAMES", "0") or 0)
    frame = 0

    jalan = True
    while jalan:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                jalan = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game.game_over:
                    game.reset()
                elif event.key in ARAH_KEYBOARD:
                    game.ubah_arah(*ARAH_KEYBOARD[event.key])

        game.langkah()

        layar.fill(WARNA_LATAR)
        for x, y in game.ular:
            warna = WARNA_KEPALA if (x, y) == game.ular[0] else WARNA_ULAR
            pygame.draw.rect(layar, warna,
                             (x * UKURAN_KOTAK, y * UKURAN_KOTAK,
                              UKURAN_KOTAK - 1, UKURAN_KOTAK - 1))
        bx, by = game.buah
        pygame.draw.rect(layar, WARNA_BUAH,
                         (bx * UKURAN_KOTAK, by * UKURAN_KOTAK,
                          UKURAN_KOTAK - 1, UKURAN_KOTAK - 1))
        pygame.draw.rect(layar, WARNA_PANEL, (0, ARENA, LEBAR, TINGGI - ARENA))
        teks = font.render(f"Skor: {game.skor}", True, WARNA_TEKS)
        layar.blit(teks, (20, 500))
        if game.game_over:
            teks = font_besar.render("GAME OVER", True, WARNA_TEKS)
            layar.blit(teks, teks.get_rect(center=(LEBAR // 2, 200)))
            teks2 = font.render(f"Skor akhir: {game.skor}", True, WARNA_TEKS)
            layar.blit(teks2, teks2.get_rect(center=(LEBAR // 2, 250)))
            teks3 = font.render("Tekan R untuk main lagi", True, WARNA_TEKS)
            layar.blit(teks3, teks3.get_rect(center=(LEBAR // 2, 290)))

        pygame.display.flip()
        clock.tick(10)
        frame += 1
        if maks_frame and frame >= maks_frame:
            jalan = False

    pygame.quit()


if __name__ == "__main__":
    main()

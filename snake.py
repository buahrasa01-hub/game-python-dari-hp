"""
Bikin Permainan Python dari HP — Pygame (versi lengkap)
Tutorial YouTube #16 — repo: buahrasa01-hub/game-python-dari-hp

Cara utama:
  - Tombol panah keyboard atau WASD untuk menggerakkan ular.
  - Atau ketuk 4 tombol panah di panel bawah (layar sentuh).
  - Makan buah merah: skor +1, ular memanjang 1 kotak, makin cepat.
  - Tabrak dinding atau badan sendiri = game over.
  - Tekan R atau ketuk tombol "Main Lagi" untuk utama lagi.

Logika game (class Permainan) sengaja dipisah dari jendela Pygame, supaya
bisa diuji tanpa membuka jendela — lihat test_snake.py.
"""

import os
import random

import pygame

# ---------------------------------------------------------------- ukuran ---
LEBAR = 480
TINGGI = 640
ARENA = 480                 # arena utama: 480x480 di atas
PANEL = 160                 # panel kontrol: 160 px di bawah
UKURAN_KOTAK = 20
GRID = ARENA // UKURAN_KOTAK   # 24 x 24 kotak

# ---------------------------------------------------------------- warna ---
WARNA_LATAR = (20, 20, 40)      # latar arena, gelap
WARNA_PANEL = (30, 30, 55)      # latar panel bawah
WARNA_ULAR = (40, 180, 80)      # badan ular, hijau
WARNA_KEPALA = (110, 230, 130)  # kepala ular, hijau lebih terang
WARNA_BUAH = (230, 60, 60)      # buah, merah
WARNA_TEKS = (255, 255, 255)    # teks, putih
WARNA_TOMBOL = (60, 60, 100)
WARNA_TOMBOL_TEPI = (150, 150, 200)

KECEPATAN_AWAL = 10
KECEPATAN_MAKS = 18


class Permainan:
    """Logika game ular — murni Python, tanpa jendela.

    Bisa diimpor dan diuji headless:
        from snake import Permainan
        g = Permainan()
        g.ubah_arah(0, -1)   # ke atas
        g.langkah()          # ular bergerak satu kotak
    """

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.mulai_ulang()

    def mulai_ulang(self):
        """Kembalikan ular ke posisi awal, skor 0."""
        tengah = GRID // 2
        self.ular = [(tengah, tengah), (tengah - 1, tengah), (tengah - 2, tengah)]
        self.arah = (1, 0)          # awal: bergerak ke kanan
        self.skor = 0
        self.kecepatan = KECEPATAN_AWAL
        self.game_over = False
        self.buah = self.buat_buah()

    def buat_buah(self):
        """Buah muncul di kotak kosong acak (tidak menimpa ular)."""
        kosong = [(x, y) for x in range(GRID) for y in range(GRID)
                  if (x, y) not in self.ular]
        return self.rng.choice(kosong)

    def ubah_arah(self, dx, dy):
        """Ganti arah; arah berlawanan langsung DITOLAK (tidak boleh putar balik)."""
        if (dx, dy) == (-self.arah[0], -self.arah[1]):
            return False
        if (dx, dy) == (0, 0) or (dx, dy) == self.arah:
            return False
        self.arah = (dx, dy)
        return True

    def tabrak(self, posisi):
        """True bila posisi menabrak dinding ATAU badan ular sendiri."""
        x, y = posisi
        if x < 0 or x >= GRID or y < 0 or y >= GRID:
            return True                      # dinding
        if posisi in self.ular[:-1]:
            return True                      # badan sendiri (ekor dikecualikan:
                                             # ekor akan bergeser maju langkah ini)
        return False

    def makan(self):
        """Dipanggil saat kepala sampai di buah: skor +1, makin cepat, buah baru."""
        self.skor += 1
        self.kecepatan = min(KECEPATAN_MAKS, KECEPATAN_AWAL + self.skor)
        self.buah = self.buat_buah()

    def langkah(self):
        """Gerakkan ular satu kotak sesuai arah. Tangani makan & tabrakan."""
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
            self.makan()          # ular memanjang 1 kotak (ekor tidak dipotong)
        else:
            self.ular.pop()       # ekor dipotong, panjang tetap


# ------------------------------------------------------- tombol sentuh ------
def tombol_panah():
    """4 tombol panah di panel bawah. Kunci: 'atas', 'bawah', 'kiri', 'kanan'."""
    return {
        "atas":  pygame.Rect(92, 488, 56, 56),
        "kiri":  pygame.Rect(28, 544, 56, 56),
        "bawah": pygame.Rect(92, 544, 56, 56),
        "kanan": pygame.Rect(156, 544, 56, 56),
    }


def tombol_main_lagi():
    """Tombol 'Main Lagi' — hanya tampil & aktif saat game over."""
    return pygame.Rect(260, 520, 170, 50)


ARAH_TOMBOL = {
    "atas": (0, -1),
    "bawah": (0, 1),
    "kiri": (-1, 0),
    "kanan": (1, 0),
}


def tangani_klik(posisi, permainan):
    """Tangani satu ketukan (MOUSEBUTTONDOWN) di posisi posisi.

    Mengembalikan 'main_lagi', 'arah', atau None.
    Dipisah jadi fungsi supaya bisa diuji dengan klik sintetis.
    """
    if permainan.game_over and tombol_main_lagi().collidepoint(posisi):
        permainan.mulai_ulang()
        return "main_lagi"
    for nama, kotak in tombol_panah().items():
        if kotak.collidepoint(posisi):
            permainan.ubah_arah(*ARAH_TOMBOL[nama])
            return "arah"
    return None


ARAH_PAPAN_KETIK = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def tangani_tombol(kode, permainan):
    """Tangani satu tombol keyboard. Mengembalikan 'restart', 'arah', atau None."""
    if kode == pygame.K_r and permainan.game_over:
        permainan.mulai_ulang()
        return "restart"
    if kode in ARAH_PAPAN_KETIK:
        permainan.ubah_arah(*ARAH_PAPAN_KETIK[kode])
        return "arah"
    return None


# ---------------------------------------------------------------- gambar ----
def gambar_tombol(layar, huruf):
    """Gambar 4 tombol panah di panel bawah."""
    panah = {"atas": "▲", "bawah": "▼", "kiri": "◀", "kanan": "▶"}
    for nama, kotak in tombol_panah().items():
        pygame.draw.rect(layar, WARNA_TOMBOL, kotak, border_radius=8)
        pygame.draw.rect(layar, WARNA_TOMBOL_TEPI, kotak, 2, border_radius=8)
        teks = huruf.render(panah[nama], True, WARNA_TEKS)
        layar.blit(teks, teks.get_rect(center=kotak.center))


def utama():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("Ular Pygame — Bikin Permainan Python dari HP")
    huruf = pygame.font.Font(None, 28)
    huruf_besar = pygame.font.Font(None, 40)
    jam = pygame.time.Clock()
    permainan = Permainan()

    # Dipakai pengujian headless: SNAKE_MAX_FRAMES=30 -> berhenti setelah
    # 30 bingkai. Tanpa variabel ini game berjalan sampai jendela ditutup.
    maks_bingkai = int(os.environ.get("SNAKE_MAX_FRAMES", "0") or 0)
    bingkai = 0

    berjalan = True
    while berjalan:
        for kejadian in pygame.event.get():
            if kejadian.type == pygame.QUIT:
                berjalan = False
            elif kejadian.type == pygame.KEYDOWN:
                tangani_tombol(kejadian.key, permainan)
            elif kejadian.type == pygame.MOUSEBUTTONDOWN:
                tangani_klik(kejadian.pos, permainan)

        permainan.langkah()

        # --- gambar ---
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

        # panel bawah
        pygame.draw.rect(layar, WARNA_PANEL, (0, ARENA, LEBAR, PANEL))
        skor_teks = huruf.render(f"Skor: {permainan.skor}", True, WARNA_TEKS)
        layar.blit(skor_teks, (280, 490))
        gambar_tombol(layar, huruf)

        if permainan.game_over:
            teks = huruf_besar.render("GAME OVER", True, WARNA_TEKS)
            layar.blit(teks, teks.get_rect(center=(LEBAR // 2, 200)))
            teks2 = huruf.render(f"Skor akhir: {permainan.skor}", True, WARNA_TEKS)
            layar.blit(teks2, teks2.get_rect(center=(LEBAR // 2, 250)))
            teks3 = huruf.render("Tekan R atau ketuk Main Lagi", True, WARNA_TEKS)
            layar.blit(teks3, teks3.get_rect(center=(LEBAR // 2, 290)))
            tombol = tombol_main_lagi()
            pygame.draw.rect(layar, WARNA_TOMBOL, tombol, border_radius=8)
            pygame.draw.rect(layar, WARNA_TOMBOL_TEPI, tombol, 2, border_radius=8)
            teks4 = huruf.render("Main Lagi", True, WARNA_TEKS)
            layar.blit(teks4, teks4.get_rect(center=tombol.center))

        pygame.display.flip()
        jam.tick(permainan.kecepatan)
        bingkai += 1
        if maks_bingkai and bingkai >= maks_bingkai:
            berjalan = False

    pygame.quit()


if __name__ == "__main__":
    utama()

import customtkinter as ctk

from ui import theme as t
from ui.alternatif import AlternatifPage
from ui.dashboard import DashboardPage
from ui.dummy import DummyPage
from ui.konversi import KonversiPage
from ui.kriteria import KriteriaPage
from ui.laporan import LaporanPage
from ui.perhitungan import PerhitunganPage
from ui.ranking import RankingPage

MENU = [
    ("dashboard", "▦   Dashboard", DashboardPage),
    ("kriteria", "☰   Data Kriteria", KriteriaPage),
    ("konversi", "⇄   Konversi Skor", KonversiPage),
    ("alternatif", "▤   Data Alternatif", AlternatifPage),
    ("dummy", "✚   Data Dummy", DummyPage),
    ("perhitungan", "∑   Perhitungan SAW", PerhitunganPage),
    ("ranking", "★   Hasil Ranking", RankingPage),
    ("laporan", "⎙   Laporan", LaporanPage),
]


class MainWindow(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=t.BG, corner_radius=0)
        self.app = app
        self.store = app.store
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, fg_color=t.NAVY, corner_radius=0, width=240)
        side.grid(row=0, column=0, sticky="nsw")
        side.grid_propagate(False)
        side.pack_propagate(False)
        ctk.CTkLabel(side, text="SIPBANSOS", font=t.f(24, "bold"), text_color=t.PUTIH).pack(anchor="w", padx=22, pady=(24, 0))
        ctk.CTkLabel(side, text="SPK Penerima Bantuan Sosial", font=t.f(12), text_color=t.BIRU_MUDA).pack(anchor="w", padx=22)
        ctk.CTkFrame(side, height=1, fg_color=t.NAVY_HOVER).pack(fill="x", padx=18, pady=16)

        self.tombol_menu = {}
        for key, teks, _ in MENU:
            b = ctk.CTkButton(side, text=teks, anchor="w", height=40, corner_radius=8, font=t.f(14),
                              fg_color="transparent", hover_color=t.NAVY_HOVER, text_color=t.PUTIH,
                              command=lambda k=key: self.tampil(k))
            b.pack(fill="x", padx=12, pady=2)
            self.tombol_menu[key] = b

        bawah = ctk.CTkFrame(side, fg_color=t.NAVY_GELAP, corner_radius=10)
        bawah.pack(side="bottom", fill="x", padx=12, pady=16)
        ctk.CTkLabel(bawah, text="Login sebagai", font=t.f(11), text_color=t.BIRU_MUDA).pack(anchor="w", padx=14, pady=(10, 0))
        ctk.CTkLabel(bawah, text=app.user.get("nama", app.user["username"]), font=t.f(14, "bold"),
                     text_color=t.PUTIH).pack(anchor="w", padx=14)
        ctk.CTkButton(bawah, text="⎋  Logout", height=34, corner_radius=8, font=t.f(13, "bold"),
                      fg_color=t.MERAH, hover_color="#A93226", command=app.logout).pack(fill="x", padx=14, pady=12)

        self.konten = ctk.CTkFrame(self, fg_color=t.BG, corner_radius=0)
        self.konten.grid(row=0, column=1, sticky="nsew")
        self.konten.grid_rowconfigure(0, weight=1)
        self.konten.grid_columnconfigure(0, weight=1)
        self.pages = {}
        self.aktif = None
        self.tampil("dashboard")

    def tampil(self, key):
        if self.aktif == key:
            self.pages[key].refresh()
            return
        if self.aktif and not self.pages[self.aktif].boleh_pindah():
            return
        if key not in self.pages:
            cls = next(c for k, _, c in MENU if k == key)
            self.pages[key] = cls(self.konten, self.app)
            self.pages[key].grid(row=0, column=0, sticky="nsew")
        for k, b in self.tombol_menu.items():
            b.configure(fg_color=t.AKSEN if k == key else "transparent")
        self.aktif = key
        page = self.pages[key]
        page.refresh()
        page.tkraise()

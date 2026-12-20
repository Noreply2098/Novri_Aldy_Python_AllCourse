"""Dashboard: kartu statistik, grafik, dan UMKM terbaru (semua dari database)."""
import customtkinter as ctk

from components.base_page import BasePage
from components.charts import bar_chart, category_colors
from components.theme import font
from components.widgets import Card, ChartPanel, DataTable, StatCard, confirm, make_button, notify, show_error, show_info
from config import COLORS, WILAYAH_NAMA
from database.db import DataError
from modules import demo_data


class DashboardPage(BasePage):
    title = "Dashboard"

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=3)
        self.grid_rowconfigure(3, weight=2)

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        head.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(head, text=f"Ringkasan UMKM - {WILAYAH_NAMA}", font=font(15, "bold"),
                     text_color=COLORS["text"], anchor="w").grid(row=0, column=0, sticky="w")
        self.demo_lbl = ctk.CTkLabel(head, text="", font=font(12, "bold"), text_color=COLORS["warning"], anchor="w")
        self.demo_lbl.grid(row=1, column=0, sticky="w")
        if ctx.is_admin:
            box = ctk.CTkFrame(head, fg_color="transparent")
            box.grid(row=0, column=1, rowspan=2, sticky="e")
            make_button(box, "Muat Data Demo", self._load_demo, kind="neutral", width=130).pack(side="left", padx=4)
            make_button(box, "Hapus Data Demo", self._delete_demo, kind="neutral", width=140).pack(side="left")

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="cards")
        self.c_umkm = StatCard(cards, "Total UMKM", "☰", COLORS["secondary"])
        self.c_kat = StatCard(cards, "Total Kategori Usaha", "⚑", COLORS["accent"])
        self.c_wil = StatCard(cards, "Total Wilayah (Kecamatan)", "▤", COLORS["primary"])
        self.c_map = StatCard(cards, "UMKM Berkoordinat", "◉", "#7C3AED")
        for i, c in enumerate((self.c_umkm, self.c_kat, self.c_wil, self.c_map)):
            c.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0 if i == 3 else 6))

        charts = ctk.CTkFrame(self, fg_color="transparent")
        charts.grid(row=2, column=0, sticky="nsew", pady=(0, 12))
        charts.grid_rowconfigure(0, weight=1)
        charts.grid_columnconfigure((0, 1), weight=1, uniform="charts")
        self.ch_kat = ChartPanel(charts, "UMKM berdasarkan Kategori")
        self.ch_kat.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.ch_kec = ChartPanel(charts, "UMKM berdasarkan Kecamatan")
        self.ch_kec.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        latest = Card(self)
        latest.grid(row=3, column=0, sticky="nsew")
        latest.grid_columnconfigure(0, weight=1)
        latest.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(latest, text="UMKM Terbaru", font=font(14, "bold"), text_color=COLORS["primary"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))
        self.table = DataTable(latest, [("kode", "Kode", 90, "center"), ("nama", "Nama Usaha", 230, "w"),
                                        ("kategori", "Kategori", 110, "w"), ("kecamatan", "Kecamatan", 120, "w"),
                                        ("pemilik", "Pemilik", 140, "w"), ("dibuat", "Ditambahkan", 140, "center")],
                               height=5)
        self.table.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

    def refresh(self):
        try:
            t = self.ctx.stats.totals()
            kat, kec, latest = self.ctx.stats.by_kategori(), self.ctx.stats.by_kecamatan(), self.ctx.stats.latest(8)
            demo = self.ctx.umkm.count_demo()
        except DataError as exc:
            show_error(str(exc))
            return
        self.c_umkm.set(t["total_umkm"], f"{demo} berupa data demo" if demo else "terdaftar di database")
        self.c_kat.set(t["total_kategori"], "kategori usaha")
        self.c_wil.set(t["total_kecamatan"], f"{t['total_kelurahan']} kelurahan/desa terdaftar")
        self.c_map.set(t["total_berkoordinat"], f"{t['total_umkm'] - t['total_berkoordinat']} belum punya koordinat")
        self.demo_lbl.configure(text=f"⚠ Terdapat {demo} baris DATA DEMO (bukan data nyata)." if demo else "")
        self.ch_kat.set_figure(bar_chart([r["nama"] for r in kat], [r["jumlah"] for r in kat],
                                         category_colors([r["warna"] for r in kat])))
        self.ch_kec.set_figure(bar_chart([r["nama"] for r in kec], [r["jumlah"] for r in kec],
                                         COLORS["secondary"], horizontal=True))
        self.table.set_rows([(r["kode"], r["nama_usaha"], r["kategori"], r["kecamatan"], r["nama_pemilik"],
                              (r["created_at"] or "")[:16]) for r in latest], ids=[r["id"] for r in latest])

    def _load_demo(self):
        if not confirm("Muat Data Demo", "Tambahkan beberapa UMKM contoh berlabel DATA DEMO?\n"
                       "Data ini bukan data nyata dan dapat dihapus kapan saja."):
            return
        try:
            n = demo_data.load_demo(self.ctx)
        except DataError as exc:
            show_info(str(exc), "Data Demo")
            return
        notify(self, f"{n} data demo ditambahkan.")
        self.refresh()

    def _delete_demo(self):
        n = self.ctx.umkm.count_demo()
        if n == 0:
            show_info("Tidak ada data demo di database.", "Data Demo")
            return
        if not confirm("Hapus Data Demo", f"Hapus {n} data demo? Data UMKM nyata tidak terpengaruh."):
            return
        try:
            self.ctx.umkm.delete_demo()
        except DataError as exc:
            show_error(str(exc))
            return
        notify(self, f"{n} data demo dihapus.")
        self.refresh()

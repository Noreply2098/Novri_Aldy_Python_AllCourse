"""Statistik & Laporan: rekap, grafik, ekspor Excel/PDF, dan cetak."""
import logging
from tkinter import filedialog

import customtkinter as ctk

from components.base_page import BasePage
from components.charts import bar_chart, category_colors
from components.theme import font
from components.widgets import Card, ChartPanel, DataTable, confirm, make_button, notify, show_error, show_info
from config import COLORS, EXPORT_DIR
from database.db import DataError
from modules import report_service as rs

log = logging.getLogger(__name__)
ALL_KAT = "Semua Kategori"
ALL_KEC = "Semua Kecamatan"


class LaporanPage(BasePage):
    title = "Statistik & Laporan"

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._rows, self._rekap_kat, self._rekap_kec = [], [], []
        self._kat_ids: dict[str, int] = {}
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=2)
        self.grid_rowconfigure(2, weight=3)

        bar = Card(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=12)
        self.kat_combo = ctk.CTkComboBox(inner, values=[ALL_KAT], state="readonly", width=170, height=34,
                                         command=lambda _v: self._load())
        self.kat_combo.pack(side="left", padx=(0, 6))
        self.kec_combo = ctk.CTkComboBox(inner, values=[ALL_KEC], state="readonly", width=170, height=34,
                                         command=lambda _v: self._load())
        self.kec_combo.pack(side="left", padx=6)
        self.total_lbl = ctk.CTkLabel(inner, text="", font=font(13, "bold"), text_color=COLORS["primary"])
        self.total_lbl.pack(side="left", padx=14)
        make_button(inner, "🖨  Cetak", self._print, kind="navy", width=90).pack(side="right", padx=(6, 0))
        make_button(inner, "PDF", self._export_pdf, kind="danger", width=70).pack(side="right", padx=6)
        make_button(inner, "Excel", self._export_excel, kind="accent", width=80).pack(side="right", padx=6)
        make_button(inner, "📁 Folder Ekspor", self._open_folder, kind="neutral", width=130).pack(side="right", padx=6)

        tables = ctk.CTkFrame(self, fg_color="transparent")
        tables.grid(row=1, column=0, sticky="nsew", pady=(0, 12))
        tables.grid_rowconfigure(0, weight=1)
        tables.grid_columnconfigure((0, 1), weight=1, uniform="t")
        self.t_kat = self._rekap_card(tables, 0, "Rekap berdasarkan Kategori", "Kategori")
        self.t_kec = self._rekap_card(tables, 1, "Rekap berdasarkan Kecamatan", "Kecamatan")

        charts = ctk.CTkFrame(self, fg_color="transparent")
        charts.grid(row=2, column=0, sticky="nsew")
        charts.grid_rowconfigure(0, weight=1)
        charts.grid_columnconfigure((0, 1), weight=1, uniform="c")
        self.ch_kat = ChartPanel(charts, "Grafik Kategori")
        self.ch_kat.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.ch_kec = ChartPanel(charts, "Grafik Kecamatan")
        self.ch_kec.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    def _rekap_card(self, parent, col, title, first_col):
        card = Card(parent)
        card.grid(row=0, column=col, sticky="nsew", padx=(0, 6) if col == 0 else (6, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(card, text=title, font=font(14, "bold"), text_color=COLORS["primary"], anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 2))
        table = DataTable(card, [("nama", first_col, 200, "w"), ("jumlah", "Jumlah", 80, "center"),
                                 ("persen", "Persentase", 90, "center")], height=5)
        table.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        return table

    # ---------------------------------------------------------------
    def refresh(self):
        self._kat_ids = {k["nama"]: k["id"] for k in self.ctx.kategori.all()}
        kec_list = self.ctx.wilayah.kecamatan_list()
        cur_kat, cur_kec = self.kat_combo.get(), self.kec_combo.get()
        self.kat_combo.configure(values=[ALL_KAT] + list(self._kat_ids))
        self.kec_combo.configure(values=[ALL_KEC] + kec_list)
        self.kat_combo.set(cur_kat if cur_kat in self._kat_ids else ALL_KAT)
        self.kec_combo.set(cur_kec if cur_kec in kec_list else ALL_KEC)
        self._load()

    def _filters(self):
        kat, kec = self.kat_combo.get(), self.kec_combo.get()
        return (kat if kat != ALL_KAT else None), (kec if kec != ALL_KEC else None)

    def _load(self):
        kat, kec = self._filters()
        try:
            self._rows = self.ctx.umkm.search("", self._kat_ids.get(kat) if kat else None, kec)
            kategori_rows = self.ctx.kategori.all()
            kec_all = self.ctx.wilayah.kecamatan_list()
        except DataError as exc:
            show_error(str(exc))
            return
        warna = {k["nama"]: k["warna"] for k in kategori_rows}
        self._rekap_kat = rs.compute_rekap(self._rows, [k["nama"] for k in kategori_rows], "kategori")
        self._rekap_kec = rs.compute_rekap(self._rows, kec_all, "kecamatan")
        for table, data in ((self.t_kat, self._rekap_kat), (self.t_kec, self._rekap_kec)):
            table.set_rows([(n, j, f"{p:.1f}%") for n, j, p in data])
        self.total_lbl.configure(text=f"Total: {len(self._rows)} UMKM")
        self.ch_kat.set_figure(bar_chart([n for n, _, _ in self._rekap_kat], [j for _, j, _ in self._rekap_kat],
                                         category_colors([warna.get(n, "") for n, _, _ in self._rekap_kat])))
        self.ch_kec.set_figure(bar_chart([n for n, _, _ in self._rekap_kec], [j for _, j, _ in self._rekap_kec],
                                         COLORS["secondary"], horizontal=True))

    # ---------------------------------------------------------------
    def _guard(self) -> bool:
        if not self._rows:
            show_info("Tidak ada data UMKM untuk dilaporkan pada filter ini.", "Laporan")
            return False
        return True

    def _user_name(self):
        u = self.ctx.user
        return u.get("nama_lengkap") or u["username"]

    def _kategori_warna(self):
        return {k["nama"]: k["warna"] for k in self.ctx.kategori.all()}

    def _ask_path(self, ext, label):
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        return filedialog.asksaveasfilename(
            parent=self, title=f"Simpan Laporan {label}", initialdir=str(EXPORT_DIR),
            initialfile=rs.default_filename(ext), defaultextension=f".{ext}",
            filetypes=[(label, f"*.{ext}")])

    def _run_export(self, builder, path, label):
        try:
            builder(path)
        except PermissionError:
            show_error("File tidak dapat ditulis. Tutup file tersebut bila sedang dibuka di aplikasi lain, "
                       "atau pilih lokasi/nama berbeda.", f"Ekspor {label} gagal")
            return
        except Exception as exc:  # noqa: BLE001
            log.exception("Ekspor %s gagal", label)
            show_error(f"Terjadi kesalahan saat membuat file {label}:\n{exc}", f"Ekspor {label} gagal")
            return
        notify(self, f"Laporan {label} berhasil dibuat.")
        if confirm("Ekspor Berhasil", f"Disimpan di:\n{path}\n\nBuka file sekarang?"):
            try:
                rs.open_file(path)
            except OSError as exc:
                show_error(f"File tersimpan, tetapi tidak dapat dibuka otomatis:\n{exc}")

    def _export_excel(self):
        if not self._guard():
            return
        path = self._ask_path("xlsx", "Excel")
        if path:
            desc = rs.filter_description(*self._filters())
            self._run_export(lambda p: rs.export_excel(p, self._rows, self._rekap_kat, self._rekap_kec, desc,
                                                       self._user_name()), path, "Excel")

    def _export_pdf(self):
        if not self._guard():
            return
        path = self._ask_path("pdf", "PDF")
        if path:
            self._run_export(self._build_pdf, path, "PDF")

    def _build_pdf(self, path):
        desc = rs.filter_description(*self._filters())
        return rs.export_pdf(path, self._rows, self._rekap_kat, self._rekap_kec, desc, self._user_name(),
                             self._kategori_warna())

    def _print(self):
        if not self._guard():
            return
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = EXPORT_DIR / rs.default_filename("pdf").replace("Laporan_UMKM", "Cetak_Laporan_UMKM")
        try:
            self._build_pdf(path)
            sent = rs.print_file(path)
        except Exception as exc:  # noqa: BLE001
            log.exception("Cetak gagal")
            show_error(f"Laporan tidak dapat dicetak:\n{exc}", "Cetak gagal")
            return
        if sent:
            notify(self, "Laporan dikirim ke printer.", "info")
        else:
            show_info("Aplikasi PDF bawaan tidak mendukung perintah cetak langsung.\n"
                      "Laporan dibuka di penampil PDF; tekan Ctrl+P untuk mencetak.", "Cetak Laporan")

    def _open_folder(self):
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        try:
            rs.open_file(EXPORT_DIR)
        except OSError as exc:
            show_error(f"Folder tidak dapat dibuka:\n{exc}")

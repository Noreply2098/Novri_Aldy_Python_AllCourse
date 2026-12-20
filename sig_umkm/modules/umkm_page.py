"""Halaman Manajemen Data UMKM (CRUD, pencarian, filter)."""
import customtkinter as ctk

from components.base_page import BasePage
from components.theme import font
from components.widgets import Card, DataTable, confirm, make_button, notify, show_error, show_info
from config import COLORS
from database.db import DataError
from modules.umkm_dialogs import UmkmDetailDialog, open_umkm_form

ALL_KAT = "Semua Kategori"
ALL_KEC = "Semua Kecamatan"


class UmkmPage(BasePage):
    title = "Manajemen Data UMKM"
    COLUMNS = [
        ("kode", "Kode", 90, "center"), ("nama", "Nama Usaha", 210, "w"), ("pemilik", "Pemilik", 140, "w"),
        ("kategori", "Kategori", 100, "w"), ("kecamatan", "Kecamatan", 110, "w"), ("kelurahan", "Kelurahan", 110, "w"),
        ("telepon", "Telepon", 110, "w"), ("tahun", "Tahun", 60, "center"), ("koordinat", "Koordinat", 80, "center"),
    ]

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._after_id = None
        self._kat_ids: dict[str, int] = {}
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        bar = Card(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        bar.grid_columnconfigure(0, weight=1)
        filt = ctk.CTkFrame(bar, fg_color="transparent")
        filt.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
        filt.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(filt, placeholder_text="🔎  Cari nama usaha...", height=34)
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda _e: self._debounce())
        self.kat_combo = ctk.CTkComboBox(filt, values=[ALL_KAT], state="readonly", width=170, height=34,
                                         command=lambda _v: self.load())
        self.kat_combo.grid(row=0, column=1, padx=4)
        self.kec_combo = ctk.CTkComboBox(filt, values=[ALL_KEC], state="readonly", width=170, height=34,
                                         command=lambda _v: self.load())
        self.kec_combo.grid(row=0, column=2, padx=4)
        make_button(filt, "Reset", self._reset, kind="neutral", width=70).grid(row=0, column=3, padx=(4, 0))

        actions = ctk.CTkFrame(bar, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="w", padx=14, pady=(2, 12))
        make_button(actions, "＋  Tambah UMKM", self._add, width=140).pack(side="left", padx=(0, 6))
        make_button(actions, "✎  Edit", self._edit, kind="navy", width=80).pack(side="left", padx=6)
        make_button(actions, "🗑  Hapus", self._delete, kind="danger", width=90).pack(side="left", padx=6)
        make_button(actions, "👁  Detail", self._detail, kind="accent", width=90).pack(side="left", padx=6)

        card = Card(self)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)
        self.table = DataTable(card, self.COLUMNS, on_double_click=self._detail)
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 4))
        self.count_lbl = ctk.CTkLabel(card, text="", font=font(12), text_color=COLORS["muted"], anchor="w")
        self.count_lbl.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

    # ---------------------------------------------------------------
    def refresh(self):
        self._kat_ids = {k["nama"]: k["id"] for k in self.ctx.kategori.all()}
        cur_kat, cur_kec = self.kat_combo.get(), self.kec_combo.get()
        kec_list = self.ctx.wilayah.kecamatan_list()
        self.kat_combo.configure(values=[ALL_KAT] + list(self._kat_ids))
        self.kec_combo.configure(values=[ALL_KEC] + kec_list)
        self.kat_combo.set(cur_kat if cur_kat in self._kat_ids else ALL_KAT)
        self.kec_combo.set(cur_kec if cur_kec in kec_list else ALL_KEC)
        self.load()

    def _debounce(self):
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after(250, self.load)

    def _reset(self):
        self.search_entry.delete(0, "end")
        self.kat_combo.set(ALL_KAT)
        self.kec_combo.set(ALL_KEC)
        self.load()

    def load(self):
        self._after_id = None
        kat = self.kat_combo.get()
        kec = self.kec_combo.get()
        try:
            rows = self.ctx.umkm.search(
                self.search_entry.get(),
                self._kat_ids.get(kat) if kat != ALL_KAT else None,
                kec if kec != ALL_KEC else None,
            )
        except DataError as exc:
            show_error(str(exc))
            return
        self.table.set_rows(
            [(r["kode"], r["nama_usaha"], r["nama_pemilik"], r["kategori"], r["kecamatan"], r["kelurahan"] or "-",
              r["nomor_telepon"] or "-", r["tahun_berdiri"] or "-",
              "✔" if r["latitude"] is not None else "-") for r in rows],
            ids=[r["id"] for r in rows],
        )
        self.count_lbl.configure(text=f"Menampilkan {len(rows)} data UMKM")

    # ---------------------------------------------------------------
    def _selected(self):
        umkm_id = self.table.selected_id()
        if umkm_id is None:
            show_info("Pilih satu UMKM pada tabel terlebih dahulu.", "Pilih Data")
            return None
        row = self.ctx.umkm.get(umkm_id)
        if row is None:
            show_error("Data tidak ditemukan (mungkin sudah dihapus).")
            self.load()
        return row

    def _add(self):
        open_umkm_form(self, self.ctx, None, self.load)

    def _edit(self):
        row = self._selected()
        if row:
            open_umkm_form(self, self.ctx, row, self.load)

    def _detail(self):
        row = self._selected()
        if row:
            UmkmDetailDialog(self, self.ctx, row)

    def _delete(self):
        row = self._selected()
        if not row:
            return
        if not confirm("Konfirmasi Hapus", f"Hapus UMKM \"{row['nama_usaha']}\"?\n\nTindakan ini tidak dapat dibatalkan."):
            return
        try:
            self.ctx.umkm.delete(row["id"])
        except DataError as exc:
            show_error(str(exc))
            return
        notify(self, "Data UMKM berhasil dihapus.")
        self.load()

"""Halaman Manajemen Kategori Usaha (CRUD; ubah data hanya untuk administrator)."""
import tkinter as tk

import customtkinter as ctk

from components.base_page import BasePage
from components.theme import font
from components.widgets import Card, DataTable, confirm, make_button, notify, show_error, show_info
from config import COLORS, MARKER_COLORS
from database.db import DataError


class KategoriDialog(ctk.CTkToplevel):
    def __init__(self, master, ctx, row=None, on_saved=None):
        super().__init__(master)
        self.ctx, self.row, self.on_saved = ctx, row, on_saved
        self.title("Edit Kategori" if row else "Tambah Kategori")
        self.geometry("380x330")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())
        ctk.CTkLabel(self, text="Edit Kategori" if row else "Tambah Kategori", font=font(17, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", padx=28, pady=(22, 8))
        ctk.CTkLabel(self, text="Nama Kategori *", font=font(12, "bold"), anchor="w").pack(fill="x", padx=28, pady=(6, 0))
        self.e_nama = ctk.CTkEntry(self, height=36)
        self.e_nama.pack(fill="x", padx=28)
        ctk.CTkLabel(self, text="Warna Marker pada Peta", font=font(12, "bold"), anchor="w").pack(fill="x", padx=28, pady=(12, 0))
        self.c_warna = ctk.CTkComboBox(self, values=list(MARKER_COLORS), state="readonly", height=36,
                                       command=self._preview)
        self.c_warna.pack(fill="x", padx=28)
        self.swatch = ctk.CTkLabel(self, text="  Contoh warna marker  ", corner_radius=6, text_color="#FFFFFF", font=font(12))
        self.swatch.pack(anchor="w", padx=28, pady=10)
        if row:
            self.e_nama.insert(0, row["nama"])
            self.c_warna.set(row["warna"] if row["warna"] in MARKER_COLORS else "blue")
        else:
            self.c_warna.set("blue")
        self._preview(self.c_warna.get())
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(anchor="e", padx=28, pady=8)
        make_button(bar, "Batal", self.destroy, kind="neutral", width=90).pack(side="left", padx=6)
        make_button(bar, "Simpan", self._save, width=110).pack(side="left")
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.e_nama.focus_set()
        except tk.TclError:
            pass

    def _preview(self, value):
        self.swatch.configure(fg_color=MARKER_COLORS.get(value, "#2563EB"))

    def _save(self):
        nama, warna = self.e_nama.get().strip(), self.c_warna.get()
        if len(nama) < 2 or len(nama) > 40:
            show_error("Nama kategori wajib diisi (2-40 karakter).", "Validasi", self)
            return
        try:
            if self.row:
                self.ctx.kategori.update(self.row["id"], nama, warna)
            else:
                self.ctx.kategori.add(nama, warna)
        except DataError as exc:
            show_error(str(exc), "Gagal menyimpan", self)
            return
        notify(self, "Kategori berhasil disimpan.")
        self.destroy()
        if self.on_saved:
            self.on_saved()


class KategoriPage(BasePage):
    title = "Manajemen Kategori Usaha"

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        bar = Card(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=12)
        self.buttons = [
            make_button(inner, "＋  Tambah Kategori", self._add, width=160),
            make_button(inner, "✎  Edit", self._edit, kind="navy", width=80),
            make_button(inner, "🗑  Hapus", self._delete, kind="danger", width=90),
        ]
        for b in self.buttons:
            b.pack(side="left", padx=(0, 8))
        note = "Kategori baru langsung tersedia pada form UMKM dan peta." if ctx.is_admin else \
            "Hanya administrator yang dapat menambah, mengubah, atau menghapus kategori."
        ctk.CTkLabel(inner, text=note, font=font(12), text_color=COLORS["muted"]).pack(side="left", padx=10)
        if not ctx.is_admin:
            for b in self.buttons:
                b.configure(state="disabled")

        card = Card(self)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)
        self.table = DataTable(card, [("nama", "Nama Kategori", 280, "w"), ("warna", "Warna Marker", 160, "w"),
                                      ("jumlah", "Jumlah UMKM", 120, "center")])
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        for name, hexc in MARKER_COLORS.items():
            self.table.tree.tag_configure(f"c_{name}", foreground=hexc)

    def refresh(self):
        rows = self.ctx.kategori.all()
        self.table.set_rows([(r["nama"], f"● {r['warna']}", r["jumlah"]) for r in rows],
                            ids=[r["id"] for r in rows], tag_for=lambda i: f"c_{rows[i]['warna']}")

    def _selected(self):
        kid = self.table.selected_id()
        if kid is None:
            show_info("Pilih satu kategori pada tabel terlebih dahulu.", "Pilih Data")
            return None
        return next((r for r in self.ctx.kategori.all() if r["id"] == kid), None)

    def _add(self):
        KategoriDialog(self, self.ctx, None, self.refresh)

    def _edit(self):
        row = self._selected()
        if row:
            KategoriDialog(self, self.ctx, row, self.refresh)

    def _delete(self):
        row = self._selected()
        if not row:
            return
        if row["jumlah"]:
            show_error(f"Kategori \"{row['nama']}\" masih dipakai oleh {row['jumlah']} UMKM.\n"
                       "Pindahkan UMKM tersebut ke kategori lain terlebih dahulu.", "Tidak dapat dihapus")
            return
        if not confirm("Konfirmasi Hapus", f"Hapus kategori \"{row['nama']}\"?"):
            return
        try:
            self.ctx.kategori.delete(row["id"])
        except DataError as exc:
            show_error(str(exc))
            return
        notify(self, "Kategori berhasil dihapus.")
        self.refresh()

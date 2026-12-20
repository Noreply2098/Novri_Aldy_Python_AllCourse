"""Halaman Manajemen Wilayah (kecamatan & kelurahan)."""
import tkinter as tk

import customtkinter as ctk

from components.base_page import BasePage
from components.theme import font
from components.widgets import Card, DataTable, confirm, make_button, notify, show_error, show_info
from config import COLORS
from database.db import DataError


class WilayahDialog(ctk.CTkToplevel):
    def __init__(self, master, ctx, row=None, on_saved=None):
        super().__init__(master)
        self.ctx, self.row, self.on_saved = ctx, row, on_saved
        self.title("Edit Wilayah" if row else "Tambah Wilayah")
        self.geometry("400x330")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())
        ctk.CTkLabel(self, text="Edit Wilayah" if row else "Tambah Wilayah", font=font(17, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", padx=28, pady=(22, 8))
        ctk.CTkLabel(self, text="Kecamatan *", font=font(12, "bold"), anchor="w").pack(fill="x", padx=28, pady=(6, 0))
        self.c_kec = ctk.CTkComboBox(self, values=ctx.wilayah.kecamatan_list() or [""], height=36)
        self.c_kec.pack(fill="x", padx=28)
        self.c_kec.set("")
        ctk.CTkLabel(self, text="Kelurahan / Desa", font=font(12, "bold"), anchor="w").pack(fill="x", padx=28, pady=(12, 0))
        self.e_kel = ctk.CTkEntry(self, height=36, placeholder_text="Kosongkan bila hanya tingkat kecamatan")
        self.e_kel.pack(fill="x", padx=28)
        ctk.CTkLabel(self, text="Pilih kecamatan yang sudah ada, atau ketik nama kecamatan baru.",
                     font=font(11), text_color=COLORS["muted"], wraplength=340, justify="left").pack(anchor="w", padx=28, pady=8)
        if row:
            self.c_kec.set(row["kecamatan"])
            self.e_kel.insert(0, row["kelurahan"] or "")
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(anchor="e", padx=28, pady=8)
        make_button(bar, "Batal", self.destroy, kind="neutral", width=90).pack(side="left", padx=6)
        make_button(bar, "Simpan", self._save, width=110).pack(side="left")
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.e_kel.focus_set()
        except tk.TclError:
            pass

    def _save(self):
        kec, kel = self.c_kec.get().strip(), self.e_kel.get().strip()
        if len(kec) < 3 or len(kec) > 60 or len(kel) > 60:
            show_error("Kecamatan wajib diisi (3-60 karakter); kelurahan maksimal 60 karakter.", "Validasi", self)
            return
        try:
            if self.row:
                self.ctx.wilayah.update(self.row["id"], kec, kel)
            else:
                self.ctx.wilayah.add(kec, kel)
        except DataError as exc:
            show_error(str(exc), "Gagal menyimpan", self)
            return
        notify(self, "Data wilayah berhasil disimpan.")
        self.destroy()
        if self.on_saved:
            self.on_saved()


class WilayahPage(BasePage):
    title = "Manajemen Wilayah"

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._rows = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        bar = Card(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=12)
        self.buttons = [
            make_button(inner, "＋  Tambah Wilayah", self._add, width=160),
            make_button(inner, "✎  Edit", self._edit, kind="navy", width=80),
            make_button(inner, "🗑  Hapus", self._delete, kind="danger", width=90),
        ]
        for b in self.buttons:
            b.pack(side="left", padx=(0, 8))
        if not ctx.is_admin:
            for b in self.buttons:
                b.configure(state="disabled")
            ctk.CTkLabel(inner, text="Hanya administrator yang dapat mengubah data wilayah.", font=font(12),
                         text_color=COLORS["muted"]).pack(side="left", padx=10)
        self.search_entry = ctk.CTkEntry(inner, placeholder_text="🔎  Cari wilayah...", width=220, height=34)
        self.search_entry.pack(side="right")
        self.search_entry.bind("<KeyRelease>", lambda _e: self._render())

        card = Card(self)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)
        self.table = DataTable(card, [("kecamatan", "Kecamatan", 220, "w"), ("kelurahan", "Kelurahan / Desa", 240, "w"),
                                      ("jumlah", "Jumlah UMKM", 120, "center")])
        self.table.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 4))
        self.count_lbl = ctk.CTkLabel(card, text="", font=font(12), text_color=COLORS["muted"], anchor="w")
        self.count_lbl.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 10))

    def refresh(self):
        self._rows = self.ctx.wilayah.all()
        self._render()

    def _render(self):
        key = self.search_entry.get().strip().lower()
        rows = [r for r in self._rows if key in r["kecamatan"].lower() or key in (r["kelurahan"] or "").lower()]
        self.table.set_rows([(r["kecamatan"], r["kelurahan"] or "-", r["jumlah"]) for r in rows],
                            ids=[r["id"] for r in rows])
        self.count_lbl.configure(text=f"{len(rows)} data wilayah")

    def _selected(self):
        wid = self.table.selected_id()
        if wid is None:
            show_info("Pilih satu wilayah pada tabel terlebih dahulu.", "Pilih Data")
            return None
        return next((r for r in self._rows if r["id"] == wid), None)

    def _add(self):
        WilayahDialog(self, self.ctx, None, self.refresh)

    def _edit(self):
        row = self._selected()
        if row:
            WilayahDialog(self, self.ctx, row, self.refresh)

    def _delete(self):
        row = self._selected()
        if not row:
            return
        if row["jumlah"]:
            show_error(f"Wilayah ini masih dipakai oleh {row['jumlah']} UMKM sehingga tidak dapat dihapus.",
                       "Tidak dapat dihapus")
            return
        nama = row["kecamatan"] + (f" / {row['kelurahan']}" if row["kelurahan"] else "")
        if not confirm("Konfirmasi Hapus", f"Hapus wilayah \"{nama}\"?"):
            return
        try:
            self.ctx.wilayah.delete(row["id"])
        except DataError as exc:
            show_error(str(exc))
            return
        notify(self, "Wilayah berhasil dihapus.")
        self.refresh()

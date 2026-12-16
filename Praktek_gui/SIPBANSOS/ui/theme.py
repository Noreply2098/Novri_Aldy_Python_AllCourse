"""Warna, font, dan komponen UI yang dipakai bersama oleh semua halaman."""
import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

NAVY = "#1F3A68"
NAVY_GELAP = "#16294A"
NAVY_HOVER = "#2B4C82"
BIRU_MUDA = "#DCE8F7"
AKSEN = "#3B82C4"
AKSEN_HOVER = "#2F6BA3"
BG = "#F4F6FA"
PUTIH = "#FFFFFF"
GARIS = "#E2E8F0"
TEKS = "#1F2937"
ABU = "#6B7280"
HIJAU = "#1E7B3C"
HIJAU_MUDA = "#E3F4E8"
MERAH = "#C0392B"
MERAH_MUDA = "#FDECEA"
KUNING = "#9A6B00"
KUNING_MUDA = "#FFF6DB"

FONT = "Segoe UI"


def f(size=13, weight="normal"):
    return ctk.CTkFont(family=FONT, size=size, weight=weight)


def tombol(parent, text, command, jenis="utama", width=130, **kw):
    warna = {
        "utama": (AKSEN, AKSEN_HOVER, PUTIH),
        "navy": (NAVY, NAVY_HOVER, PUTIH),
        "bahaya": (MERAH, "#A93226", PUTIH),
        "netral": (PUTIH, BIRU_MUDA, NAVY),
    }[jenis]
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=34,
                         fg_color=warna[0], hover_color=warna[1], text_color=warna[2],
                         border_width=1 if jenis == "netral" else 0, border_color=GARIS,
                         corner_radius=8, font=f(13, "bold"), **kw)


def card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=PUTIH, corner_radius=12, border_width=1, border_color=GARIS, **kw)


def info(judul, pesan, parent=None):
    messagebox.showinfo(judul, pesan, parent=parent)


def galat(judul, pesan, parent=None):
    messagebox.showerror(judul, pesan, parent=parent)


def peringatan(judul, pesan, parent=None):
    messagebox.showwarning(judul, pesan, parent=parent)


def konfirmasi(judul, pesan, parent=None):
    return messagebox.askyesno(judul, pesan, parent=parent)


def rupiah(x):
    try:
        return "Rp " + f"{int(float(x)):,}".replace(",", ".")
    except (TypeError, ValueError):
        return str(x)


def siapkan_style(root):
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("SIP.Treeview", background=PUTIH, fieldbackground=PUTIH, foreground=TEKS,
                 rowheight=30, font=(FONT, 11), borderwidth=0)
    st.configure("SIP.Treeview.Heading", background=NAVY, foreground=PUTIH,
                 font=(FONT, 11, "bold"), relief="flat", padding=(6, 6))
    st.map("SIP.Treeview.Heading", background=[("active", NAVY_HOVER)])
    st.map("SIP.Treeview", background=[("selected", AKSEN)], foreground=[("selected", PUTIH)])


class DataTable(ctk.CTkFrame):
    """Tabel berbasis ttk.Treeview dengan scrollbar horizontal dan vertikal.

    kolom: list (key, judul, lebar, rata) dengan rata 'w'/'e'/'center'.
    """

    def __init__(self, parent, kolom, height=10, on_double=None, **kw):
        super().__init__(parent, fg_color=PUTIH, corner_radius=8, border_width=1, border_color=GARIS, **kw)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(self, style="SIP.Treeview", show="headings", height=height, selectmode="browse")
        ys = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
        xs = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(2, 0), pady=(2, 0))
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        self.tree.tag_configure("ganjil", background="#F5F8FC")
        self.tree.tag_configure("prioritas", foreground=HIJAU)
        self.tree.tag_configure("kosong", foreground=ABU)
        self.set_kolom(kolom)
        if on_double:
            self.tree.bind("<Double-1>", lambda e: on_double())

    def set_kolom(self, kolom):
        self.kolom = kolom
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = [k[0] for k in kolom]
        for key, judul, lebar, rata in kolom:
            self.tree.heading(key, text=judul, anchor="center")
            self.tree.column(key, width=lebar, minwidth=50, anchor=rata, stretch=False)

    def set_rows(self, rows, ids=None, tags=None, pesan_kosong=None):
        """rows: list of list nilai sesuai urutan kolom."""
        self.tree.delete(*self.tree.get_children())
        if not rows and pesan_kosong:
            self.tree.insert("", "end", iid="__kosong__", values=[pesan_kosong] + [""] * (len(self.kolom) - 1),
                             tags=("kosong",))
            return
        for i, r in enumerate(rows):
            t = ["ganjil"] if i % 2 else []
            if tags and tags[i]:
                t.append(tags[i])
            self.tree.insert("", "end", iid=ids[i] if ids else None, values=r, tags=tuple(t))

    def terpilih(self):
        sel = self.tree.selection()
        if not sel or sel[0] == "__kosong__":
            return None
        return sel[0]


class Dialog(ctk.CTkToplevel):
    """Jendela dialog modal sederhana."""

    def __init__(self, parent, judul, lebar=460, tinggi=420):
        super().__init__(parent)
        self.title(judul)
        self.configure(fg_color=BG)
        self.resizable(True, True)
        self.transient(parent.winfo_toplevel())
        root = parent.winfo_toplevel()
        x = root.winfo_rootx() + max(0, (root.winfo_width() - lebar) // 2)
        y = root.winfo_rooty() + max(0, (root.winfo_height() - tinggi) // 2)
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        ctk.CTkLabel(self, text=judul, font=f(17, "bold"), text_color=NAVY).pack(anchor="w", padx=20, pady=(16, 6))
        self.body = ctk.CTkScrollableFrame(self, fg_color=PUTIH, corner_radius=10)
        self.body.pack(fill="both", expand=True, padx=16, pady=4)
        self.bawah = ctk.CTkFrame(self, fg_color="transparent")
        self.bawah.pack(fill="x", padx=16, pady=12)
        self.after(150, self._modal)
        self.bind("<Escape>", lambda e: self.destroy())

    def _modal(self):
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except tk.TclError:
            pass

    def baris(self, label, widget_factory):
        ctk.CTkLabel(self.body, text=label, font=f(12, "bold"), text_color=TEKS, anchor="w").pack(
            fill="x", padx=12, pady=(10, 2))
        w = widget_factory(self.body)
        w.pack(fill="x", padx=12)
        return w

    def entry(self, label, nilai="", placeholder=""):
        w = self.baris(label, lambda p: ctk.CTkEntry(p, height=34, font=f(13), placeholder_text=placeholder))
        if nilai not in (None, ""):
            w.insert(0, str(nilai))
        return w

    def combo(self, label, pilihan, nilai=None, editable=False):
        w = self.baris(label, lambda p: ctk.CTkComboBox(p, values=pilihan, height=34, font=f(13),
                                                         state="normal" if editable else "readonly"))
        if nilai is not None:
            w.set(str(nilai))
        elif pilihan:
            w.set(pilihan[0])
        return w

    def tombol_aksi(self, teks_simpan, aksi):
        tombol(self.bawah, "Batal", self.destroy, "netral", width=110).pack(side="right", padx=(8, 0))
        tombol(self.bawah, teks_simpan, aksi, "utama", width=130).pack(side="right")


class Banner(ctk.CTkFrame):
    """Pita status hasil perhitungan."""

    def __init__(self, parent):
        super().__init__(parent, corner_radius=8)
        self.label = ctk.CTkLabel(self, text="", font=f(12, "bold"), anchor="w", justify="left")
        self.label.pack(fill="x", padx=14, pady=8)

    def set(self, status, teks=None):
        gaya = {
            "valid": (HIJAU_MUDA, HIJAU, "✔  Hasil perhitungan terbaru dan sesuai dengan data saat ini."),
            "kedaluwarsa": (KUNING_MUDA, KUNING, "⚠  Data berubah setelah perhitungan terakhir. Hasil lama "
                            "tidak ditampilkan. Jalankan Hitung Ulang di menu Perhitungan SAW."),
            "kosong": (BIRU_MUDA, NAVY, "ℹ  Belum ada hasil perhitungan. Jalankan perhitungan di menu Perhitungan SAW."),
            "error": (MERAH_MUDA, MERAH, ""),
        }[status]
        self.configure(fg_color=gaya[0])
        self.label.configure(text_color=gaya[1], text=teks or gaya[2])


class Page(ctk.CTkFrame):
    """Kelas dasar halaman. Subkelas mengisi self.isi dan mengimplementasikan refresh()."""

    judul = ""
    subjudul = ""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.app = app
        self.store = app.store
        kepala = ctk.CTkFrame(self, fg_color="transparent")
        kepala.pack(fill="x", padx=28, pady=(22, 8))
        ctk.CTkLabel(kepala, text=self.judul, font=f(24, "bold"), text_color=NAVY).pack(anchor="w")
        if self.subjudul:
            ctk.CTkLabel(kepala, text=self.subjudul, font=f(13), text_color=ABU).pack(anchor="w")
        self.isi = ctk.CTkFrame(self, fg_color="transparent")
        self.isi.pack(fill="both", expand=True, padx=28, pady=(4, 20))

    def refresh(self):
        pass

    def boleh_pindah(self):
        return True

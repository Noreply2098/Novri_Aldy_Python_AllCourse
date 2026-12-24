"""Dialog form tambah/edit UMKM dan dialog detail UMKM."""
import tkinter as tk

import customtkinter as ctk

from components.async_task import run_async
from components.geocode_dialog import GeocodeChooser
from components.theme import font
from components.widgets import confirm, make_button, notify, show_error, show_info
from config import COLORS
from database.db import DataError
from modules.geocoding_service import GeocodingError, geocode_first_match
from modules.validators import validate_umkm

NO_KEL = "(Tingkat kecamatan)"
AREA = "Kisaran, Asahan, Sumatera Utara"


def open_umkm_form(parent, ctx, umkm=None, on_saved=None):
    """Buka form UMKM setelah memastikan kategori & wilayah tersedia."""
    if not ctx.kategori.all():
        show_error("Belum ada kategori usaha. Tambahkan kategori terlebih dahulu.", "Data belum lengkap", parent)
        return
    if not ctx.wilayah.all():
        show_error("Belum ada data wilayah. Tambahkan kecamatan terlebih dahulu.", "Data belum lengkap", parent)
        return
    UmkmFormDialog(parent, ctx, umkm, on_saved)


class UmkmFormDialog(ctk.CTkToplevel):
    def __init__(self, master, ctx, umkm=None, on_saved=None):
        super().__init__(master)
        self.ctx, self.umkm, self.on_saved = ctx, umkm, on_saved
        self.title("Edit UMKM" if umkm else "Tambah UMKM")
        self.geometry("660x780")
        self.minsize(580, 560)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())

        self.kategori_map = {k["nama"]: k["id"] for k in ctx.kategori.all()}
        self.kel_map: dict[str, list[tuple[str, int]]] = {}
        for w in ctx.wilayah.all():
            self.kel_map.setdefault(w["kecamatan"], []).append((w["kelurahan"] or NO_KEL, w["id"]))

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()
        if umkm:
            self._load(umkm)
        else:
            self._on_kecamatan(self.c_kec.get())
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    # ------------------------------------------------------------ UI
    def _build(self):
        body = ctk.CTkScrollableFrame(self, fg_color=COLORS["card"], corner_radius=12)
        body.grid(row=0, column=0, sticky="nsew", padx=16, pady=(16, 8))
        body.grid_columnconfigure(1, weight=1)
        self._row = 0

        def add(label, widget, required=False):
            ctk.CTkLabel(body, text=label + (" *" if required else ""), anchor="w", font=font(12, "bold"),
                         text_color=COLORS["text"]).grid(row=self._row, column=0, sticky="nw", padx=(12, 12), pady=(10, 4))
            widget.grid(row=self._row, column=1, sticky="ew", padx=(0, 12), pady=5)
            self._row += 1

        self.e_nama = ctk.CTkEntry(body, height=34)
        add("Nama Usaha", self.e_nama, True)
        self.e_pemilik = ctk.CTkEntry(body, height=34)
        add("Nama Pemilik", self.e_pemilik, True)
        self.c_kategori = ctk.CTkComboBox(body, values=list(self.kategori_map), state="readonly", height=34)
        add("Kategori Usaha", self.c_kategori, True)
        self.e_alamat = ctk.CTkEntry(body, height=34, placeholder_text="Nama jalan, nomor, dusun, dll.")
        add("Alamat", self.e_alamat)
        self.c_kec = ctk.CTkComboBox(body, values=list(self.kel_map), state="readonly", height=34,
                                     command=self._on_kecamatan)
        add("Kecamatan", self.c_kec, True)
        self.c_kel = ctk.CTkComboBox(body, values=[NO_KEL], state="readonly", height=34)
        add("Kelurahan", self.c_kel, True)
        self.e_telp = ctk.CTkEntry(body, height=34, placeholder_text="contoh: 0812 3456 7890")
        add("Nomor Telepon", self.e_telp)
        self.e_tahun = ctk.CTkEntry(body, height=34, placeholder_text="contoh: 2018")
        add("Tahun Berdiri", self.e_tahun)

        coord = ctk.CTkFrame(body, fg_color="transparent")
        coord.grid_columnconfigure((0, 1), weight=1)
        self.e_lat = ctk.CTkEntry(coord, height=34, placeholder_text="Latitude, mis. 2.9833")
        self.e_lat.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.e_lon = ctk.CTkEntry(coord, height=34, placeholder_text="Longitude, mis. 99.6167")
        self.e_lon.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self.btn_geo = make_button(coord, "🔍  Cari Koordinat dari Alamat", self._geocode, kind="accent")
        self.btn_geo.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 2))
        ctk.CTkLabel(coord, text="Isi manual atau gunakan pencarian (perlu internet). Kosongkan keduanya bila belum "
                     "diketahui; UMKM tanpa koordinat tidak tampil di peta.", font=font(11),
                     text_color=COLORS["muted"], wraplength=380, justify="left", anchor="w"
                     ).grid(row=2, column=0, columnspan=2, sticky="w")
        add("Koordinat", coord)

        self.t_desk = ctk.CTkTextbox(body, height=90, border_width=1, border_color=COLORS["border"])
        add("Deskripsi", self.t_desk)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="e", padx=18, pady=(4, 16))
        make_button(bar, "Batal", self.destroy, kind="neutral", width=100).pack(side="left", padx=6)
        make_button(bar, "Simpan", self._save, width=120).pack(side="left")

        # nilai awal
        names = list(self.kategori_map)
        self.c_kategori.set(names[0])
        self.c_kec.set(list(self.kel_map)[0])

    def _on_kecamatan(self, kec: str):
        labels = [label for label, _ in self.kel_map.get(kec, [(NO_KEL, 0)])]
        self.c_kel.configure(values=labels)
        self.c_kel.set(labels[0])

    def _load(self, u):
        self.e_nama.insert(0, u["nama_usaha"])
        self.e_pemilik.insert(0, u["nama_pemilik"])
        self.c_kategori.set(u["kategori"])
        self.e_alamat.insert(0, u["alamat"] or "")
        self.c_kec.set(u["kecamatan"])
        self._on_kecamatan(u["kecamatan"])
        self.c_kel.set(u["kelurahan"] or NO_KEL)
        self.e_telp.insert(0, u["nomor_telepon"] or "")
        self.e_tahun.insert(0, "" if u["tahun_berdiri"] is None else str(u["tahun_berdiri"]))
        if u["latitude"] is not None:
            self.e_lat.insert(0, str(u["latitude"]))
            self.e_lon.insert(0, str(u["longitude"]))
        self.t_desk.insert("1.0", u["deskripsi"] or "")

    # ------------------------------------------------------------ data
    def _collect(self) -> dict:
        kec, kel = self.c_kec.get(), self.c_kel.get()
        wilayah_id = next((wid for label, wid in self.kel_map.get(kec, []) if label == kel), None)
        return {
            "nama_usaha": self.e_nama.get(), "nama_pemilik": self.e_pemilik.get(),
            "kategori_id": self.kategori_map.get(self.c_kategori.get()), "wilayah_id": wilayah_id,
            "alamat": self.e_alamat.get(), "nomor_telepon": self.e_telp.get(),
            "tahun_berdiri": self.e_tahun.get(), "latitude": self.e_lat.get(),
            "longitude": self.e_lon.get(), "deskripsi": self.t_desk.get("1.0", "end-1c"),
        }

    def _save(self):
        clean, errors, warnings = validate_umkm(self._collect())
        if errors:
            show_error("Periksa kembali isian berikut:\n\n• " + "\n• ".join(errors.values()), "Validasi", self)
            return
        if warnings and not confirm("Peringatan", "\n\n".join(warnings) + "\n\nTetap simpan data ini?", self):
            return
        try:
            if self.umkm:
                self.ctx.umkm.update(self.umkm["id"], clean)
            else:
                self.ctx.umkm.create(clean)
        except DataError as exc:
            show_error(str(exc), "Gagal menyimpan", self)
            return
        notify(self, "Data UMKM berhasil disimpan.")
        self.destroy()
        if self.on_saved:
            self.on_saved()

    # ------------------------------------------------------------ geocoding
    def _geocode(self):
        alamat = self.e_alamat.get().strip()
        kec = self.c_kec.get()
        kel = "" if self.c_kel.get() == NO_KEL else self.c_kel.get()
        if not alamat and not kel:
            show_info("Isi alamat atau pilih kelurahan terlebih dahulu.", "Cari Koordinat", self)
            return

        def join(*parts):
            return ", ".join(p for p in parts if p)

        queries = [join(alamat, kel, kec, AREA), join(alamat, "Kisaran", "Asahan"), join(kel, kec, AREA)]
        self.btn_geo.configure(state="disabled", text="Mencari koordinat...")
        run_async(self, lambda: geocode_first_match(queries), self._geo_done, self._geo_error)

    def _geo_reset(self):
        self.btn_geo.configure(state="normal", text="🔍  Cari Koordinat dari Alamat")

    def _geo_error(self, exc):
        self._geo_reset()
        msg = str(exc) if isinstance(exc, GeocodingError) else f"Kesalahan tak terduga: {exc}"
        show_error(msg, "Cari Koordinat", self)

    def _geo_done(self, results):
        self._geo_reset()
        if not results:
            show_info("Alamat tidak ditemukan di layanan geocoding. Coba sederhanakan alamat, "
                      "atau isi koordinat secara manual.", "Cari Koordinat", self)
            return
        chooser = GeocodeChooser(self, results, self._apply_geo)
        chooser.bind("<Destroy>", lambda e: self.after(100, self._grab) if e.widget is chooser else None)

    def _apply_geo(self, result):
        for entry, key in ((self.e_lat, "lat"), (self.e_lon, "lon")):
            entry.delete(0, "end")
            entry.insert(0, f"{result[key]:.6f}")
        notify(self, "Koordinat terisi. Mohon periksa kembali ketepatannya.", "info", 4500)


class UmkmDetailDialog(ctk.CTkToplevel):
    def __init__(self, master, ctx, umkm):
        super().__init__(master)
        self.ctx, self.umkm = ctx, umkm
        self.title("Detail UMKM")
        self.geometry("560x640")
        self.minsize(480, 420)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(self, fg_color=COLORS["primary"], corner_radius=0)
        head.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(head, text=umkm["nama_usaha"], font=font(18, "bold"), text_color="#FFFFFF", anchor="w",
                     wraplength=500, justify="left").pack(fill="x", padx=20, pady=(16, 2))
        sub = f"{umkm['kode'] or ''}  •  {umkm['kategori']}" + ("  •  DATA DEMO" if umkm["is_demo"] else "")
        ctk.CTkLabel(head, text=sub, font=font(12), text_color="#CBD5E1", anchor="w").pack(fill="x", padx=20, pady=(0, 14))

        body = ctk.CTkScrollableFrame(self, fg_color=COLORS["card"], corner_radius=12)
        body.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        body.grid_columnconfigure(1, weight=1)
        has_coord = umkm["latitude"] is not None
        fields = [
            ("Nama Pemilik", umkm["nama_pemilik"]), ("Alamat", umkm["alamat"]),
            ("Kecamatan", umkm["kecamatan"]), ("Kelurahan", umkm["kelurahan"] or "-"),
            ("Nomor Telepon", umkm["nomor_telepon"]), ("Tahun Berdiri", umkm["tahun_berdiri"]),
            ("Latitude", umkm["latitude"] if has_coord else "Belum diisi"),
            ("Longitude", umkm["longitude"] if has_coord else "Belum diisi"),
            ("Deskripsi", umkm["deskripsi"]), ("Dibuat", umkm["created_at"]), ("Diperbarui", umkm["updated_at"]),
        ]
        for i, (label, value) in enumerate(fields):
            ctk.CTkLabel(body, text=label, font=font(12, "bold"), text_color=COLORS["muted"], anchor="nw"
                         ).grid(row=i, column=0, sticky="nw", padx=(12, 10), pady=6)
            ctk.CTkLabel(body, text="-" if value in (None, "") else str(value), font=font(13), text_color=COLORS["text"],
                         anchor="w", justify="left", wraplength=330).grid(row=i, column=1, sticky="w", pady=6)

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=2, column=0, sticky="e", padx=18, pady=(0, 16))
        btn = make_button(bar, "◉  Lihat di Peta", self._show_map, kind="accent", width=150)
        btn.pack(side="left", padx=6)
        if not has_coord:
            btn.configure(state="disabled")
        make_button(bar, "Tutup", self.destroy, kind="neutral", width=90).pack(side="left")

    def _show_map(self):
        def done(online, mode):
            if not online:
                notify(self, "Tidak ada internet: peta ditampilkan sebagai daftar lokasi.", "warning", 4500)

        self.ctx.map_service.show(self, [self.umkm], fit=True, on_done=done)

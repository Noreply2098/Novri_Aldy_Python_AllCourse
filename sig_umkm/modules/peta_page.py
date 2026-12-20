"""Halaman Peta Persebaran UMKM (fitur utama): filter, pencarian lokasi, dan peta Folium."""
import customtkinter as ctk

from components.async_task import run_async
from components.base_page import BasePage
from components.geocode_dialog import GeocodeChooser
from components.theme import font
from components.widgets import Card, DataTable, make_button, notify, show_error, show_info
from config import COLORS
from database.db import DataError
from modules.geocoding_service import GeocodingError, geocode_first_match, is_online

ALL_KAT = "Semua Kategori"
ALL_KEC = "Semua Kecamatan"


class PetaPage(BasePage):
    title = "Peta Persebaran UMKM"

    def __init__(self, master, ctx):
        super().__init__(master, ctx)
        self._rows = []
        self._kat_ids: dict[str, int] = {}
        self._after_id = None
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---------------- panel kontrol (kiri)
        panel = Card(self, width=320)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        panel.grid_propagate(False)
        panel.pack_propagate(False)
        panel.grid_columnconfigure(0, weight=1)

        def label(text, pady=(12, 2)):
            ctk.CTkLabel(panel, text=text, font=font(12, "bold"), text_color=COLORS["primary"], anchor="w"
                         ).pack(fill="x", padx=18, pady=pady)

        ctk.CTkLabel(panel, text="Filter Peta", font=font(16, "bold"), text_color=COLORS["primary"], anchor="w"
                     ).pack(fill="x", padx=18, pady=(16, 0))
        label("Nama usaha")
        self.search_entry = ctk.CTkEntry(panel, placeholder_text="Cari nama usaha...", height=34)
        self.search_entry.pack(fill="x", padx=18)
        self.search_entry.bind("<KeyRelease>", lambda _e: self._debounce())
        label("Kategori")
        self.kat_combo = ctk.CTkComboBox(panel, values=[ALL_KAT], state="readonly", height=34,
                                         command=lambda _v: self._load())
        self.kat_combo.pack(fill="x", padx=18)
        label("Kecamatan")
        self.kec_combo = ctk.CTkComboBox(panel, values=[ALL_KEC], state="readonly", height=34,
                                         command=lambda _v: self._load())
        self.kec_combo.pack(fill="x", padx=18)
        make_button(panel, "◉  Tampilkan Peta", self._show_map, width=280, height=40).pack(padx=18, pady=(18, 6))
        make_button(panel, "Buka di Browser", lambda: self._show_map(browser=True), kind="neutral", width=280
                    ).pack(padx=18, pady=3)
        make_button(panel, "Reset Filter", self._reset, kind="neutral", width=280).pack(padx=18, pady=3)

        label("Cari Lokasi / Alamat", pady=(20, 2))
        self.loc_entry = ctk.CTkEntry(panel, placeholder_text="mis. Pasar Kisaran", height=34)
        self.loc_entry.pack(fill="x", padx=18)
        self.loc_entry.bind("<Return>", lambda _e: self._search_location())
        self.loc_btn = make_button(panel, "Cari & Tandai di Peta", self._search_location, kind="accent", width=280)
        self.loc_btn.pack(padx=18, pady=(6, 0))

        self.net_lbl = ctk.CTkLabel(panel, text="Memeriksa koneksi...", font=font(12), text_color=COLORS["muted"], anchor="w")
        self.net_lbl.pack(fill="x", padx=18, pady=(20, 0))
        self.info_lbl = ctk.CTkLabel(panel, text="", font=font(12), text_color=COLORS["muted"], anchor="w",
                                     justify="left", wraplength=280)
        self.info_lbl.pack(fill="x", padx=18, pady=(4, 0))

        # ---------------- daftar (kanan)
        right = Card(self)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(right, text="UMKM yang akan ditampilkan", font=font(16, "bold"), text_color=COLORS["primary"],
                     anchor="w").grid(row=0, column=0, sticky="w", padx=18, pady=(16, 0))
        ctk.CTkLabel(right, text="Peta dibuka pada jendela terpisah (OpenStreetMap). Klik dua kali sebuah baris untuk "
                     "memfokuskan peta pada UMKM tersebut. Koordinat diambil dari database.",
                     font=font(12), text_color=COLORS["muted"], anchor="w", justify="left", wraplength=640
                     ).grid(row=1, column=0, sticky="w", padx=18, pady=(2, 8))
        self.table = DataTable(right, [("nama", "Nama Usaha", 220, "w"), ("kategori", "Kategori", 110, "w"),
                                       ("kecamatan", "Kecamatan", 120, "w"), ("kelurahan", "Kelurahan", 120, "w"),
                                       ("koordinat", "Koordinat (lat, lon)", 170, "center")],
                               on_double_click=self._focus_selected)
        self.table.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))

    # ------------------------------------------------------------------
    def refresh(self):
        self._kat_ids = {k["nama"]: k["id"] for k in self.ctx.kategori.all()}
        kec_list = self.ctx.wilayah.kecamatan_list()
        cur_kat, cur_kec = self.kat_combo.get(), self.kec_combo.get()
        self.kat_combo.configure(values=[ALL_KAT] + list(self._kat_ids))
        self.kec_combo.configure(values=[ALL_KEC] + kec_list)
        self.kat_combo.set(cur_kat if cur_kat in self._kat_ids else ALL_KAT)
        self.kec_combo.set(cur_kec if cur_kec in kec_list else ALL_KEC)
        self._load()
        run_async(self, is_online, self._set_net, lambda _e: self._set_net(False))

    def _set_net(self, online):
        if online:
            self.net_lbl.configure(text="● Terhubung ke internet", text_color=COLORS["success"])
        else:
            self.net_lbl.configure(text="● Tidak ada internet (peta tampil sebagai daftar)", text_color=COLORS["danger"])

    def _debounce(self):
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after(250, self._load)

    def _reset(self):
        self.search_entry.delete(0, "end")
        self.kat_combo.set(ALL_KAT)
        self.kec_combo.set(ALL_KEC)
        self._load()

    def _filters_active(self) -> bool:
        return bool(self.search_entry.get().strip()) or self.kat_combo.get() != ALL_KAT or self.kec_combo.get() != ALL_KEC

    def _load(self):
        self._after_id = None
        kat, kec = self.kat_combo.get(), self.kec_combo.get()
        try:
            self._rows = self.ctx.umkm.search(
                self.search_entry.get(),
                self._kat_ids.get(kat) if kat != ALL_KAT else None,
                kec if kec != ALL_KEC else None,
            )
        except DataError as exc:
            show_error(str(exc))
            return
        self.table.set_rows(
            [(r["nama_usaha"], r["kategori"], r["kecamatan"], r["kelurahan"] or "-",
              f"{r['latitude']:.6f}, {r['longitude']:.6f}" if r["latitude"] is not None else "belum ada koordinat")
             for r in self._rows],
            ids=[r["id"] for r in self._rows],
        )
        with_coord = sum(1 for r in self._rows if r["latitude"] is not None)
        self.info_lbl.configure(
            text=f"{len(self._rows)} UMKM sesuai filter\n{with_coord} berkoordinat (tampil di peta)\n"
                 f"{len(self._rows) - with_coord} belum memiliki koordinat")

    # ------------------------------------------------------------------
    def _after_map(self, online, mode):
        self._set_net(online)
        if not online:
            notify(self, "Tidak ada internet: menampilkan daftar lokasi (mode offline).", "warning", 4500)
        elif mode == "browser":
            notify(self, "Peta dibuka di browser.", "info")

    def _show_map(self, browser=False, **opts):
        if not any(r["latitude"] is not None for r in self._rows) and "temp_marker" not in opts:
            notify(self, "Belum ada UMKM berkoordinat; peta hanya menampilkan wilayah Kisaran.", "info", 4500)
        opts.setdefault("fit", self._filters_active())
        self.ctx.map_service.show(self, self._rows, browser=browser, on_done=self._after_map, **opts)

    def _focus_selected(self):
        uid = self.table.selected_id()
        row = next((r for r in self._rows if r["id"] == uid), None)
        if not row:
            return
        if row["latitude"] is None:
            show_info("UMKM ini belum memiliki koordinat. Lengkapi pada menu Data UMKM.", "Tidak ada koordinat")
            return
        self._show_map(center=(row["latitude"], row["longitude"]), zoom=18)

    # ---- pencarian lokasi (geocoding)
    def _search_location(self):
        q = self.loc_entry.get().strip()
        if not q:
            show_info("Ketik nama tempat atau alamat yang ingin dicari.", "Cari Lokasi")
            return
        full = q if any(w in q.lower() for w in ("kisaran", "asahan")) else f"{q}, Kisaran, Asahan"
        self.loc_btn.configure(state="disabled", text="Mencari...")
        run_async(self, lambda: geocode_first_match([full, q]), self._loc_done, self._loc_error)

    def _loc_reset(self):
        self.loc_btn.configure(state="normal", text="Cari & Tandai di Peta")

    def _loc_error(self, exc):
        self._loc_reset()
        show_error(str(exc) if isinstance(exc, GeocodingError) else f"Kesalahan tak terduga: {exc}", "Cari Lokasi")

    def _loc_done(self, results):
        self._loc_reset()
        if not results:
            show_info("Lokasi tidak ditemukan. Coba kata kunci lain.", "Cari Lokasi")
            return

        def choose(r):
            self._show_map(center=(r["lat"], r["lon"]), zoom=17, temp_marker=r)

        GeocodeChooser(self, results, choose)

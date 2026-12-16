import copy

import customtkinter as ctk

from core.dummy_gen import buat_dummy
from ui import theme as t


class DummyPage(t.Page):
    judul = "Data Dummy"
    subjudul = "Membuat data calon penerima sintetis untuk uji coba dan demonstrasi"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        baris = ctk.CTkFrame(self.isi, fg_color="transparent")
        baris.pack(fill="x", pady=(0, 14))
        baris.grid_columnconfigure((0, 1, 2), weight=1, uniform="d")
        self.angka = {}
        for i, (key, judul) in enumerate([("dummy", "Data Dummy"), ("manual", "Data Manual"), ("total", "Total Alternatif")]):
            c = t.card(baris)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            ctk.CTkLabel(c, text=judul, font=t.f(12), text_color=t.ABU).pack(anchor="w", padx=18, pady=(14, 0))
            lbl = ctk.CTkLabel(c, text="0", font=t.f(30, "bold"), text_color=t.NAVY)
            lbl.pack(anchor="w", padx=18, pady=(0, 14))
            self.angka[key] = lbl

        c = t.card(self.isi)
        c.pack(fill="x")
        ctk.CTkLabel(c, text="Generate Data", font=t.f(16, "bold"), text_color=t.NAVY).pack(anchor="w", padx=20, pady=(16, 4))
        ctk.CTkLabel(c, text="Nama dan data dibuat acak (sintetis), tidak memakai NIK atau identitas warga sungguhan. "
                     "Kategori diambil dari aturan Konversi Skor yang aktif.\nData dummy diberi penanda internal, "
                     "sehingga tombol Hapus Data Dummy tidak akan menghapus data yang diinput manual.",
                     font=t.f(12), text_color=t.ABU, justify="left").pack(anchor="w", padx=20)
        self.ganti = ctk.CTkCheckBox(c, text="Ganti data dummy lama (data manual tetap aman)", font=t.f(13))
        self.ganti.select()
        self.ganti.pack(anchor="w", padx=20, pady=14)
        aksi = ctk.CTkFrame(c, fg_color="transparent")
        aksi.pack(anchor="w", padx=20, pady=(0, 18))
        t.tombol(aksi, "Generate 10 Data", lambda: self.generate(10), "navy", width=170).pack(side="left")
        t.tombol(aksi, "Generate 20 Data", lambda: self.generate(20), "navy", width=170).pack(side="left", padx=10)
        t.tombol(aksi, "Hapus Data Dummy", self.hapus, "bahaya", width=170).pack(side="left", padx=(20, 0))

    def refresh(self):
        alt = self.store.alternatif
        nd = sum(1 for a in alt if a.get("dummy"))
        self.angka["dummy"].configure(text=str(nd))
        self.angka["manual"].configure(text=str(len(alt) - nd))
        self.angka["total"].configure(text=str(len(alt)))

    def generate(self, n):
        ganti = bool(self.ganti.get())
        alt = copy.deepcopy(self.store.alternatif)
        lama = sum(1 for a in alt if a.get("dummy"))
        pesan = f"Buat {n} data dummy baru?"
        if ganti and lama:
            pesan += f"\n\n{lama} data dummy lama akan diganti. Data manual tidak terpengaruh."
        if not t.konfirmasi("Konfirmasi", pesan, self):
            return
        if ganti:
            alt = [a for a in alt if not a.get("dummy")]
        kosong = [k["nama"] for k in self.store.kriteria if not self.store.konversi.get(k["kode"], {}).get("aturan")]
        if kosong:
            return t.galat("Tidak bisa generate", "Aturan konversi belum ada untuk: " + ", ".join(kosong), self)
        baru = buat_dummy(n, self.store.kriteria, self.store.konversi, {a["id"] for a in alt})
        self.store.simpan_alternatif(alt + baru)
        self.refresh()
        t.info("Berhasil", f"{n} data dummy berhasil dibuat ({baru[0]['id']} s.d. {baru[-1]['id']}). "
               "Lihat di menu Data Alternatif.", self)

    def hapus(self):
        alt = self.store.alternatif
        nd = sum(1 for a in alt if a.get("dummy"))
        if not nd:
            return t.info("Data dummy", "Tidak ada data dummy.", self)
        if t.konfirmasi("Konfirmasi hapus", f"Hapus {nd} data dummy? {len(alt) - nd} data manual tetap disimpan.", self):
            self.store.simpan_alternatif([a for a in alt if not a.get("dummy")])
            self.refresh()
            t.info("Berhasil", f"{nd} data dummy dihapus.", self)

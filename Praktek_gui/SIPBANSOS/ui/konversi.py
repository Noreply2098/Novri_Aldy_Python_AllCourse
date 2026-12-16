import copy

import customtkinter as ctk

from core import validasi
from core.scoring import label_rentang


def _s(x):
    x = float(x)
    return str(int(x)) if x.is_integer() else str(x)
from ui import theme as t


class KonversiPage(t.Page):
    judul = "Konversi Skor"
    subjudul = "Aturan mengubah data alternatif menjadi skor numerik 1-5"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.kerja = None      # salinan kerja aturan konversi
        self.ganti_nama = {}   # {kode: {label_lama: label_baru}}
        self.kotor = False

        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(atas, text="Kriteria:", font=t.f(13, "bold"), text_color=t.TEKS).pack(side="left")
        self.cb = ctk.CTkComboBox(atas, values=[], width=300, height=34, font=t.f(13), state="readonly",
                                  command=lambda _: self.tampil_aturan())
        self.cb.pack(side="left", padx=10)
        self.status = ctk.CTkLabel(atas, text="", font=t.f(12, "bold"))
        self.status.pack(side="right")

        self.ket = ctk.CTkLabel(self.isi, text="", font=t.f(12), text_color=t.NAVY, justify="left",
                                fg_color=t.BIRU_MUDA, corner_radius=8, anchor="w")
        self.ket.pack(fill="x", pady=(0, 8), ipady=6, ipadx=10)

        aksi = ctk.CTkFrame(self.isi, fg_color="transparent")
        aksi.pack(fill="x", pady=(0, 8))
        t.tombol(aksi, "+ Tambah Kategori", self.tambah, width=160).pack(side="left")
        t.tombol(aksi, "Edit Skor", self.edit, "netral", width=110).pack(side="left", padx=8)
        t.tombol(aksi, "Hapus", self.hapus, "bahaya", width=100).pack(side="left")
        t.tombol(aksi, "Batalkan", self.batal, "netral", width=110).pack(side="right")
        t.tombol(aksi, "Simpan Perubahan", self.simpan, "navy", width=170).pack(side="right", padx=8)

        self.tabel = t.DataTable(self.isi, [("label", "Kategori / Rentang", 380, "w"),
                                            ("skor", "Skor", 100, "center"),
                                            ("dipakai", "Dipakai Alternatif", 160, "center")],
                                 height=12, on_double=self.edit)
        self.tabel.pack(fill="both", expand=True)

    # ---------- data ----------
    def refresh(self):
        if not self.kotor:
            self.kerja = copy.deepcopy(self.store.konversi)
            self.ganti_nama = {}
        krit = self.store.kriteria
        pilihan = [f"{k['kode']} - {k['nama']}" for k in krit]
        self.cb.configure(values=pilihan)
        if pilihan and self.cb.get() not in pilihan:
            self.cb.set(pilihan[0])
        self.tampil_aturan()

    def _kode(self):
        v = self.cb.get()
        return v.split(" - ")[0] if v else None

    def _krit(self):
        kode = self._kode()
        return next((k for k in self.store.kriteria if k["kode"] == kode), None)

    def _tandai(self, kotor):
        self.kotor = kotor
        self.status.configure(text="● Ada perubahan belum disimpan" if kotor else "✔ Tersimpan",
                              text_color=t.KUNING if kotor else t.HIJAU)

    def tampil_aturan(self):
        self._tandai(self.kotor)
        k = self._krit()
        if not k:
            self.tabel.set_rows([], pesan_kosong="Belum ada kriteria")
            return
        kv = self.kerja.setdefault(k["kode"], {"tipe": "kategori", "aturan": []})
        arah = ("Benefit: skor tinggi = lebih membutuhkan = lebih diprioritaskan."
                if k["atribut"] == "benefit" else
                "Cost: skor tinggi = kemampuan/beban ekonomi lebih tinggi = kurang diprioritaskan.")
        tipe = "Kategori teks" if kv["tipe"] == "kategori" else f"Rentang angka ({kv.get('satuan', 'nilai')}), " \
                                                                 "batas bawah termasuk, batas atas tidak termasuk"
        self.ket.configure(text=f"Tipe: {tipe}\n{arah}")
        alt = self.store.alternatif
        rows, ids = [], []
        aturan = kv["aturan"]
        if kv["tipe"] == "rentang":
            aturan = sorted(aturan, key=lambda a: float(a["min"]))
        for i, a in enumerate(aturan):
            if kv["tipe"] == "kategori":
                label = a["kategori"]
                pakai = sum(1 for x in alt if str(x.get("nilai", {}).get(k["kode"], "")).lower() == label.lower())
            else:
                label = label_rentang(a)
                pakai = sum(1 for x in alt if self._dalam(x.get("nilai", {}).get(k["kode"]), a))
            rows.append([label, int(a["skor"]), pakai])
            ids.append(str(kv["aturan"].index(a)))
        self.tabel.set_rows(rows, ids=ids, pesan_kosong="Belum ada aturan. Klik + Tambah Kategori.")

    @staticmethod
    def _dalam(nilai, a):
        try:
            x = float(nilai)
        except (TypeError, ValueError):
            return False
        return x >= float(a["min"]) and (a.get("max") is None or x < float(a["max"]))

    # ---------- aksi ----------
    def tambah(self):
        if self._krit():
            self._form(None)

    def edit(self):
        idx = self.tabel.terpilih()
        if idx is None:
            return t.peringatan("Pilih data", "Pilih aturan yang akan diedit.", self)
        self._form(int(idx))

    def _form(self, idx):
        k = self._krit()
        kv = self.kerja[k["kode"]]
        lama = kv["aturan"][idx] if idx is not None else None
        d = t.Dialog(self, ("Edit" if lama else "Tambah") + f" Aturan - {k['nama']}", 440, 400)
        if kv["tipe"] == "kategori":
            e_kat = d.entry("Nama kategori", lama["kategori"] if lama else "")
        else:
            e_min = d.entry("Batas bawah (termasuk)", _s(lama["min"]) if lama else "")
            e_max = d.entry("Batas atas (tidak termasuk, kosongkan = tanpa batas)",
                            "" if not lama or lama.get("max") is None else _s(lama["max"]))
        e_skor = d.combo("Skor (1-5)", ["1", "2", "3", "4", "5"], str(int(lama["skor"])) if lama else "3")

        def simpan():
            err = validasi.validasi_skor(e_skor.get())
            if err:
                return t.galat("Validasi", err, d)
            skor = int(e_skor.get())
            lain = [a for i, a in enumerate(kv["aturan"]) if i != idx]
            if kv["tipe"] == "kategori":
                nama = e_kat.get().strip()
                if not nama:
                    return t.galat("Validasi", "Nama kategori wajib diisi.", d)
                if any(a["kategori"].lower() == nama.lower() for a in lain):
                    return t.galat("Validasi", f"Kategori '{nama}' sudah ada.", d)
                if lama and lama["kategori"] != nama:
                    self.ganti_nama.setdefault(k["kode"], {})[lama["kategori"]] = nama
                baru = {"kategori": nama, "skor": skor}
            else:
                mn, mx = e_min.get().strip(), e_max.get().strip()
                err = validasi.validasi_rentang(mn, mx, lain)
                if err:
                    return t.galat("Validasi", err, d)
                baru = {"min": float(mn), "max": float(mx) if mx else None, "skor": skor}
                for key in ("min", "max"):
                    if baru[key] is not None and baru[key].is_integer():
                        baru[key] = int(baru[key])
            if lama:
                kv["aturan"][idx] = baru
            else:
                kv["aturan"].append(baru)
            self._tandai(True)
            d.destroy()
            self.tampil_aturan()

        d.tombol_aksi("Terapkan", simpan)

    def hapus(self):
        idx = self.tabel.terpilih()
        if idx is None:
            return t.peringatan("Pilih data", "Pilih aturan yang akan dihapus.", self)
        dipakai = self.tabel.tree.item(idx, "values")[2]
        pesan = "Hapus aturan ini?"
        if str(dipakai) != "0":
            pesan += (f"\n\nAturan ini dipakai {dipakai} alternatif. Setelah dihapus, alternatif tersebut "
                      "tidak bisa dihitung sampai datanya diperbaiki.")
        if t.konfirmasi("Konfirmasi hapus", pesan, self):
            self.kerja[self._kode()]["aturan"].pop(int(idx))
            self._tandai(True)
            self.tampil_aturan()

    def simpan(self):
        if not self.kotor:
            return t.info("Konversi", "Tidak ada perubahan yang perlu disimpan.", self)
        if self.ganti_nama:
            alt = copy.deepcopy(self.store.alternatif)
            for a in alt:
                for kode, peta in self.ganti_nama.items():
                    v = a.get("nilai", {}).get(kode)
                    if v in peta:
                        a["nilai"][kode] = peta[v]
            self.store.simpan_alternatif(alt)
        self.store.simpan_konversi(self.kerja)
        self.ganti_nama = {}
        self._tandai(False)
        self.tampil_aturan()
        t.info("Tersimpan", "Aturan konversi disimpan. Hasil perhitungan sebelumnya ditandai kedaluwarsa.", self)

    def batal(self):
        if self.kotor and t.konfirmasi("Batalkan", "Buang semua perubahan yang belum disimpan?", self):
            self.kotor = False
            self.refresh()

    def boleh_pindah(self):
        if not self.kotor:
            return True
        jawab = t.konfirmasi("Perubahan belum disimpan",
                             "Simpan perubahan aturan konversi sebelum pindah halaman?\n\n"
                             "Yes = simpan, No = buang perubahan.", self)
        if jawab:
            self.simpan()
        else:
            self.kotor = False
        return True

import copy

import customtkinter as ctk

from core import validasi
from core.scoring import daftar_kategori
from ui import theme as t


def cari_kode(kriteria, nama):
    return next((k["kode"] for k in kriteria if k["nama"].strip().lower() == nama), None)


def tampil_nilai(nilai, kriteria):
    if nilai is None or nilai == "":
        return "—"
    if kriteria["nama"].lower() == "pendapatan":
        return t.rupiah(nilai)
    if isinstance(nilai, float) and nilai.is_integer():
        return str(int(nilai))
    return str(nilai)


class AlternatifPage(t.Page):
    judul = "Data Alternatif"
    subjudul = "Calon penerima bantuan (satu baris = satu rumah tangga). Data bersifat sintetis."

    def __init__(self, parent, app):
        super().__init__(parent, app)
        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 10))
        t.tombol(atas, "+ Tambah", self.tambah).pack(side="left")
        t.tombol(atas, "Edit", self.edit, "netral", width=90).pack(side="left", padx=8)
        t.tombol(atas, "Hapus", self.hapus, "bahaya", width=90).pack(side="left")

        self.e_cari = ctk.CTkEntry(atas, width=220, height=34, font=t.f(13), placeholder_text="Cari nama atau ID...")
        self.e_cari.pack(side="left", padx=(24, 8))
        self.e_cari.bind("<KeyRelease>", lambda e: self.isi_tabel())
        ctk.CTkLabel(atas, text="Desil", font=t.f(12), text_color=t.ABU).pack(side="left", padx=(6, 4))
        self.cb_desil = ctk.CTkComboBox(atas, values=["Semua"] + [str(i) for i in range(1, 11)], width=90,
                                        height=34, state="readonly", command=lambda _: self.isi_tabel())
        self.cb_desil.set("Semua")
        self.cb_desil.pack(side="left")
        ctk.CTkLabel(atas, text="Pekerjaan", font=t.f(12), text_color=t.ABU).pack(side="left", padx=(10, 4))
        self.cb_kerja = ctk.CTkComboBox(atas, values=["Semua"], width=170, height=34, state="readonly",
                                        command=lambda _: self.isi_tabel())
        self.cb_kerja.set("Semua")
        self.cb_kerja.pack(side="left")
        self.jumlah = ctk.CTkLabel(atas, text="", font=t.f(12), text_color=t.ABU)
        self.jumlah.pack(side="right")

        self.tabel = t.DataTable(self.isi, [], height=16, on_double=self.edit)
        self.tabel.pack(fill="both", expand=True)

    def refresh(self):
        krit = self.store.kriteria
        kol = [("id", "ID", 80, "center"), ("nama", "Nama", 200, "w")]
        for k in krit:
            lebar = 150 if k["nama"].lower() in ("pendapatan", "pekerjaan", "kondisi tempat tinggal", "aset",
                                                 "disabilitas", "tingkat pendidikan", "status perkawinan") else 100
            kol.append((k["kode"], f"{k['kode']} {k['nama']}", max(lebar, 120 if k['kode'] == 'C10' else lebar),
                        "e" if k["nama"].lower() == "pendapatan" else "center"))
        kol.append(("sumber", "Sumber", 90, "center"))
        self.tabel.set_kolom(kol)
        kode_kerja = cari_kode(krit, "pekerjaan")
        self.cb_kerja.configure(values=["Semua"] + daftar_kategori(self.store.konversi.get(kode_kerja, {})))
        self.isi_tabel()

    def isi_tabel(self):
        krit, alt = self.store.kriteria, self.store.alternatif
        q = self.e_cari.get().strip().lower()
        des, kerja = self.cb_desil.get(), self.cb_kerja.get()
        kd, kk = cari_kode(krit, "desil"), cari_kode(krit, "pekerjaan")
        hasil = []
        for a in alt:
            if q and q not in a["nama"].lower() and q not in a["id"].lower():
                continue
            if des != "Semua" and kd and str(a["nilai"].get(kd, "")).split(".")[0] != des:
                continue
            if kerja != "Semua" and kk and a["nilai"].get(kk) != kerja:
                continue
            hasil.append(a)
        rows = [[a["id"], a["nama"]] + [tampil_nilai(a["nilai"].get(k["kode"]), k) for k in krit]
                + ["Dummy" if a.get("dummy") else "Manual"] for a in hasil]
        self.tabel.set_rows(rows, ids=[a["id"] for a in hasil],
                            pesan_kosong="Tidak ada data" if alt else "Belum ada data. Tambah data atau generate data dummy.")
        self.jumlah.configure(text=f"Menampilkan {len(hasil)} dari {len(alt)} data")

    def _id_berikut(self):
        n = [int(a["id"][1:]) for a in self.store.alternatif if a["id"][1:].isdigit()]
        return f"A{max(n, default=0) + 1:03d}"

    def tambah(self):
        self._form(None)

    def edit(self):
        aid = self.tabel.terpilih()
        if not aid:
            return t.peringatan("Pilih data", "Pilih alternatif yang akan diedit.", self)
        self._form(next(a for a in self.store.alternatif if a["id"] == aid))

    def _form(self, lama):
        krit, konv = self.store.kriteria, self.store.konversi
        d = t.Dialog(self, "Edit Alternatif" if lama else "Tambah Alternatif", 520, 680)
        e_id = d.entry("ID Alternatif", lama["id"] if lama else self._id_berikut())
        if lama:
            e_id.configure(state="disabled")
        e_nama = d.entry("Nama Kepala Rumah Tangga", lama["nama"] if lama else "")
        widget = {}
        for k in krit:
            kv = konv.get(k["kode"], {})
            nilai = lama["nilai"].get(k["kode"]) if lama else None
            label = f"{k['kode']} {k['nama']}"
            if kv.get("tipe") == "kategori":
                pilihan = daftar_kategori(kv)
                w = d.combo(label, pilihan or ["(aturan konversi belum ada)"], nilai if nilai else None)
            else:
                sat = kv.get("satuan")
                if nilai is not None and isinstance(nilai, float) and nilai.is_integer():
                    nilai = int(nilai)
                w = d.entry(f"{label}" + (f"  ({sat})" if sat else ""), nilai if nilai is not None else "",
                            placeholder="angka")
            widget[k["kode"]] = (w, kv.get("tipe"))

        def simpan():
            nilai = {}
            for kode, (w, tipe) in widget.items():
                v = w.get().strip()
                if tipe == "rentang" and v:
                    v = v.replace(".", "").replace(",", ".") if v.count(".") > 1 or "," in v else v
                    try:
                        x = float(v)
                        v = int(x) if x.is_integer() else x
                    except ValueError:
                        pass
                nilai[kode] = v
            data = {"id": (lama["id"] if lama else e_id.get().strip().upper()), "nama": e_nama.get().strip(),
                    "nilai": nilai}
            err = validasi.validasi_alternatif(data, krit, konv, self.store.alternatif,
                                               id_lama=lama["id"] if lama else None)
            if err:
                return t.galat("Validasi", err, d)
            data["dummy"] = lama.get("dummy", False) if lama else False
            alt = copy.deepcopy(self.store.alternatif)
            if lama:
                alt = [data if a["id"] == lama["id"] else a for a in alt]
            else:
                alt.append(data)
            self.store.simpan_alternatif(alt)
            d.destroy()
            self.isi_tabel()

        d.tombol_aksi("Simpan", simpan)

    def hapus(self):
        aid = self.tabel.terpilih()
        if not aid:
            return t.peringatan("Pilih data", "Pilih alternatif yang akan dihapus.", self)
        a = next(x for x in self.store.alternatif if x["id"] == aid)
        if t.konfirmasi("Konfirmasi hapus", f"Hapus {a['id']} - {a['nama']}?", self):
            self.store.simpan_alternatif([x for x in self.store.alternatif if x["id"] != aid])
            self.isi_tabel()

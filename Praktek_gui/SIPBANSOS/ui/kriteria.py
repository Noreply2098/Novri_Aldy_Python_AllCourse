import copy

import customtkinter as ctk

from core import validasi
from ui import theme as t

TIPE = {"Kategori (pilihan teks)": "kategori", "Rentang angka": "rentang"}


class KriteriaPage(t.Page):
    judul = "Data Kriteria"
    subjudul = "Kriteria, bobot, dan atribut Benefit/Cost yang digunakan dalam SAW"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 10))
        t.tombol(atas, "+ Tambah", self.tambah).pack(side="left")
        t.tombol(atas, "Edit", self.edit, "netral", width=100).pack(side="left", padx=8)
        t.tombol(atas, "Hapus", self.hapus, "bahaya", width=100).pack(side="left")
        self.indikator = ctk.CTkLabel(atas, text="", font=t.f(13, "bold"), corner_radius=8, height=34)
        self.indikator.pack(side="right")

        self.tabel = t.DataTable(self.isi, [
            ("kode", "Kode", 80, "center"), ("nama", "Nama Kriteria", 300, "w"),
            ("bobot", "Bobot (%)", 110, "e"), ("desimal", "Bobot Desimal", 120, "e"),
            ("atribut", "Atribut", 110, "center"), ("tipe", "Tipe Input", 160, "center"),
            ("aturan", "Jumlah Aturan Konversi", 180, "center")], height=14, on_double=self.edit)
        self.tabel.pack(fill="both", expand=True)
        ctk.CTkLabel(self.isi, text="Benefit: skor tinggi lebih diprioritaskan.  Cost: skor tinggi berarti "
                     "kemampuan/beban lebih tinggi sehingga kurang diprioritaskan.  Klik dua kali baris untuk edit.",
                     font=t.f(12), text_color=t.ABU).pack(anchor="w", pady=(8, 0))

    def refresh(self):
        krit, konv = self.store.kriteria, self.store.konversi
        rows = [[k["kode"], k["nama"], f"{float(k['bobot']):g}", f"{float(k['bobot']) / 100:.2f}",
                 k["atribut"].capitalize(), konv.get(k["kode"], {}).get("tipe", "-").capitalize(),
                 len(konv.get(k["kode"], {}).get("aturan", []))] for k in krit]
        self.tabel.set_rows(rows, ids=[k["kode"] for k in krit], pesan_kosong="Belum ada kriteria")
        total = validasi.total_bobot(krit)
        if validasi.bobot_valid(krit):
            self.indikator.configure(text=f"  Total bobot: {total:g}%  ✔  ", fg_color=t.HIJAU_MUDA, text_color=t.HIJAU)
        else:
            selisih = 100 - total
            ket = f"kurang {selisih:g}%" if selisih > 0 else f"lebih {-selisih:g}%"
            self.indikator.configure(text=f"  Total bobot: {total:g}% ({ket}) — perhitungan diblokir  ",
                                     fg_color=t.MERAH_MUDA, text_color=t.MERAH)

    def _kode_berikut(self):
        n = [int(k["kode"][1:]) for k in self.store.kriteria if k["kode"][1:].isdigit()]
        return f"C{max(n, default=0) + 1}"

    def tambah(self):
        self._form(None)

    def edit(self):
        kode = self.tabel.terpilih()
        if not kode:
            return t.peringatan("Pilih data", "Pilih kriteria yang akan diedit.", self)
        self._form(next(k for k in self.store.kriteria if k["kode"] == kode))

    def _form(self, lama):
        d = t.Dialog(self, "Edit Kriteria" if lama else "Tambah Kriteria", 460, 500)
        e_kode = d.entry("Kode", lama["kode"] if lama else self._kode_berikut())
        if lama:
            e_kode.configure(state="disabled")
        e_nama = d.entry("Nama Kriteria", lama["nama"] if lama else "")
        e_bobot = d.entry("Bobot (%)", f"{float(lama['bobot']):g}" if lama else "0")
        c_atr = d.combo("Atribut", ["Benefit", "Cost"], lama["atribut"].capitalize() if lama else "Benefit")
        c_tipe = None
        if not lama:
            c_tipe = d.combo("Tipe input nilai", list(TIPE))
            ctk.CTkLabel(d.body, text="Setelah disimpan, isi aturan konversinya di menu Konversi Skor,\n"
                         "lalu lengkapi nilai kriteria ini pada setiap alternatif.",
                         font=t.f(11), text_color=t.ABU, justify="left").pack(anchor="w", padx=12, pady=8)

        def simpan():
            kode = lama["kode"] if lama else e_kode.get().strip().upper()
            nama, bobot = e_nama.get().strip(), e_bobot.get().strip()
            atr = c_atr.get().lower()
            daftar = copy.deepcopy(self.store.kriteria)
            err = validasi.validasi_kriteria(kode, nama, bobot, atr, daftar, kode_lama=lama["kode"] if lama else None)
            if err:
                return t.galat("Validasi", err, d)
            if lama and atr != lama["atribut"]:
                if not t.konfirmasi("Ubah atribut?",
                                    f"Atribut {nama} akan diubah dari {lama['atribut'].capitalize()} menjadi "
                                    f"{atr.capitalize()}.\n\nSkor konversi kriteria ini disusun untuk atribut lama, "
                                    "sehingga arah prioritas akan terbalik. Sesuaikan juga aturan di menu Konversi Skor.\n\n"
                                    "Lanjutkan?", d):
                    return
            baru = {"kode": kode, "nama": nama, "bobot": float(bobot.replace(",", ".")), "atribut": atr}
            if lama:
                daftar = [baru if k["kode"] == kode else k for k in daftar]
            else:
                daftar.append(baru)
                konv = copy.deepcopy(self.store.konversi)
                konv[kode] = {"tipe": TIPE[c_tipe.get()], "aturan": []}
                self.store.simpan_konversi(konv)
            self.store.simpan_kriteria(daftar)
            d.destroy()
            self.refresh()
            if not lama:
                t.info("Kriteria ditambahkan", f"{kode} {nama} ditambahkan. Lengkapi aturan konversi dan nilai "
                       "alternatif sebelum menghitung ulang.", self)

        d.tombol_aksi("Simpan", simpan)

    def hapus(self):
        kode = self.tabel.terpilih()
        if not kode:
            return t.peringatan("Pilih data", "Pilih kriteria yang akan dihapus.", self)
        k = next(x for x in self.store.kriteria if x["kode"] == kode)
        dipakai = sum(1 for a in self.store.alternatif if a.get("nilai", {}).get(kode) not in (None, ""))
        pesan = f"Hapus kriteria {kode} - {k['nama']}?"
        if dipakai:
            pesan += (f"\n\nKriteria ini sedang dipakai oleh {dipakai} alternatif. Nilai {k['nama']} pada "
                      "alternatif tersebut dan aturan konversinya ikut dihapus.")
        pesan += "\n\nTotal bobot akan berkurang, sesuaikan bobot lain agar kembali 100%."
        if not t.konfirmasi("Konfirmasi hapus", pesan, self):
            return
        if dipakai and not t.konfirmasi("Konfirmasi kedua", f"Yakin menghapus nilai {k['nama']} dari {dipakai} alternatif?", self):
            return
        alt = copy.deepcopy(self.store.alternatif)
        for a in alt:
            a.get("nilai", {}).pop(kode, None)
        konv = copy.deepcopy(self.store.konversi)
        konv.pop(kode, None)
        self.store.simpan_alternatif(alt)
        self.store.simpan_konversi(konv)
        self.store.simpan_kriteria([x for x in self.store.kriteria if x["kode"] != kode])
        self.refresh()

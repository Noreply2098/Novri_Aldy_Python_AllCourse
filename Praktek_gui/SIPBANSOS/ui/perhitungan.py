import customtkinter as ctk

from core.saw import SAWError, hitung_saw, status_prioritas
from ui import theme as t

TABS = ["Matriks Keputusan", "Normalisasi", "Bobot Kriteria", "Matriks Terbobot", "Nilai Preferensi", "Hasil Perankingan"]


def f4(x):
    return f"{x:.4f}"


class PerhitunganPage(t.Page):
    judul = "Perhitungan SAW"
    subjudul = "Tahapan Simple Additive Weighting: matriks keputusan → normalisasi → pembobotan → preferensi → ranking"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 8))
        t.tombol(atas, "▶  Proses Perhitungan", self.proses, "navy", width=190).pack(side="left")
        t.tombol(atas, "↻  Hitung Ulang", lambda: self.proses(paksa=True), "utama", width=160).pack(side="left", padx=8)
        self.waktu = ctk.CTkLabel(atas, text="", font=t.f(12), text_color=t.ABU)
        self.waktu.pack(side="right")
        self.banner = t.Banner(self.isi)
        self.banner.pack(fill="x", pady=(0, 8))

        self.tab = ctk.CTkTabview(self.isi, fg_color=t.PUTIH, segmented_button_selected_color=t.NAVY,
                                  segmented_button_selected_hover_color=t.NAVY_HOVER, corner_radius=10)
        self.tab.pack(fill="both", expand=True)
        self.tabel = {}
        for nama in TABS:
            fr = self.tab.add(nama)
            if nama == "Normalisasi":
                ctk.CTkLabel(fr, text="Nilai acuan per kriteria  (Benefit: R = X / Max,  Cost: R = Min / X)",
                             font=t.f(12, "bold"), text_color=t.NAVY).pack(anchor="w", pady=(4, 2))
                self.tabel["acuan"] = t.DataTable(fr, [], height=4)
                self.tabel["acuan"].pack(fill="x", pady=(0, 8))
                ctk.CTkLabel(fr, text="Matriks normalisasi R", font=t.f(12, "bold"), text_color=t.NAVY).pack(anchor="w")
            tbl = t.DataTable(fr, [], height=10)
            tbl.pack(fill="both", expand=True)
            self.tabel[nama] = tbl

    def proses(self, paksa=False):
        s = self.store
        if not paksa and s.status_hasil() == "valid":
            t.info("Perhitungan", "Hasil sudah sesuai dengan data terkini. Gunakan Hitung Ulang untuk menghitung lagi.", self)
            return
        try:
            h = hitung_saw(s.alternatif, s.kriteria, s.konversi, fingerprint=s.fingerprint())
        except SAWError as e:
            self.banner.set("error", "✖  " + str(e).split("\n")[0])
            return t.galat("Perhitungan tidak dapat dijalankan", str(e), self)
        s.simpan_hasil(h)
        self.refresh()
        self.tab.set("Hasil Perankingan")
        t.info("Perhitungan selesai", f"{len(h['ranking'])} alternatif berhasil dihitung.\n"
               f"Ranking 1: {h['ranking'][0]['id']} - {h['ranking'][0]['nama']} ({h['ranking'][0]['v']:.4f})", self)

    def refresh(self):
        s = self.store
        status = s.status_hasil()
        self.banner.set(status)
        h = s.hasil_valid()
        if not s.alternatif:
            self.banner.set("kosong", "ℹ  Data alternatif belum tersedia. Tambahkan data atau generate data dummy terlebih dahulu.")
        if not h:
            self.waktu.configure(text="")
            pesan = "Hasil kedaluwarsa, klik Hitung Ulang" if status == "kedaluwarsa" else "Belum ada perhitungan"
            for tbl in self.tabel.values():
                tbl.set_kolom([("info", "Keterangan", 420, "w")])
                tbl.set_rows([], pesan_kosong=pesan)
            return
        self.waktu.configure(text=f"Perhitungan terakhir: {h['waktu']}")
        K, A = h["kriteria"], h["alternatif"]
        kol_dasar = [("id", "ID", 70, "center"), ("nama", "Nama", 190, "w")]
        kol_k = [(k["kode"], k["kode"], 85, "e") for k in K]
        ids = [a["id"] for a in A]

        def matriks(nama, M, fmt):
            self.tabel[nama].set_kolom(kol_dasar + kol_k)
            self.tabel[nama].set_rows([[a["id"], a["nama"]] + [fmt(v) for v in M[i]] for i, a in enumerate(A)], ids=ids)

        matriks("Matriks Keputusan", h["X"], lambda v: f"{v:g}")
        matriks("Normalisasi", h["R"], f4)
        matriks("Matriks Terbobot", h["Y"], f4)

        self.tabel["acuan"].set_kolom([("kode", "Kode", 70, "center"), ("nama", "Kriteria", 210, "w"),
                                      ("atr", "Atribut", 90, "center"), ("jenis", "Acuan", 80, "center"),
                                      ("nilai", "Nilai Acuan", 110, "e"), ("rumus", "Rumus", 160, "center")])
        self.tabel["acuan"].set_rows([[k["kode"], k["nama"], k["atribut"].capitalize(),
                                       "Max" if k["atribut"] == "benefit" else "Min", f"{h['acuan'][j]:g}",
                                       f"X / {h['acuan'][j]:g}" if k["atribut"] == "benefit" else f"{h['acuan'][j]:g} / X"]
                                      for j, k in enumerate(K)])

        self.tabel["Bobot Kriteria"].set_kolom([("kode", "Kode", 80, "center"), ("nama", "Nama Kriteria", 260, "w"),
                                                ("atr", "Atribut", 110, "center"), ("pct", "Bobot (%)", 110, "e"),
                                                ("w", "Bobot (W)", 110, "e")])
        rows = [[k["kode"], k["nama"], k["atribut"].capitalize(), f"{k['bobot']:g}", f"{k['w']:.2f}"] for k in K]
        rows.append(["", "TOTAL", "", f"{sum(k['bobot'] for k in K):g}", f"{sum(k['w'] for k in K):.2f}"])
        self.tabel["Bobot Kriteria"].set_rows(rows)

        self.tabel["Nilai Preferensi"].set_kolom(kol_dasar + [("v", "Nilai Akhir SAW (V)", 170, "e"),
                                                               ("rumus", "V = Σ (W × R) = jumlah baris matriks terbobot", 820, "w")])
        self.tabel["Nilai Preferensi"].set_rows(
            [[a["id"], a["nama"], f4(h["V"][i]), " + ".join(f"{y:.4f}" for y in h["Y"][i])]
             for i, a in enumerate(A)], ids=ids)

        kuota = s.kuota
        self.tabel["Hasil Perankingan"].set_kolom([("rank", "Ranking", 80, "center"), ("id", "ID", 80, "center"),
                                                   ("nama", "Nama", 230, "w"), ("v", "Nilai SAW", 120, "e"),
                                                   ("status", "Status Prioritas", 150, "center")])
        st = [status_prioritas(r["rank"], kuota) for r in h["ranking"]]
        self.tabel["Hasil Perankingan"].set_rows(
            [[r["rank"], r["id"], r["nama"], f4(r["v"]), st[i]] for i, r in enumerate(h["ranking"])],
            tags=["prioritas" if x == "Prioritas" else None for x in st])

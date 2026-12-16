import customtkinter as ctk

from core.saw import status_prioritas
from ui import theme as t
from ui.alternatif import tampil_nilai


class RankingPage(t.Page):
    judul = "Hasil Ranking"
    subjudul = "Urutan prioritas calon penerima berdasarkan nilai SAW dan kuota"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.banner = t.Banner(self.isi)
        self.banner.pack(fill="x", pady=(0, 8))
        ring = ctk.CTkFrame(self.isi, fg_color="transparent")
        ring.pack(fill="x", pady=(0, 8))
        self.lbl = {}
        for key, judul, warna in [("pri", "Prioritas", t.HIJAU), ("cad", "Cadangan", t.KUNING), ("kuota", "Kuota", t.NAVY)]:
            c = t.card(ring)
            c.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(c, text=judul, font=t.f(12), text_color=t.ABU).pack(side="left", padx=(16, 8), pady=10)
            l = ctk.CTkLabel(c, text="0", font=t.f(20, "bold"), text_color=warna)
            l.pack(side="left", padx=(0, 16))
            self.lbl[key] = l

        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 8))
        self.e_cari = ctk.CTkEntry(atas, width=240, height=34, font=t.f(13), placeholder_text="Cari nama...")
        self.e_cari.pack(side="left")
        self.e_cari.bind("<KeyRelease>", lambda e: self.isi_tabel())
        ctk.CTkLabel(atas, text="Status", font=t.f(12), text_color=t.ABU).pack(side="left", padx=(14, 4))
        self.cb_status = ctk.CTkComboBox(atas, values=["Semua", "Prioritas", "Cadangan"], width=130, height=34,
                                         state="readonly", command=lambda _: self.isi_tabel())
        self.cb_status.set("Semua")
        self.cb_status.pack(side="left")
        ctk.CTkLabel(atas, text="Urutan", font=t.f(12), text_color=t.ABU).pack(side="left", padx=(14, 4))
        self.cb_urut = ctk.CTkComboBox(atas, values=["Ranking teratas", "Ranking terbawah"], width=170, height=34,
                                       state="readonly", command=lambda _: self.isi_tabel())
        self.cb_urut.set("Ranking teratas")
        self.cb_urut.pack(side="left")
        t.tombol(atas, "Lihat Detail", self.detail, "netral", width=120).pack(side="right")

        self.tabel = t.DataTable(self.isi, [("rank", "Ranking", 90, "center"), ("id", "ID Alternatif", 120, "center"),
                                            ("nama", "Nama Calon Penerima", 300, "w"), ("v", "Nilai SAW", 130, "e"),
                                            ("status", "Status Prioritas", 160, "center")], height=13, on_double=self.detail)
        self.tabel.pack(fill="both", expand=True)
        ctk.CTkLabel(self.isi, text="Catatan: hasil ini merupakan rekomendasi berdasarkan simulasi data dan bobot, "
                     "bukan keputusan resmi penetapan penerima bantuan sosial.", font=t.f(12, "bold"),
                     text_color=t.MERAH).pack(anchor="w", pady=(8, 0))

    def refresh(self):
        s = self.store
        self.banner.set(s.status_hasil())
        h = s.hasil_valid()
        k = s.kuota
        n = len(h["ranking"]) if h else 0
        self.lbl["pri"].configure(text=str(min(k, n)))
        self.lbl["cad"].configure(text=str(max(0, n - k)))
        self.lbl["kuota"].configure(text=str(k))
        self.isi_tabel()

    def isi_tabel(self):
        h = self.store.hasil_valid()
        if not h:
            return self.tabel.set_rows([], pesan_kosong="Belum ada hasil valid")
        k = self.store.kuota
        q, st = self.e_cari.get().strip().lower(), self.cb_status.get()
        data = [(r, status_prioritas(r["rank"], k)) for r in h["ranking"]]
        data = [(r, x) for r, x in data if (not q or q in r["nama"].lower() or q in r["id"].lower())
                and (st == "Semua" or x == st)]
        if self.cb_urut.get() == "Ranking terbawah":
            data.reverse()
        self.tabel.set_rows([[r["rank"], r["id"], r["nama"], f"{r['v']:.4f}", x] for r, x in data],
                            ids=[r["id"] for r, _ in data], tags=["prioritas" if x == "Prioritas" else None for _, x in data],
                            pesan_kosong="Tidak ada data yang cocok")

    def detail(self):
        aid = self.tabel.terpilih()
        h = self.store.hasil_valid()
        if not aid or not h:
            return t.peringatan("Pilih data", "Pilih salah satu baris hasil ranking.", self)
        i = next(j for j, a in enumerate(h["alternatif"]) if a["id"] == aid)
        r = next(x for x in h["ranking"] if x["id"] == aid)
        mentah = next((a for a in self.store.alternatif if a["id"] == aid), {"nilai": {}})
        st = status_prioritas(r["rank"], self.store.kuota)
        d = t.Dialog(self, f"Detail {aid} - {r['nama']}", 820, 560)
        ctk.CTkLabel(d.body, text=f"Ranking {r['rank']}   •   Nilai SAW {r['v']:.4f}   •   {st}",
                     font=t.f(14, "bold"), text_color=t.HIJAU if st == "Prioritas" else t.KUNING).pack(anchor="w", padx=12, pady=8)
        tbl = t.DataTable(d.body, [("kode", "Kode", 60, "center"), ("nama", "Kriteria", 190, "w"),
                                   ("data", "Data", 190, "w"), ("x", "Skor X", 70, "center"),
                                   ("r", "R", 80, "e"), ("w", "W", 60, "e"), ("y", "W × R", 90, "e")], height=11)
        tbl.pack(fill="both", expand=True, padx=8, pady=4)
        tbl.set_rows([[k["kode"], k["nama"], tampil_nilai(mentah["nilai"].get(k["kode"]), k), f"{h['X'][i][j]:g}",
                       f"{h['R'][i][j]:.4f}", f"{k['w']:.2f}", f"{h['Y'][i][j]:.4f}"] for j, k in enumerate(h["kriteria"])])
        t.tombol(d.bawah, "Tutup", d.destroy, "navy", width=110).pack(side="right")

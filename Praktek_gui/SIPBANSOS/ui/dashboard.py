import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from core.saw import status_prioritas  # noqa: E402
from ui import theme as t  # noqa: E402


class DashboardPage(t.Page):
    judul = "Dashboard"
    subjudul = "Ringkasan data calon penerima dan hasil perhitungan SAW"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        scroll = ctk.CTkScrollableFrame(self.isi, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        scroll.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="k")

        self.kartu = {}
        for i, (key, judul) in enumerate([("total", "Total Calon Penerima"), ("kriteria", "Total Kriteria"),
                                           ("kuota", "Kuota Bantuan"), ("dihitung", "Alternatif Sudah Dihitung")]):
            c = t.card(scroll)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0), pady=(0, 12))
            ctk.CTkFrame(c, width=5, height=50, fg_color=t.AKSEN, corner_radius=3).pack(side="left", fill="y", padx=(10, 0), pady=14)
            box = ctk.CTkFrame(c, fg_color="transparent")
            box.pack(side="left", fill="both", expand=True, padx=12, pady=12)
            ctk.CTkLabel(box, text=judul, font=t.f(12), text_color=t.ABU).pack(anchor="w")
            angka = ctk.CTkLabel(box, text="0", font=t.f(30, "bold"), text_color=t.NAVY)
            angka.pack(anchor="w")
            ket = ctk.CTkLabel(box, text="", font=t.f(11), text_color=t.ABU)
            ket.pack(anchor="w")
            self.kartu[key] = (angka, ket)

        self.banner = t.Banner(scroll)
        self.banner.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 12))

        # kuota
        kq = t.card(scroll)
        kq.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(kq, text="Pengaturan Kuota Penerima", font=t.f(14, "bold"), text_color=t.NAVY).pack(side="left", padx=16, pady=14)
        self.cb_kuota = ctk.CTkComboBox(kq, values=["10", "20", "30"], width=110, height=34, font=t.f(13))
        self.cb_kuota.pack(side="left", padx=(10, 8))
        t.tombol(kq, "Terapkan", self.terapkan_kuota, "navy", width=110).pack(side="left")
        ctk.CTkLabel(kq, text="Pilih 10/20/30 atau ketik angka.\nKuota hanya menentukan status Prioritas, bukan nilai SAW.",
                     font=t.f(12), text_color=t.ABU, justify="left").pack(side="left", padx=14)

        # grafik
        self.fig = []
        for i, judul in enumerate(["5 Nilai SAW Tertinggi", "Distribusi Calon Penerima per Desil"]):
            c = t.card(scroll)
            c.grid(row=3, column=i * 2, columnspan=2, sticky="nsew", padx=(0 if i == 0 else 8, 0), pady=(0, 12))
            ctk.CTkLabel(c, text=judul, font=t.f(14, "bold"), text_color=t.NAVY).pack(anchor="w", padx=16, pady=(12, 0))
            fig = Figure(figsize=(5.2, 2.9), dpi=90)
            fig.patch.set_facecolor(t.PUTIH)
            ax = fig.add_subplot(111)
            canvas = FigureCanvasTkAgg(fig, master=c)
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))
            self.fig.append((fig, ax, canvas))

        # tabel ringkasan
        c = t.card(scroll)
        c.grid(row=4, column=0, columnspan=4, sticky="nsew")
        ctk.CTkLabel(c, text="Ringkasan Ranking Teratas", font=t.f(14, "bold"), text_color=t.NAVY).pack(anchor="w", padx=16, pady=(12, 6))
        self.tabel = t.DataTable(c, [("rank", "Ranking", 80, "center"), ("nama", "Nama", 300, "w"),
                                     ("desil", "Desil", 80, "center"), ("v", "Nilai SAW", 120, "e"),
                                     ("status", "Status Prioritas", 160, "center")], height=8)
        self.tabel.pack(fill="x", padx=14, pady=(0, 14))

    def terapkan_kuota(self):
        teks = self.cb_kuota.get().strip()
        try:
            k = int(teks)
            if k <= 0:
                raise ValueError
        except ValueError:
            return t.galat("Kuota tidak valid", "Kuota harus bilangan bulat lebih dari 0.", self)
        self.store.set_kuota(k)
        self.refresh()
        t.info("Kuota diperbarui", f"Kuota penerima sekarang {k}. Status prioritas di semua halaman ikut diperbarui.", self)

    def refresh(self):
        s = self.store
        alt, krit = s.alternatif, s.kriteria
        status = s.status_hasil()
        h = s.hasil_valid()
        kuota = s.kuota
        self.cb_kuota.set(str(kuota))
        n_dummy = sum(1 for a in alt if a.get("dummy"))
        self._set("total", len(alt), f"{len(alt) - n_dummy} manual, {n_dummy} dummy")
        self._set("kriteria", len(krit), f"Total bobot {sum(float(k['bobot']) for k in krit):g}%")
        if h:
            n = len(h["ranking"])
            self._set("kuota", kuota, f"{min(kuota, n)} prioritas, {max(0, n - kuota)} cadangan")
            self._set("dihitung", n, f"Dihitung {h['waktu']}")
        else:
            self._set("kuota", kuota, "Menunggu hasil perhitungan")
            self._set("dihitung", 0, "Hasil kedaluwarsa" if status == "kedaluwarsa" else "Belum dihitung")
        self.banner.set(status)

        # grafik 1
        fig, ax, canvas = self.fig[0]
        ax.clear()
        if h:
            top = h["ranking"][:5][::-1]
            nama = [f"{r['id']} {r['nama'].split()[0]}" for r in top]
            nilai = [r["v"] for r in top]
            bars = ax.barh(nama, nilai, color=t.AKSEN)
            for b, v in zip(bars, nilai):
                ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f" {v:.4f}", va="center", fontsize=8)
            ax.set_xlim(0, max(nilai) * 1.18)
            ax.set_xlabel("Nilai SAW", fontsize=8)
        else:
            ax.text(0.5, 0.5, "Belum ada hasil yang valid", ha="center", va="center", color=t.ABU, transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
        self._rapikan(fig, ax, canvas)

        # grafik 2
        fig, ax, canvas = self.fig[1]
        ax.clear()
        kode_desil = next((k["kode"] for k in krit if k["nama"].lower() == "desil"), None)
        hitung = [0] * 10
        for a in alt:
            try:
                d = int(float(a["nilai"].get(kode_desil)))
                if 1 <= d <= 10:
                    hitung[d - 1] += 1
            except (TypeError, ValueError):
                pass
        ax.bar([str(i) for i in range(1, 11)], hitung, color=t.NAVY)
        ax.set_xlabel("Desil", fontsize=8)
        ax.set_ylabel("Jumlah", fontsize=8)
        ax.yaxis.get_major_locator().set_params(integer=True)
        self._rapikan(fig, ax, canvas)

        # tabel
        if h:
            alt_map = {a["id"]: a for a in alt}
            rows, tags = [], []
            for r in h["ranking"][:10]:
                st = status_prioritas(r["rank"], kuota)
                desil = alt_map.get(r["id"], {}).get("nilai", {}).get(kode_desil, "-")
                rows.append([r["rank"], r["nama"], desil, f"{r['v']:.4f}", st])
                tags.append("prioritas" if st == "Prioritas" else None)
            self.tabel.set_rows(rows, tags=tags)
        else:
            self.tabel.set_rows([], pesan_kosong="Belum ada hasil valid")

    def _set(self, key, angka, ket):
        self.kartu[key][0].configure(text=str(angka))
        self.kartu[key][1].configure(text=ket)

    @staticmethod
    def _rapikan(fig, ax, canvas):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=8)
        fig.tight_layout()
        canvas.draw_idle()

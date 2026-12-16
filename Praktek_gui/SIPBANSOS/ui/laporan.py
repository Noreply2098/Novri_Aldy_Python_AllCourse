import os
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from core.saw import status_prioritas
from services.report import ReportError, ekspor_excel, ekspor_pdf
from ui import theme as t


class LaporanPage(t.Page):
    judul = "Laporan"
    subjudul = "Ringkasan hasil perhitungan dan ekspor ke PDF / Excel"

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.banner = t.Banner(self.isi)
        self.banner.pack(fill="x", pady=(0, 8))
        atas = ctk.CTkFrame(self.isi, fg_color="transparent")
        atas.pack(fill="x", pady=(0, 8))
        self.ringkas = t.card(atas)
        self.ringkas.pack(side="left", fill="x", expand=True)
        self.lbl_ringkas = ctk.CTkLabel(self.ringkas, text="", font=t.f(13), text_color=t.TEKS, justify="left", anchor="w")
        self.lbl_ringkas.pack(fill="x", padx=18, pady=12)
        aksi = ctk.CTkFrame(atas, fg_color="transparent")
        aksi.pack(side="right", padx=(12, 0))
        self.b_pdf = t.tombol(aksi, "Ekspor PDF", self.pdf, "navy", width=150)
        self.b_pdf.pack(pady=(0, 8))
        self.b_xls = t.tombol(aksi, "Ekspor Excel", self.excel, "utama", width=150)
        self.b_xls.pack()

        self.tab = ctk.CTkTabview(self.isi, fg_color=t.PUTIH, segmented_button_selected_color=t.NAVY,
                                  segmented_button_selected_hover_color=t.NAVY_HOVER, corner_radius=10)
        self.tab.pack(fill="both", expand=True)
        self.t_rank = t.DataTable(self.tab.add("Daftar Ranking"), [
            ("rank", "Ranking", 90, "center"), ("id", "ID", 90, "center"), ("nama", "Nama", 280, "w"),
            ("v", "Nilai Preferensi", 150, "e"), ("status", "Status", 140, "center")], height=10)
        self.t_rank.pack(fill="both", expand=True)
        self.t_krit = t.DataTable(self.tab.add("Bobot Kriteria"), [
            ("kode", "Kode", 80, "center"), ("nama", "Nama Kriteria", 280, "w"),
            ("atr", "Atribut", 110, "center"), ("bobot", "Bobot (%)", 110, "e"), ("w", "Bobot (W)", 110, "e")], height=10)
        self.t_krit.pack(fill="both", expand=True)

    def refresh(self):
        s = self.store
        self.banner.set(s.status_hasil())
        h = s.hasil_valid()
        state = "normal" if h else "disabled"
        self.b_pdf.configure(state=state)
        self.b_xls.configure(state=state)
        if not h:
            self.lbl_ringkas.configure(text="Ekspor laporan tersedia setelah perhitungan SAW dijalankan dan "
                                            "hasilnya sesuai dengan data terkini.")
            self.t_rank.set_rows([], pesan_kosong="Belum ada hasil valid")
            self.t_krit.set_rows([], pesan_kosong="Belum ada hasil valid")
            return
        k, n = s.kuota, len(h["ranking"])
        top = h["ranking"][0]
        self.lbl_ringkas.configure(text=(
            f"Metode: Simple Additive Weighting (SAW)      Tanggal perhitungan: {h['waktu']}\n"
            f"Jumlah alternatif: {n}      Jumlah kriteria: {len(h['kriteria'])}      Kuota penerima: {k}      "
            f"Prioritas: {min(k, n)}      Cadangan: {max(0, n - k)}\n"
            f"Ranking 1: {top['id']} - {top['nama']} (V = {top['v']:.4f})"))
        st = [status_prioritas(r["rank"], k) for r in h["ranking"]]
        self.t_rank.set_rows([[r["rank"], r["id"], r["nama"], f"{r['v']:.4f}", st[i]] for i, r in enumerate(h["ranking"])],
                             tags=["prioritas" if x == "Prioritas" else None for x in st])
        self.t_krit.set_rows([[x["kode"], x["nama"], x["atribut"].capitalize(), f"{x['bobot']:g}", f"{x['w']:.2f}"]
                              for x in h["kriteria"]])

    def _ekspor(self, ext, fungsi, jenis):
        nama = f"Laporan_SIPBANSOS_{datetime.now():%Y%m%d_%H%M}{ext}"
        path = filedialog.asksaveasfilename(parent=self, title=f"Simpan laporan {jenis}", defaultextension=ext,
                                            initialfile=nama, filetypes=[(jenis, f"*{ext}")])
        if not path:
            return
        try:
            fungsi(self.store, path)
        except ReportError as e:
            return t.galat("Ekspor gagal", str(e), self)
        except PermissionError:
            return t.galat("Ekspor gagal", "File sedang dibuka aplikasi lain. Tutup file tersebut lalu coba lagi.", self)
        except Exception as e:  # noqa: BLE001
            return t.galat("Ekspor gagal", f"Terjadi kesalahan: {e}", self)
        t.info("Ekspor berhasil", f"Laporan {jenis} disimpan di:\n{os.path.abspath(path)}", self)

    def pdf(self):
        self._ekspor(".pdf", ekspor_pdf, "PDF")

    def excel(self):
        self._ekspor(".xlsx", ekspor_excel, "Excel")

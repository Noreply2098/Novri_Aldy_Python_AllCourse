"""Layar Pembayaran versi hitam putih (tkinter bawaan, tanpa instalasi tambahan).

python pembayaran_klasik.py          (total diketik di kotak Total)
"""
import sqlite3
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

FOLDER = Path(__file__).resolve().parent
BG, PUTIH, GARIS = "#F0F0F0", "#FFFFFF", "#A0A0A0"
BANK = ["", "BCA", "BNI", "BRI", "Mandiri", "BSI", "CIMB Niaga"]


def rupiah(n):
    return f"{n:,}".replace(",", ".") + ",00"


def angka(teks):
    return int("".join(c for c in teks.split(",")[0] if c.isdigit()) or 0)


def f(px, tebal=False):
    # ukuran negatif = piksel, supaya pas dengan posisi place()
    return ("Segoe UI", -px, "bold" if tebal else "normal")


def ikon(jenis):
    """Ikon printer / disket hitam 16x16."""
    g = tk.PhotoImage(width=16, height=16)
    if jenis == "printer":
        g.put("black", to=(4, 1, 12, 5))
        g.put("black", to=(1, 5, 15, 12))
        g.put("black", to=(4, 10, 12, 15))
        g.put("white", to=(5, 11, 11, 14))
    else:
        g.put("black", to=(1, 1, 15, 15))
        g.put("white", to=(4, 2, 12, 6))
        g.put("white", to=(3, 9, 13, 14))
    return g


class Pembayaran(tk.Tk):
    def __init__(self, total):
        super().__init__()
        self.total = total
        self.title("Pembayaran")
        self.geometry("800x450")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.isian, self.bank, self.nomor, self.urutan = {}, {}, {}, []
        self.ikon_cetak, self.ikon_simpan = ikon("printer"), ikon("disket")
        with sqlite3.connect(FOLDER / "penjualan_klasik.db") as db:
            db.execute("""CREATE TABLE IF NOT EXISTS pembayaran(
                id INTEGER PRIMARY KEY, waktu TEXT, total INTEGER,
                rincian TEXT, kembali INTEGER)""")
        self.buat_tampilan()
        self.pasang_tombol()
        self.hitung()
        self.after(100, self.ent_total.focus_set)

    def teks(self, isi, y, px=15, tebal=False, kanan=134):
        tk.Label(self, text=isi, bg=BG, font=f(px, tebal)).place(x=kanan, y=y, anchor="e")

    def kotak(self, x, y, w, h=27):
        e = tk.Entry(self, font=f(16), justify="right", relief="solid", bd=1)
        e.place(x=x, y=y, width=w, height=h)
        return e

    def uang(self, kunci, x, y):
        e = self.kotak(x, y, 160)
        e.insert(0, "0,00")
        e.bind("<KeyRelease>", lambda _: self.hitung())
        e.bind("<FocusIn>", lambda _: self.after(20, lambda: e.select_range(0, "end")))
        e.bind("<FocusOut>", lambda _: self.isi(e, angka(e.get())))
        self.isian[kunci] = e
        self.urutan.append(e)

    def tombol(self, teks, x, y, w, h, perintah, gambar=None):
        tk.Button(self, text=teks, image=gambar or "", compound="left", bg="#E1E1E1",
                  font=f(14, True), relief="groove", command=perintah).place(
                  x=x, y=y, width=w, height=h)

    def hapus_btn(self, kunci, x, y):
        tk.Button(self, text="⊘", font=f(18, True), bg="#E1E1E1", relief="groove",
                  command=lambda: self.hapus(kunci)).place(x=x, y=y, width=26, height=27)

    def buat_tampilan(self):
        # Total
        self.teks("Total :", 46, 36)
        e = tk.Entry(self, font=f(64), justify="right", relief="solid", bd=1)
        e.place(x=136, y=6, width=634, height=84)
        e.insert(0, rupiah(self.total))
        e.bind("<KeyRelease>", lambda _: self.hitung())
        e.bind("<FocusIn>", lambda _: self.after(20, lambda: e.select_range(0, "end")))
        e.bind("<FocusOut>", lambda _: self.isi(e, angka(e.get())))
        for tombol in ("<Return>", "<KP_Enter>"):
            e.bind(tombol, self.ke_tunai)
        self.ent_total = e
        self.urutan.append(e)

        # Tunai dan Deposit
        self.teks("Tunai :", 122)
        self.uang("tunai", 140, 108)
        self.hapus_btn("tunai", 308, 108)
        self.teks("Deposit :", 122, kanan=470)

        # Kredit, Kartu Debit, Kartu Kredit
        self.teks("Kredit :", 154)
        self.uang("kredit", 140, 140)
        self.hapus_btn("kredit", 742, 140)
        for kunci, label, y in (("debit", "Kartu Debit :", 172), ("kk", "Kartu Kredit :", 204)):
            self.teks(label, y + 13)
            self.uang(kunci, 140, y)
            self.teks("Bank :", y + 13, kanan=360)
            self.bank[kunci] = ttk.Combobox(self, values=BANK, state="readonly")
            self.bank[kunci].place(x=366, y=y, width=110, height=27)
            self.nomor[kunci] = self.kotak(482, y, 250)
            self.urutan.append(self.nomor[kunci])
            self.hapus_btn(kunci, 742, y)
        self.uang("deposit", 478, 108)
        self.urutan.insert(2, self.urutan.pop())
        self.hapus_btn("deposit", 644, 108)

        # Total Bayar dan Kembali
        self.teks("Total Bayar :", 278, 17, True)
        self.teks("Kembali :", 333, 17, True)
        opsi = dict(font=f(38), anchor="e", fg="black")
        self.lbl_bayar = tk.Label(self, bg="#808080", **opsi)
        self.lbl_bayar.place(x=142, y=254, width=400, height=49)
        self.lbl_kembali = tk.Label(self, bg="#A6A6A6", **opsi)
        self.lbl_kembali.place(x=142, y=309, width=400, height=49)

        # Tombol aksi
        self.tombol("   Simpan + Cetak", 202, 372, 238, 30,
                    lambda: self.simpan(True), self.ikon_cetak)
        self.tombol("   Simpan", 448, 372, 236, 30,
                    lambda: self.simpan(False), self.ikon_simpan)
        self.tombol("↶  Batal", 688, 372, 82, 30, self.batal)

        # Petunjuk keyboard
        for isi, x, w in (("[Page-Up / Page-Down] : Berpindah", 21, 219),
                          ("[Enter] : Validasi", 246, 110)):
            tk.Label(self, text=isi, bg="#BDBDBD", font=f(12, True)).place(
                x=x, y=416, width=w, height=22)

    def pasang_tombol(self):
        self.bind("<Next>", lambda _: self.pindah(1))
        self.bind("<Prior>", lambda _: self.pindah(-1))
        self.bind("<Return>", lambda _: self.validasi())
        self.bind("<KP_Enter>", lambda _: self.validasi())
        self.bind("<Escape>", lambda _: self.batal())

    def ke_tunai(self, _):
        self.hitung()
        self.isian["tunai"].focus_set()
        return "break"  # jangan langsung validasi

    def pindah(self, arah):
        aktif = self.focus_get()
        i = self.urutan.index(aktif) if aktif in self.urutan else 0
        self.urutan[(i + arah) % len(self.urutan)].focus_set()

    def isi(self, e, nilai):
        e.delete(0, "end")
        e.insert(0, rupiah(nilai))

    def hapus(self, kunci):
        self.isi(self.isian[kunci], 0)
        if kunci in self.bank:
            self.bank[kunci].set("")
            self.nomor[kunci].delete(0, "end")
        self.hitung()

    def nilai(self):
        return {k: angka(e.get()) for k, e in self.isian.items()}

    def hitung(self):
        self.total = angka(self.ent_total.get())
        bayar = sum(self.nilai().values())
        self.lbl_bayar.config(text=rupiah(bayar) + " ")
        self.lbl_kembali.config(text=rupiah(max(bayar - self.total, 0)) + " ")

    def cek(self):
        self.hitung()
        v = self.nilai()
        bayar = sum(v.values())
        if self.total <= 0:
            return "Isi total belanja terlebih dahulu."
        if bayar < self.total:
            return f"Pembayaran kurang {rupiah(self.total - bayar)}"
        if bayar - v["tunai"] > self.total:
            return "Non-tunai melebihi total. Kembalian hanya dari uang tunai."
        for kunci, nama in (("debit", "Kartu Debit"), ("kk", "Kartu Kredit")):
            digit = self.nomor[kunci].get().strip()
            if v[kunci] and not self.bank[kunci].get():
                return f"Pilih bank untuk {nama}."
            if v[kunci] and not (len(digit) == 4 and digit.isdigit()):
                return f"Isi 4 digit terakhir {nama}."
        return None

    def validasi(self):
        self.hitung()
        salah = self.cek()
        if salah:
            messagebox.showwarning("Validasi", salah)
        elif messagebox.askyesno("Validasi", "Pembayaran valid. Simpan transaksi?"):
            self.simpan(False)

    def simpan(self, cetak):
        salah = self.cek()
        if salah:
            messagebox.showwarning("Belum bisa disimpan", salah)
            return
        v = self.nilai()
        kembali = sum(v.values()) - self.total
        waktu = datetime.now()
        rincian = ", ".join(f"{k}={n}" for k, n in v.items() if n)
        for k in self.bank:
            if v[k]:
                rincian += f", bank_{k}={self.bank[k].get()}"
        with sqlite3.connect(FOLDER / "penjualan_klasik.db") as db:
            nomor = db.execute("INSERT INTO pembayaran VALUES(NULL,?,?,?,?)",
                               (waktu.isoformat(timespec="seconds"), self.total,
                                rincian, kembali)).lastrowid
        if cetak:
            self.cetak_struk(nomor, waktu, v, kembali)
        messagebox.showinfo("Tersimpan", f"Transaksi #{nomor} tersimpan.\n"
                            f"Kembali: {rupiah(kembali)}")
        self.reset()

    def cetak_struk(self, nomor, waktu, v, kembali):
        baris = ["STRUK PEMBAYARAN", f"No: {nomor}  {waktu:%d/%m/%Y %H:%M}", "-" * 32,
                 f"{'Total':<14}{rupiah(self.total):>18}"]
        baris += [f"{k.title():<14}{rupiah(n):>18}" for k, n in v.items() if n]
        baris.append(f"{'Kembali':<14}{rupiah(kembali):>18}")
        berkas = FOLDER / f"struk_klasik_{nomor}.txt"
        berkas.write_text("\n".join(baris), encoding="utf-8")
        if sys.platform == "win32":
            import os
            try:
                os.startfile(berkas, "print")
            except OSError:
                messagebox.showwarning("Printer", "Gagal mencetak. Struk tetap tersimpan.")

    def reset(self):
        for kunci in self.isian:
            self.hapus(kunci)
        self.isi(self.ent_total, 0)
        self.hitung()
        self.ent_total.focus_set()

    def batal(self):
        if messagebox.askyesno("Batal", "Kosongkan semua isian?"):
            self.reset()


if __name__ == "__main__":
    Pembayaran(angka(sys.argv[1]) if len(sys.argv) > 1 else 0).mainloop()

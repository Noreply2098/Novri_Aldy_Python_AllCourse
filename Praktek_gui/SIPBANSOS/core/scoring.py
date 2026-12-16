"""Konversi nilai mentah alternatif menjadi skor numerik 1-5.

Dua tipe aturan konversi:
- "kategori": nilai berupa teks, dicocokkan ke label kategori.
- "rentang" : nilai berupa angka, dicocokkan ke rentang min <= x < max
              (max = None berarti tanpa batas atas).
"""

SKOR_MIN = 1
SKOR_MAX = 5


class KonversiError(ValueError):
    """Nilai tidak dapat dikonversi menjadi skor."""


def label_rentang(aturan):
    mn, mx = aturan.get("min"), aturan.get("max")
    if mx is None:
        return f">= {format_angka(mn)}"
    return f"{format_angka(mn)} s.d. < {format_angka(mx)}"


def format_angka(x):
    if x is None:
        return "-"
    x = float(x)
    return f"{int(x):,}".replace(",", ".") if x.is_integer() else f"{x:,.2f}"


def konversi_nilai(nilai, konversi_kriteria):
    """Kembalikan skor untuk satu nilai. Melempar KonversiError bila gagal.

    Nilai kosong TIDAK dianggap nol; nilai kosong selalu menghasilkan error.
    """
    if nilai is None or (isinstance(nilai, str) and nilai.strip() == ""):
        raise KonversiError("nilai kosong")
    tipe = konversi_kriteria.get("tipe")
    aturan = konversi_kriteria.get("aturan", [])
    if not aturan:
        raise KonversiError("aturan konversi belum dibuat")

    if tipe == "kategori":
        teks = str(nilai).strip().lower()
        for a in aturan:
            if str(a["kategori"]).strip().lower() == teks:
                return float(a["skor"])
        raise KonversiError(f"kategori '{nilai}' tidak ada di aturan konversi")

    if tipe == "rentang":
        try:
            x = float(nilai)
        except (TypeError, ValueError):
            raise KonversiError(f"'{nilai}' bukan angka")
        for a in aturan:
            mn = float(a["min"])
            mx = a.get("max")
            if x >= mn and (mx is None or x < float(mx)):
                return float(a["skor"])
        raise KonversiError(f"nilai {nilai} tidak masuk rentang mana pun")

    raise KonversiError(f"tipe konversi '{tipe}' tidak dikenal")


def daftar_kategori(konversi_kriteria):
    if konversi_kriteria.get("tipe") != "kategori":
        return []
    return [a["kategori"] for a in konversi_kriteria.get("aturan", [])]

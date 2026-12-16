"""Validasi data kriteria, konversi, dan alternatif. Mengembalikan pesan error (str) atau None."""
import re

TOLERANSI = 1e-6


def total_bobot(kriteria):
    return round(sum(float(k.get("bobot", 0)) for k in kriteria), 6)


def bobot_valid(kriteria):
    return abs(total_bobot(kriteria) - 100.0) < TOLERANSI


def validasi_kriteria(kode, nama, bobot, atribut, semua, kode_lama=None):
    kode = (kode or "").strip().upper()
    if not kode:
        return "Kode kriteria wajib diisi."
    if not re.fullmatch(r"C\d+", kode):
        return "Kode kriteria harus berformat C diikuti angka, misal C11."
    if not (nama or "").strip():
        return "Nama kriteria wajib diisi."
    if any(k["kode"] == kode and k["kode"] != kode_lama for k in semua):
        return f"Kode {kode} sudah digunakan."
    if any(k["nama"].strip().lower() == nama.strip().lower() and k["kode"] != kode_lama for k in semua):
        return f"Nama kriteria '{nama}' sudah digunakan."
    try:
        b = float(str(bobot).replace(",", "."))
    except ValueError:
        return "Bobot harus berupa angka."
    if b < 0:
        return "Bobot tidak boleh negatif."
    if b > 100:
        return "Bobot tidak boleh lebih dari 100%."
    if atribut not in ("benefit", "cost"):
        return "Atribut harus Benefit atau Cost."
    return None


def validasi_skor(skor):
    try:
        s = float(str(skor).replace(",", "."))
    except ValueError:
        return "Skor harus berupa angka."
    if not s.is_integer() or not 1 <= s <= 5:
        return "Skor harus bilangan bulat 1 sampai 5."
    return None


def validasi_rentang(mn, mx, aturan_lain):
    try:
        mn = float(str(mn).replace(",", "."))
    except ValueError:
        return "Batas bawah harus angka."
    if mn < 0:
        return "Batas bawah tidak boleh negatif."
    if str(mx).strip() != "":
        try:
            mx = float(str(mx).replace(",", "."))
        except ValueError:
            return "Batas atas harus angka atau dikosongkan."
        if mx <= mn:
            return "Batas atas harus lebih besar dari batas bawah."
    else:
        mx = None
    for a in aturan_lain:
        amn = float(a["min"])
        amx = float("inf") if a.get("max") is None else float(a["max"])
        bmx = float("inf") if mx is None else mx
        if mn < amx and amn < bmx:
            return "Rentang bertabrakan dengan rentang lain."
    return None


def validasi_alternatif(data, kriteria, konversi, semua, id_lama=None):
    """data: {'id','nama','nilai':{kode: nilai}}"""
    from core.scoring import KonversiError, konversi_nilai

    aid = (data.get("id") or "").strip().upper()
    if not aid:
        return "ID alternatif wajib diisi."
    if not re.fullmatch(r"A\d{3,}", aid):
        return "ID alternatif harus berformat A diikuti minimal 3 angka, misal A021."
    if any(a["id"] == aid and a["id"] != id_lama for a in semua):
        return f"ID {aid} sudah digunakan."
    if not (data.get("nama") or "").strip():
        return "Nama wajib diisi."
    for k in kriteria:
        nilai = data["nilai"].get(k["kode"])
        if nilai is None or str(nilai).strip() == "":
            return f"{k['nama']} wajib diisi."
        kv = konversi.get(k["kode"], {})
        if kv.get("tipe") == "rentang":
            try:
                x = float(str(nilai).replace(",", "."))
            except ValueError:
                return f"{k['nama']} harus berupa angka."
            if x < 0:
                return f"{k['nama']} tidak boleh negatif."
            if k["nama"].strip().lower() == "desil" and not (1 <= x <= 10 and x.is_integer()):
                return "Desil harus bilangan bulat 1 sampai 10."
            if k["nama"].strip().lower() in ("umur", "jumlah tanggungan") and not x.is_integer():
                return f"{k['nama']} harus bilangan bulat."
        try:
            konversi_nilai(nilai, kv)
        except KonversiError as e:
            return f"{k['nama']}: {e}."
    return None

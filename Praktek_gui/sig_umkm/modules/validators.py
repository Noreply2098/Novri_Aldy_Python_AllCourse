"""Validasi input. Fungsi murni (tanpa GUI) agar mudah diuji."""
import re
from datetime import date

from config import ASAHAN_BBOX

_PHONE_ALLOWED = re.compile(r"^[0-9+\-\s()]+$")


def parse_coordinate(text: str) -> float:
    """Ubah teks koordinat ('2,9833' atau '2.9833') menjadi float."""
    return float(text.strip().replace(",", "."))


def validate_umkm(raw: dict):
    """Validasi data form UMKM.

    Mengembalikan (clean, errors, warnings):
      clean    -> dict siap simpan ke database
      errors   -> dict {field: pesan}; kosong bila valid
      warnings -> list pesan peringatan (tidak menghalangi penyimpanan)
    """
    errors: dict[str, str] = {}
    warnings: list[str] = []
    clean: dict = {}

    nama = (raw.get("nama_usaha") or "").strip()
    if not nama:
        errors["nama_usaha"] = "Nama usaha wajib diisi."
    elif len(nama) < 3:
        errors["nama_usaha"] = "Nama usaha minimal 3 karakter."
    elif len(nama) > 120:
        errors["nama_usaha"] = "Nama usaha maksimal 120 karakter."
    clean["nama_usaha"] = nama

    pemilik = (raw.get("nama_pemilik") or "").strip()
    if not pemilik:
        errors["nama_pemilik"] = "Nama pemilik wajib diisi."
    elif len(pemilik) > 100:
        errors["nama_pemilik"] = "Nama pemilik maksimal 100 karakter."
    clean["nama_pemilik"] = pemilik

    if not raw.get("kategori_id"):
        errors["kategori_id"] = "Kategori usaha wajib dipilih."
    clean["kategori_id"] = raw.get("kategori_id")

    if not raw.get("wilayah_id"):
        errors["wilayah_id"] = "Kecamatan/kelurahan wajib dipilih."
    clean["wilayah_id"] = raw.get("wilayah_id")

    alamat = (raw.get("alamat") or "").strip()
    if len(alamat) > 255:
        errors["alamat"] = "Alamat maksimal 255 karakter."
    clean["alamat"] = alamat

    telp = (raw.get("nomor_telepon") or "").strip()
    if telp:
        digits = re.sub(r"\D", "", telp)
        if not _PHONE_ALLOWED.match(telp) or not 8 <= len(digits) <= 15:
            errors["nomor_telepon"] = "Nomor telepon tidak valid (8-15 digit; boleh + - spasi)."
    clean["nomor_telepon"] = telp

    tahun_txt = str(raw.get("tahun_berdiri") or "").strip()
    tahun = None
    if tahun_txt:
        if not tahun_txt.isdigit():
            errors["tahun_berdiri"] = "Tahun berdiri harus berupa angka."
        else:
            tahun = int(tahun_txt)
            if not 1900 <= tahun <= date.today().year:
                errors["tahun_berdiri"] = f"Tahun berdiri harus antara 1900 dan {date.today().year}."
    clean["tahun_berdiri"] = tahun

    lat_txt = str(raw.get("latitude") or "").strip()
    lon_txt = str(raw.get("longitude") or "").strip()
    lat = lon = None
    if bool(lat_txt) != bool(lon_txt):
        errors["latitude"] = "Latitude dan longitude harus diisi keduanya, atau dikosongkan keduanya."
    elif lat_txt and lon_txt:
        try:
            lat = parse_coordinate(lat_txt)
            if not -90 <= lat <= 90:
                errors["latitude"] = "Latitude harus antara -90 dan 90."
        except ValueError:
            errors["latitude"] = "Latitude harus berupa angka (contoh: 2.9833)."
        try:
            lon = parse_coordinate(lon_txt)
            if not -180 <= lon <= 180:
                errors["longitude"] = "Longitude harus antara -180 dan 180."
        except ValueError:
            errors["longitude"] = "Longitude harus berupa angka (contoh: 99.6167)."
        if "latitude" not in errors and "longitude" not in errors:
            lat_min, lon_min, lat_max, lon_max = ASAHAN_BBOX
            if not (lat_min <= lat <= lat_max and lon_min <= lon <= lon_max):
                warnings.append(
                    "Koordinat berada di luar perkiraan wilayah Kabupaten Asahan. "
                    "Pastikan latitude (utara-selatan) dan longitude (timur-barat) tidak tertukar."
                )
    clean["latitude"] = lat
    clean["longitude"] = lon

    deskripsi = (raw.get("deskripsi") or "").strip()
    if len(deskripsi) > 1000:
        errors["deskripsi"] = "Deskripsi maksimal 1000 karakter."
    clean["deskripsi"] = deskripsi

    return clean, errors, warnings


def validate_password_change(old: str, new: str, confirm: str) -> str | None:
    """Mengembalikan pesan kesalahan, atau None bila valid."""
    if not old or not new or not confirm:
        return "Semua kolom wajib diisi."
    if len(new) < 6:
        return "Password baru minimal 6 karakter."
    if new != confirm:
        return "Konfirmasi password tidak sama."
    if new == old:
        return "Password baru harus berbeda dari password lama."
    return None

"""Data demonstrasi. SEMUA baris diberi label DATA DEMO dan flag is_demo = 1.

Koordinat di sini hanya perkiraan di sekitar pusat Kota Kisaran untuk menguji tampilan peta.
Data ini BUKAN data UMKM nyata dan dapat dihapus kapan saja dari Dashboard.
"""
from database.db import DataError

DEMO_NOTE = "DATA DEMO - bukan data UMKM nyata. Koordinat hanya perkiraan untuk uji tampilan peta."

# (nama, kategori, kecamatan, latitude, longitude)
_DEMO = [
    ("[DEMO] Warung Makan Contoh", "Kuliner", "Kisaran Barat", 2.9850, 99.6140),
    ("[DEMO] Toko Kelontong Contoh", "Perdagangan", "Kisaran Timur", 2.9815, 99.6200),
    ("[DEMO] Butik Contoh", "Fashion", "Kisaran Barat", 2.9790, 99.6120),
    ("[DEMO] Kerajinan Anyaman Contoh", "Kerajinan", "Kisaran Timur", 2.9870, 99.6230),
    ("[DEMO] Jasa Fotokopi Contoh", "Jasa", "Kisaran Timur", 2.9840, 99.6180),
    ("[DEMO] Kebun Sayur Contoh", "Pertanian", "Kisaran Timur", 2.9760, 99.6250),
    ("[DEMO] Kedai Kopi Contoh", "Kuliner", "Kisaran Barat", 2.9880, 99.6100),
    ("[DEMO] Laundry Contoh", "Jasa", "Kisaran Barat", 2.9805, 99.6160),
]


def load_demo(ctx) -> int:
    """Muat data demo. Mengembalikan jumlah baris yang ditambahkan."""
    if ctx.umkm.count_demo() > 0:
        raise DataError("Data demo sudah dimuat. Hapus dahulu bila ingin memuat ulang.")
    kategori = {k["nama"].lower(): k["id"] for k in ctx.kategori.all()}
    added = 0
    for nama, kat, kec, lat, lon in _DEMO:
        kat_id = kategori.get(kat.lower())
        if kat_id is None:
            continue
        wil = ctx.wilayah.find(kec, "")
        wil_id = wil["id"] if wil else ctx.wilayah.add(kec, "")
        ctx.umkm.create({
            "nama_usaha": nama, "nama_pemilik": "Pemilik Demo", "kategori_id": kat_id,
            "wilayah_id": wil_id, "alamat": "Alamat contoh (DATA DEMO)", "nomor_telepon": "",
            "tahun_berdiri": None, "latitude": lat, "longitude": lon,
            "deskripsi": DEMO_NOTE, "is_demo": 1,
        })
        added += 1
    return added

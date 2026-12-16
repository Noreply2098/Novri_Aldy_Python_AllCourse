"""Data awal: 10 kriteria dan aturan konversi skor (skala 1-5).

Arah skor:
- Benefit: skor tinggi = lebih membutuhkan = lebih diprioritaskan.
- Cost   : skor tinggi = beban/kemampuan ekonomi lebih tinggi = kurang diprioritaskan.
"""

KRITERIA_AWAL = [
    {"kode": "C1", "nama": "Umur", "bobot": 10, "atribut": "benefit"},
    {"kode": "C2", "nama": "Pekerjaan", "bobot": 10, "atribut": "benefit"},
    {"kode": "C3", "nama": "Pendapatan", "bobot": 15, "atribut": "cost"},
    {"kode": "C4", "nama": "Jumlah Tanggungan", "bobot": 10, "atribut": "benefit"},
    {"kode": "C5", "nama": "Status Perkawinan", "bobot": 5, "atribut": "benefit"},
    {"kode": "C6", "nama": "Desil", "bobot": 15, "atribut": "cost"},
    {"kode": "C7", "nama": "Kondisi Tempat Tinggal", "bobot": 15, "atribut": "benefit"},
    {"kode": "C8", "nama": "Tingkat Pendidikan", "bobot": 5, "atribut": "benefit"},
    {"kode": "C9", "nama": "Disabilitas", "bobot": 5, "atribut": "benefit"},
    {"kode": "C10", "nama": "Aset", "bobot": 10, "atribut": "cost"},
]


def _kat(pasangan):
    return [{"kategori": k, "skor": s} for k, s in pasangan]


KONVERSI_AWAL = {
    # Umur kepala rumah tangga: kerentanan, bukan sekadar makin tua makin tinggi.
    "C1": {"tipe": "rentang", "satuan": "tahun", "aturan": [
        {"min": 0, "max": 25, "skor": 3},    # KRT sangat muda, belum mapan
        {"min": 25, "max": 50, "skor": 1},   # usia produktif
        {"min": 50, "max": 60, "skor": 2},   # menjelang lansia
        {"min": 60, "max": 70, "skor": 4},   # lansia
        {"min": 70, "max": None, "skor": 5},  # lansia rentan
    ]},
    "C2": {"tipe": "kategori", "aturan": _kat([
        ("Tidak bekerja", 5), ("Pekerja informal", 4), ("Buruh", 3),
        ("Karyawan tetap", 2), ("Pengusaha mapan", 1)])},
    # Cost: pendapatan lebih tinggi -> skor lebih tinggi.
    "C3": {"tipe": "rentang", "satuan": "Rp/bulan", "aturan": [
        {"min": 0, "max": 1000000, "skor": 1},
        {"min": 1000000, "max": 2000000, "skor": 2},
        {"min": 2000000, "max": 3000000, "skor": 3},
        {"min": 3000000, "max": 5000000, "skor": 4},
        {"min": 5000000, "max": None, "skor": 5},
    ]},
    "C4": {"tipe": "rentang", "satuan": "orang", "aturan": [
        {"min": 0, "max": 1, "skor": 1},
        {"min": 1, "max": 2, "skor": 2},
        {"min": 2, "max": 3, "skor": 3},
        {"min": 3, "max": 5, "skor": 4},
        {"min": 5, "max": None, "skor": 5},
    ]},
    "C5": {"tipe": "kategori", "aturan": _kat([
        ("Cerai mati", 5), ("Cerai hidup", 4), ("Kawin", 3), ("Belum kawin", 2)])},
    # Cost: desil lebih tinggi (lebih sejahtera) -> skor lebih tinggi.
    "C6": {"tipe": "rentang", "satuan": "desil 1-10", "aturan": [
        {"min": 1, "max": 3, "skor": 1},
        {"min": 3, "max": 5, "skor": 2},
        {"min": 5, "max": 7, "skor": 3},
        {"min": 7, "max": 9, "skor": 4},
        {"min": 9, "max": 11, "skor": 5},
    ]},
    "C7": {"tipe": "kategori", "aturan": _kat([
        ("Tidak layak", 5), ("Kurang layak", 4), ("Sederhana", 3),
        ("Layak", 2), ("Sangat layak", 1)])},
    "C8": {"tipe": "kategori", "aturan": _kat([
        ("Tidak sekolah", 5), ("SD", 4), ("SMP", 3), ("SMA/SMK", 2), ("Perguruan tinggi", 1)])},
    # Skor mengikuti kebutuhan dukungan; tanpa disabilitas = skor terendah.
    "C9": {"tipe": "kategori", "aturan": _kat([
        ("Tidak ada", 1), ("Ringan", 2), ("Sedang", 3), ("Berat", 4),
        ("Sangat berat (butuh pendamping)", 5)])},
    # Cost: aset lebih banyak -> skor lebih tinggi.
    "C10": {"tipe": "kategori", "aturan": _kat([
        ("Tidak memiliki aset", 1), ("Aset kecil (alat kerja/ternak kecil)", 2),
        ("Sepeda motor", 3), ("Tanah/lahan kecil", 4), ("Mobil atau aset besar", 5)])},
}

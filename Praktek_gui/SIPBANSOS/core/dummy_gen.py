"""Generator data dummy sintetis (bukan identitas nyata).

Kategori diambil dari aturan konversi yang aktif. Nilai dibuat saling
berkaitan secara wajar: tingkat ekonomi rumah tangga menentukan desil,
pendapatan, pekerjaan, kondisi rumah, dan aset.
"""
import random

NAMA_DEPAN = ["Budi", "Siti", "Agus", "Dewi", "Rahmat", "Sri", "Joko", "Ani", "Hendra", "Rina",
              "Bambang", "Yuni", "Slamet", "Wati", "Dedi", "Nur", "Eko", "Lestari", "Rudi", "Fitri",
              "Ahmad", "Sari", "Hadi", "Ratna", "Tono", "Maya", "Iwan", "Indah", "Darmawan", "Ayu",
              "Sutrisno", "Mariani", "Yanto", "Kartini", "Rizal", "Halimah", "Asep", "Nining", "Ujang", "Rosmini"]
NAMA_BELAKANG = ["Santoso", "Lestari", "Wijaya", "Hasibuan", "Siregar", "Nasution", "Purba", "Saragih",
                 "Simanjuntak", "Lubis", "Harahap", "Pratama", "Hidayat", "Saputra", "Kurniawan",
                 "Rahayu", "Susanti", "Setiawan", "Sitorus", "Damanik", "Ginting", "Tarigan", "Sembiring"]


def _pilih_skor(r, aturan, target, sebaran=1):
    """Pilih aturan yang skornya dekat target (1-5) dengan sedikit acak."""
    t = max(1, min(5, target + r.randint(-sebaran, sebaran)))
    kandidat = sorted(aturan, key=lambda a: (abs(float(a["skor"]) - t), r.random()))
    return kandidat[0]


def _nilai_rentang(r, a, batas_atas_default, bulat=True, kelipatan=1):
    mn = float(a["min"])
    mx = float(a["max"]) if a.get("max") is not None else max(mn * 1.6, mn + batas_atas_default)
    if bulat:
        lo, hi = int(mn), int(mx) - 1
        if hi < lo:
            hi = lo
        x = r.randint(lo, hi)
        return int(round(x / kelipatan) * kelipatan) if kelipatan > 1 else x
    return round(r.uniform(mn, mx), 2)


def buat_dummy(jumlah, kriteria, konversi, id_terpakai, seed=None):
    r = random.Random(seed)
    nama_terpakai = set()
    hasil = []
    nomor = 1
    for _ in range(jumlah):
        while f"A{nomor:03d}" in id_terpakai:
            nomor += 1
        aid = f"A{nomor:03d}"
        id_terpakai.add(aid)
        nomor += 1

        while True:
            nama = f"{r.choice(NAMA_DEPAN)} {r.choice(NAMA_BELAKANG)}"
            if nama not in nama_terpakai:
                nama_terpakai.add(nama)
                break

        # tingkat ekonomi 1 (sangat miskin) .. 5 (mampu)
        eko = r.choices([1, 2, 3, 4, 5], weights=[3, 3, 2, 1.5, 1])[0]
        nilai = {}
        for k in kriteria:
            kv = konversi.get(k["kode"], {})
            aturan = kv.get("aturan", [])
            if not aturan:
                continue
            nm = k["nama"].strip().lower()
            if nm == "desil":
                lo = {1: 1, 2: 2, 3: 4, 4: 6, 5: 8}[eko]
                nilai[k["kode"]] = r.randint(lo, min(10, lo + 2))
                continue
            # arah: untuk benefit, miskin -> skor tinggi; untuk cost, miskin -> skor rendah
            if nm in ("pekerjaan", "kondisi tempat tinggal", "tingkat pendidikan"):
                target = 6 - eko
            elif nm in ("pendapatan", "aset"):
                target = eko
            else:
                target = r.randint(1, 5)
            a = _pilih_skor(r, aturan, target)
            if kv.get("tipe") == "kategori":
                nilai[k["kode"]] = a["kategori"]
            elif nm == "pendapatan":
                nilai[k["kode"]] = _nilai_rentang(r, a, 3000000, kelipatan=50000)
            elif nm == "umur":
                nilai[k["kode"]] = max(18, _nilai_rentang(r, a, 15))
            else:
                nilai[k["kode"]] = _nilai_rentang(r, a, 3)
        hasil.append({"id": aid, "nama": nama, "nilai": nilai, "dummy": True})
    return hasil

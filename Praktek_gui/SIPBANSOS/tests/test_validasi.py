import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import validasi as v  # noqa: E402
from core.defaults import KONVERSI_AWAL, KRITERIA_AWAL  # noqa: E402
from core.dummy_gen import buat_dummy  # noqa: E402
from core.saw import hitung_saw  # noqa: E402
from services.auth import buat_hash, verifikasi  # noqa: E402
from services.storage import Storage  # noqa: E402


class TestKriteria(unittest.TestCase):
    def test_total_awal_100(self):
        self.assertTrue(v.bobot_valid(KRITERIA_AWAL))

    def test_kode_ganda(self):
        self.assertIn("sudah digunakan", v.validasi_kriteria("C1", "Baru", 5, "benefit", KRITERIA_AWAL))

    def test_bobot_negatif(self):
        self.assertIn("negatif", v.validasi_kriteria("C11", "Baru", -1, "benefit", KRITERIA_AWAL))

    def test_valid(self):
        self.assertIsNone(v.validasi_kriteria("C11", "Baru", 5, "cost", KRITERIA_AWAL))

    def test_edit_kode_sendiri(self):
        self.assertIsNone(v.validasi_kriteria("C1", "Umur", 12, "benefit", KRITERIA_AWAL, kode_lama="C1"))


class TestAlternatif(unittest.TestCase):
    def data(self, **ubah):
        nilai = {"C1": 45, "C2": "Buruh", "C3": 1500000, "C4": 3, "C5": "Kawin", "C6": 2,
                 "C7": "Sederhana", "C8": "SD", "C9": "Tidak ada", "C10": "Sepeda motor"}
        nilai.update(ubah)
        return {"id": "A100", "nama": "Uji", "nilai": nilai}

    def cek(self, d, semua=()):
        return v.validasi_alternatif(d, KRITERIA_AWAL, KONVERSI_AWAL, list(semua))

    def test_valid(self):
        self.assertIsNone(self.cek(self.data()))

    def test_umur_negatif(self):
        self.assertIsNotNone(self.cek(self.data(C1=-5)))

    def test_pendapatan_negatif(self):
        self.assertIsNotNone(self.cek(self.data(C3=-1)))

    def test_desil_di_luar_rentang(self):
        self.assertIn("Desil", self.cek(self.data(C6=11)))
        self.assertIn("Desil", self.cek(self.data(C6=0)))

    def test_wajib_isi(self):
        self.assertIn("wajib", self.cek(self.data(C2="")))

    def test_id_ganda(self):
        self.assertIn("sudah digunakan", self.cek(self.data(), semua=[{"id": "A100"}]))


class TestKonversiValidasi(unittest.TestCase):
    def test_skor(self):
        self.assertIsNone(v.validasi_skor(3))
        self.assertIsNotNone(v.validasi_skor(0))
        self.assertIsNotNone(v.validasi_skor(6))
        self.assertIsNotNone(v.validasi_skor(2.5))

    def test_rentang_tabrakan(self):
        lain = [{"min": 0, "max": 10}]
        self.assertIsNotNone(v.validasi_rentang(5, 20, lain))
        self.assertIsNone(v.validasi_rentang(10, 20, lain))


class TestDummyDanStorage(unittest.TestCase):
    def test_dummy_valid_dan_bervariasi(self):
        data = buat_dummy(20, KRITERIA_AWAL, KONVERSI_AWAL, set(), seed=1)
        self.assertEqual(len({d["id"] for d in data}), 20)
        for d in data:
            self.assertIsNone(v.validasi_alternatif(d, KRITERIA_AWAL, KONVERSI_AWAL, []), d)
        h = hitung_saw(data, KRITERIA_AWAL, KONVERSI_AWAL)
        self.assertGreater(len(set(round(x, 6) for x in h["V"])), 5)

    def test_storage_kedaluwarsa_dan_file_rusak(self):
        with tempfile.TemporaryDirectory() as d:
            s = Storage(d)
            self.assertEqual(s.periksa_semua(), [])
            h = hitung_saw(s.alternatif, s.kriteria, s.konversi, fingerprint=s.fingerprint())
            s.simpan_hasil(h)
            self.assertEqual(s.status_hasil(), "valid")
            alt = s.alternatif
            alt[0]["nama"] = "Diubah"
            s.simpan_alternatif(alt)
            self.assertEqual(s.status_hasil(), "kedaluwarsa")
            self.assertIsNone(s.hasil_valid())
            # file rusak
            with open(s.path("kriteria"), "w") as f:
                f.write("{rusak")
            s2 = Storage(d)
            rusak = s2.periksa_semua()
            self.assertEqual([r[0] for r in rusak], ["kriteria"])
            s2.pulihkan("kriteria")
            self.assertEqual(s2.periksa_semua(), [])
            self.assertTrue(any(f.startswith("kriteria.json.rusak") for f in os.listdir(d)))

    def test_hapus_dummy_tidak_hapus_manual(self):
        data = buat_dummy(5, KRITERIA_AWAL, KONVERSI_AWAL, set(), seed=2)
        data.append({"id": "A900", "nama": "Manual", "nilai": {}, "dummy": False})
        sisa = [a for a in data if not a.get("dummy")]
        self.assertEqual([a["id"] for a in sisa], ["A900"])


class TestAuth(unittest.TestCase):
    def test_login(self):
        users = [dict(username="admin", **buat_hash("admin123"))]
        self.assertIsNotNone(verifikasi("admin", "admin123", users))
        self.assertIsNone(verifikasi("admin", "salah", users))
        self.assertIsNone(verifikasi("tidakada", "admin123", users))
        self.assertNotIn("admin123", str(users))


if __name__ == "__main__":
    unittest.main(verbosity=2)

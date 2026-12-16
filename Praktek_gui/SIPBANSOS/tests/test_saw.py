"""Uji algoritma SAW dengan contoh kecil yang dapat dihitung manual.

Contoh manual (2 kriteria, 3 alternatif):
  C1 Benefit, bobot 60%  | C2 Cost, bobot 40%
  A1: X=(5,2)  A2: X=(3,1)  A3: X=(4,4)
  Normalisasi C1 (max=5): 1.0, 0.6, 0.8
  Normalisasi C2 (min=1): 0.5, 1.0, 0.25
  V1 = 0.6*1.0 + 0.4*0.5  = 0.80
  V2 = 0.6*0.6 + 0.4*1.0  = 0.76
  V3 = 0.6*0.8 + 0.4*0.25 = 0.58
  Ranking: A1, A2, A3
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.normalisasi import normalisasi  # noqa: E402
from core.saw import SAWError, hitung_saw, status_prioritas  # noqa: E402
from core.scoring import KonversiError, konversi_nilai  # noqa: E402

KAT = {"tipe": "kategori", "aturan": [{"kategori": str(i), "skor": i} for i in range(1, 6)]}
KRITERIA = [
    {"kode": "C1", "nama": "Kondisi", "bobot": 60, "atribut": "benefit"},
    {"kode": "C2", "nama": "Pendapatan", "bobot": 40, "atribut": "cost"},
]
KONVERSI = {"C1": KAT, "C2": KAT}


def alt(aid, c1, c2):
    return {"id": aid, "nama": f"Nama {aid}", "nilai": {"C1": str(c1), "C2": str(c2)}}


ALT = [alt("A001", 5, 2), alt("A002", 3, 1), alt("A003", 4, 4)]


class TestNormalisasi(unittest.TestCase):
    def test_benefit(self):
        R, acuan = normalisasi([[5], [3], [4]], ["benefit"])
        np.testing.assert_allclose(R[:, 0], [1.0, 0.6, 0.8])
        self.assertEqual(acuan[0], 5)

    def test_cost(self):
        R, acuan = normalisasi([[2], [1], [4]], ["cost"])
        np.testing.assert_allclose(R[:, 0], [0.5, 1.0, 0.25])
        self.assertEqual(acuan[0], 1)

    def test_nilai_sama_semua(self):
        R, _ = normalisasi([[3, 2], [3, 2]], ["benefit", "cost"])
        np.testing.assert_allclose(R, np.ones((2, 2)))

    def test_tolak_nol_dan_kosong(self):
        with self.assertRaises(ValueError):
            normalisasi([[0], [2]], ["cost"])
        with self.assertRaises(ValueError):
            normalisasi([[np.nan], [2]], ["benefit"])


class TestSAW(unittest.TestCase):
    def setUp(self):
        self.h = hitung_saw(ALT, KRITERIA, KONVERSI, fingerprint="x")

    def test_matriks_keputusan(self):
        self.assertEqual(self.h["X"], [[5, 2], [3, 1], [4, 4]])

    def test_matriks_terbobot(self):
        np.testing.assert_allclose(self.h["Y"], [[0.6, 0.2], [0.36, 0.4], [0.48, 0.1]])

    def test_nilai_preferensi(self):
        np.testing.assert_allclose(self.h["V"], [0.80, 0.76, 0.58])

    def test_ranking(self):
        self.assertEqual([r["id"] for r in self.h["ranking"]], ["A001", "A002", "A003"])
        self.assertEqual([r["rank"] for r in self.h["ranking"]], [1, 2, 3])

    def test_status_kuota(self):
        self.assertEqual(status_prioritas(2, 2), "Prioritas")
        self.assertEqual(status_prioritas(3, 2), "Cadangan")

    def test_tie_break_desil_lalu_id(self):
        krit = [{"kode": "C1", "nama": "Kondisi", "bobot": 50, "atribut": "benefit"},
                {"kode": "C6", "nama": "Desil", "bobot": 50, "atribut": "cost"}]
        des = {"tipe": "rentang", "aturan": [{"min": 1, "max": 6, "skor": 1}, {"min": 6, "max": 11, "skor": 2}]}
        data = [{"id": "A001", "nama": "a", "nilai": {"C1": "3", "C6": 4}},
                {"id": "A002", "nama": "b", "nilai": {"C1": "3", "C6": 2}},
                {"id": "A003", "nama": "c", "nilai": {"C1": "3", "C6": 2}}]
        h = hitung_saw(data, krit, {"C1": KAT, "C6": des})
        self.assertEqual([r["id"] for r in h["ranking"]], ["A002", "A003", "A001"])

    def test_bobot_bukan_100(self):
        krit = [dict(KRITERIA[0], bobot=50), KRITERIA[1]]
        with self.assertRaises(SAWError):
            hitung_saw(ALT, krit, KONVERSI)

    def test_data_kosong(self):
        with self.assertRaises(SAWError):
            hitung_saw([], KRITERIA, KONVERSI)

    def test_nilai_kosong_tidak_dianggap_nol(self):
        data = [alt("A001", 5, 2), {"id": "A002", "nama": "x", "nilai": {"C1": "3"}}]
        with self.assertRaises(SAWError) as cm:
            hitung_saw(data, KRITERIA, KONVERSI)
        self.assertIn("A002", str(cm.exception))

    def test_tanpa_angka_manual(self):
        """Ubah data -> ranking ikut berubah; hasil tidak dikunci."""
        data = [alt("A001", 1, 5), alt("A002", 3, 1), alt("A003", 4, 4)]
        h = hitung_saw(data, KRITERIA, KONVERSI)
        self.assertEqual(h["ranking"][0]["id"], "A002")


class TestDataFrame(unittest.TestCase):
    def test_dataframe_normalisasi(self):
        from core.saw import ke_dataframe
        df = ke_dataframe(hitung_saw(ALT, KRITERIA, KONVERSI), "R")
        self.assertEqual(list(df.columns), ["Nama", "C1", "C2"])
        self.assertAlmostEqual(df.loc["A003", "C2"], 0.25)


class TestKonversi(unittest.TestCase):
    def test_kategori(self):
        self.assertEqual(konversi_nilai("3", KAT), 3)
        with self.assertRaises(KonversiError):
            konversi_nilai("9", KAT)

    def test_rentang_batas(self):
        kv = {"tipe": "rentang", "aturan": [{"min": 0, "max": 1000000, "skor": 1},
                                            {"min": 1000000, "max": None, "skor": 5}]}
        self.assertEqual(konversi_nilai(999999, kv), 1)
        self.assertEqual(konversi_nilai(1000000, kv), 5)
        self.assertEqual(konversi_nilai(50000000, kv), 5)

    def test_kosong(self):
        with self.assertRaises(KonversiError):
            konversi_nilai("", KAT)
        with self.assertRaises(KonversiError):
            konversi_nilai(None, KAT)


if __name__ == "__main__":
    unittest.main(verbosity=2)

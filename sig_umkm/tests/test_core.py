"""Tes otomatis lapisan non-GUI.  Jalankan:  python -m unittest discover -s tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import DataError, Database
from database.repositories import (KategoriRepository, StatsRepository, UmkmRepository,
                                   UserRepository, WilayahRepository)
from database.security import hash_password, verify_password
from modules import demo_data, report_service
from modules.auth_service import AuthService
from modules.context import AppContext
from modules.map_service import MapService
from modules.validators import validate_password_change, validate_umkm


def make_ctx(tmp: Path) -> AppContext:
    db = Database(tmp / "test.db")
    db.initialize()
    users = UserRepository(db)
    kat = KategoriRepository(db)
    return AppContext(db=db, users=users, kategori=kat, wilayah=WilayahRepository(db),
                      umkm=UmkmRepository(db), stats=StatsRepository(db),
                      auth=AuthService(users), map_service=MapService(kat))


def sample(ctx, nama="Warung Bu Sari", kat="Kuliner", kec="Kisaran Barat", lat=2.98, lon=99.61):
    kid = next(k["id"] for k in ctx.kategori.all() if k["nama"] == kat)
    return ctx.umkm.create({
        "nama_usaha": nama, "nama_pemilik": "Sari", "kategori_id": kid,
        "wilayah_id": ctx.wilayah.find(kec, "")["id"], "alamat": "Jl. Contoh 1",
        "nomor_telepon": "0812345678", "tahun_berdiri": 2015, "latitude": lat,
        "longitude": lon, "deskripsi": "=SUM(1+1)"})


class CoreTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.ctx = make_ctx(self.tmp)

    def tearDown(self):
        self._tmp.cleanup()

    # --- database & auth
    def test_seed_and_persistence(self):
        self.assertEqual(len(self.ctx.kategori.all()), 7)
        self.assertEqual(self.ctx.wilayah.kecamatan_list(), ["Kisaran Barat", "Kisaran Timur"])
        sample(self.ctx)
        reopened = make_ctx(self.tmp)            # "tutup lalu buka aplikasi"
        self.assertEqual(len(reopened.umkm.search()), 1)
        self.assertEqual(len(reopened.kategori.all()), 7)   # seed tidak berulang

    def test_password_hash_and_login(self):
        h = hash_password("rahasia")
        self.assertNotIn("rahasia", h)
        self.assertTrue(verify_password("rahasia", h))
        self.assertFalse(verify_password("salah", h))
        self.assertIsNotNone(self.ctx.auth.login("admin", "admin123"))
        self.assertIsNone(self.ctx.auth.login("admin", "salah"))
        self.assertIsNone(self.ctx.auth.login("tidakada", "x"))
        self.assertTrue(self.ctx.auth.default_admin_active())
        user = self.ctx.auth.login("admin", "admin123")
        self.ctx.auth.change_password(user["id"], "admin123", "barubaru", "barubaru")
        self.assertIsNone(self.ctx.auth.login("admin", "admin123"))
        self.assertIsNotNone(self.ctx.auth.login("admin", "barubaru"))
        self.assertFalse(self.ctx.auth.default_admin_active())
        with self.assertRaises(DataError):
            self.ctx.auth.change_password(user["id"], "salah", "xxxxxx", "xxxxxx")

    # --- CRUD
    def test_umkm_crud_and_filters(self):
        a = sample(self.ctx, "Warung Bu Sari")
        sample(self.ctx, "Toko Maju", "Perdagangan", "Kisaran Timur", None, None)
        self.assertEqual(self.ctx.umkm.get(a)["kode"], f"UMKM-{a:04d}")
        self.assertEqual(len(self.ctx.umkm.search("warung")), 1)
        self.assertEqual(len(self.ctx.umkm.search("100%")), 0)       # % tidak jadi wildcard
        self.assertEqual(len(self.ctx.umkm.search(kecamatan="Kisaran Timur")), 1)
        self.assertEqual(len(self.ctx.umkm.search(only_coords=True)), 1)
        kid = next(k["id"] for k in self.ctx.kategori.all() if k["nama"] == "Kuliner")
        self.assertEqual(len(self.ctx.umkm.search(kategori_id=kid)), 1)
        row = dict(self.ctx.umkm.get(a)); row["nama_usaha"] = "Warung Baru"
        self.ctx.umkm.update(a, row)
        self.assertEqual(self.ctx.umkm.get(a)["nama_usaha"], "Warung Baru")
        self.ctx.umkm.delete(a)
        self.assertIsNone(self.ctx.umkm.get(a))

    def test_referential_integrity(self):
        sample(self.ctx)
        kuliner = next(k for k in self.ctx.kategori.all() if k["nama"] == "Kuliner")
        with self.assertRaises(DataError):
            self.ctx.kategori.delete(kuliner["id"])
        with self.assertRaises(DataError):
            self.ctx.wilayah.delete(self.ctx.wilayah.find("Kisaran Barat", "")["id"])
        with self.assertRaises(DataError):
            self.ctx.kategori.add("kuliner", "red")                  # duplikat (tidak peka huruf)
        new_id = self.ctx.kategori.add("Pendidikan", "pink")         # tambah kategori oleh admin
        self.ctx.kategori.delete(new_id)

    def test_stats(self):
        sample(self.ctx); sample(self.ctx, "B", "Jasa", "Kisaran Timur", None, None)
        t = self.ctx.stats.totals()
        self.assertEqual((t["total_umkm"], t["total_kategori"], t["total_kecamatan"], t["total_berkoordinat"]),
                         (2, 7, 2, 1))
        self.assertEqual(sum(r["jumlah"] for r in self.ctx.stats.by_kategori()), 2)
        self.assertEqual(len(self.ctx.stats.latest(5)), 2)

    # --- validasi
    def test_validators(self):
        base = {"nama_usaha": "Warung", "nama_pemilik": "Sari", "kategori_id": 1, "wilayah_id": 1}
        clean, err, warn = validate_umkm({**base, "latitude": "2,98", "longitude": "99.61"})
        self.assertEqual((err, warn, clean["latitude"]), ({}, [], 2.98))
        self.assertIn("latitude", validate_umkm({**base, "latitude": "95", "longitude": "99"})[1])
        self.assertIn("longitude", validate_umkm({**base, "latitude": "2", "longitude": "181"})[1])
        self.assertIn("latitude", validate_umkm({**base, "latitude": "abc", "longitude": "99"})[1])
        self.assertIn("latitude", validate_umkm({**base, "latitude": "2"})[1])      # hanya satu terisi
        self.assertTrue(validate_umkm({**base, "latitude": "-6.2", "longitude": "106.8"})[2])  # di luar Asahan
        self.assertIn("nama_usaha", validate_umkm({**base, "nama_usaha": " "})[1])
        self.assertIn("nomor_telepon", validate_umkm({**base, "nomor_telepon": "12ab"})[1])
        self.assertIn("tahun_berdiri", validate_umkm({**base, "tahun_berdiri": "1800"})[1])
        self.assertIn("kategori_id", validate_umkm({**base, "kategori_id": None})[1])
        self.assertIsNotNone(validate_password_change("a", "abc", "abc"))
        self.assertIsNone(validate_password_change("lama", "baru123", "baru123"))

    # --- demo
    def test_demo_data(self):
        n = demo_data.load_demo(self.ctx)
        self.assertEqual(n, 8)
        rows = self.ctx.umkm.search()
        self.assertTrue(all(r["is_demo"] and "DEMO" in r["nama_usaha"] for r in rows))
        with self.assertRaises(DataError):
            demo_data.load_demo(self.ctx)
        sample(self.ctx, "Usaha Nyata")
        self.assertEqual(self.ctx.umkm.delete_demo(), 8)
        self.assertEqual([r["nama_usaha"] for r in self.ctx.umkm.search()], ["Usaha Nyata"])

    # --- laporan
    def test_reports(self):
        demo_data.load_demo(self.ctx)
        sample(self.ctx, "Usaha Nyata")
        rows = self.ctx.umkm.search()
        kats = [k["nama"] for k in self.ctx.kategori.all()]
        kecs = self.ctx.wilayah.kecamatan_list()
        rk, rc = report_service.compute_rekap(rows, kats, "kategori"), report_service.compute_rekap(rows, kecs, "kecamatan")
        self.assertEqual(sum(j for _, j, _ in rk), len(rows))
        self.assertAlmostEqual(sum(p for _, _, p in rc), 100.0, places=5)
        desc = report_service.filter_description(None, None)
        xlsx = report_service.export_excel(self.tmp / "l.xlsx", rows, rk, rc, desc, "Tester")
        import openpyxl
        wb = openpyxl.load_workbook(xlsx)
        self.assertEqual(wb.sheetnames, ["Ringkasan", "Data UMKM", "Rekap Kategori", "Rekap Kecamatan"])
        ws = wb["Data UMKM"]
        self.assertEqual(ws.max_row, len(rows) + 1)
        deskripsi = [c.value for c in ws["L"][1:]]
        self.assertIn("=SUM(1+1)", deskripsi)                      # tetap teks, bukan rumus
        self.assertTrue(all(c.data_type != "f" for row in ws.iter_rows() for c in row))
        warna = {k["nama"]: k["warna"] for k in self.ctx.kategori.all()}
        pdf = report_service.export_pdf(self.tmp / "l.pdf", rows, rk, rc, desc, "Tester", warna)
        self.assertEqual(pdf.read_bytes()[:4], b"%PDF")
        self.assertGreater(pdf.stat().st_size, 3000)
        empty = report_service.export_pdf(self.tmp / "e.pdf", [], [], [], desc, "T", {})  # data kosong
        self.assertEqual(empty.read_bytes()[:4], b"%PDF")

    # --- peta (jalur tanpa folium / tanpa internet)
    def test_map_fallback_html(self):
        sample(self.ctx, "Warung <b>XSS</b>")
        rows = [dict(r) for r in self.ctx.umkm.search()]
        out = self.ctx.map_service.build(rows, online=False, path=self.tmp / "peta.html")
        text = out.read_text(encoding="utf-8")
        self.assertIn("tidak dapat ditampilkan", text)
        self.assertIn("&lt;b&gt;XSS", text)                         # ter-escape
        self.assertIn("2.980000, 99.610000", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)

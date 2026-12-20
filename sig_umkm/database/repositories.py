"""Akses data (CRUD & statistik) untuk semua tabel."""
import sqlite3
from contextlib import closing

from database.db import DataError, Database, translate_integrity_error
from database.security import hash_password


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class UserRepository:
    def __init__(self, db: Database):
        self.db = db

    def get_by_username(self, username: str):
        return self.db.query_one("SELECT * FROM users WHERE username = ?", (username,))

    def get(self, user_id: int):
        return self.db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))

    def create(self, username: str, password: str, nama_lengkap: str = "", role: str = "operator") -> int:
        return self.db.execute(
            "INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (?,?,?,?)",
            (username, hash_password(password), nama_lengkap, role),
        )

    def update_password(self, user_id: int, new_password: str) -> None:
        self.db.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id)
        )


class KategoriRepository:
    def __init__(self, db: Database):
        self.db = db

    def all(self):
        return self.db.query(
            """SELECT k.*, (SELECT COUNT(*) FROM umkm u WHERE u.kategori_id = k.id) AS jumlah
               FROM kategori k ORDER BY k.nama COLLATE NOCASE"""
        )

    def add(self, nama: str, warna: str) -> int:
        return self.db.execute("INSERT INTO kategori (nama, warna) VALUES (?, ?)", (nama, warna))

    def update(self, kategori_id: int, nama: str, warna: str) -> None:
        self.db.execute(
            "UPDATE kategori SET nama = ?, warna = ? WHERE id = ?", (nama, warna, kategori_id)
        )

    def delete(self, kategori_id: int) -> None:
        self.db.execute("DELETE FROM kategori WHERE id = ?", (kategori_id,))


class WilayahRepository:
    def __init__(self, db: Database):
        self.db = db

    def all(self):
        return self.db.query(
            """SELECT w.*, (SELECT COUNT(*) FROM umkm u WHERE u.wilayah_id = w.id) AS jumlah
               FROM wilayah w ORDER BY w.kecamatan COLLATE NOCASE, w.kelurahan COLLATE NOCASE"""
        )

    def kecamatan_list(self) -> list[str]:
        rows = self.db.query(
            "SELECT DISTINCT kecamatan FROM wilayah ORDER BY kecamatan COLLATE NOCASE"
        )
        return [r["kecamatan"] for r in rows]

    def add(self, kecamatan: str, kelurahan: str = "") -> int:
        return self.db.execute(
            "INSERT INTO wilayah (kecamatan, kelurahan) VALUES (?, ?)", (kecamatan, kelurahan)
        )

    def update(self, wilayah_id: int, kecamatan: str, kelurahan: str = "") -> None:
        self.db.execute(
            "UPDATE wilayah SET kecamatan = ?, kelurahan = ? WHERE id = ?",
            (kecamatan, kelurahan, wilayah_id),
        )

    def delete(self, wilayah_id: int) -> None:
        self.db.execute("DELETE FROM wilayah WHERE id = ?", (wilayah_id,))

    def find(self, kecamatan: str, kelurahan: str = ""):
        return self.db.query_one(
            "SELECT * FROM wilayah WHERE kecamatan = ? AND kelurahan = ?", (kecamatan, kelurahan)
        )


UMKM_SELECT = """
SELECT u.*, k.nama AS kategori, k.warna AS warna, w.kecamatan AS kecamatan, w.kelurahan AS kelurahan
FROM umkm u
JOIN kategori k ON k.id = u.kategori_id
JOIN wilayah  w ON w.id = u.wilayah_id
"""

_UMKM_COLS = (
    "nama_usaha", "nama_pemilik", "kategori_id", "wilayah_id", "alamat",
    "nomor_telepon", "tahun_berdiri", "latitude", "longitude", "deskripsi",
)


class UmkmRepository:
    def __init__(self, db: Database):
        self.db = db

    def search(self, keyword: str = "", kategori_id=None, kecamatan=None, only_coords: bool = False):
        sql = UMKM_SELECT + " WHERE 1 = 1"
        params: list = []
        if keyword and keyword.strip():
            sql += " AND u.nama_usaha LIKE ? ESCAPE '\\'"
            params.append(f"%{_escape_like(keyword.strip())}%")
        if kategori_id:
            sql += " AND u.kategori_id = ?"
            params.append(kategori_id)
        if kecamatan:
            sql += " AND w.kecamatan = ? COLLATE NOCASE"
            params.append(kecamatan)
        if only_coords:
            sql += " AND u.latitude IS NOT NULL AND u.longitude IS NOT NULL"
        sql += " ORDER BY u.nama_usaha COLLATE NOCASE"
        return self.db.query(sql, params)

    def get(self, umkm_id: int):
        return self.db.query_one(UMKM_SELECT + " WHERE u.id = ?", (umkm_id,))

    def create(self, data: dict) -> int:
        values = [data.get(c) for c in _UMKM_COLS]
        values += [1 if data.get("is_demo") else 0]
        try:
            with closing(self.db.connect()) as conn, conn:
                cur = conn.execute(
                    f"INSERT INTO umkm ({', '.join(_UMKM_COLS)}, is_demo) "
                    f"VALUES ({', '.join('?' * (len(_UMKM_COLS) + 1))})",
                    values,
                )
                new_id = cur.lastrowid
                conn.execute("UPDATE umkm SET kode = ? WHERE id = ?", (f"UMKM-{new_id:04d}", new_id))
                return new_id
        except sqlite3.IntegrityError as exc:
            raise translate_integrity_error(exc) from exc
        except sqlite3.Error as exc:
            raise DataError(f"Kesalahan database: {exc}") from exc

    def update(self, umkm_id: int, data: dict) -> None:
        assignments = ", ".join(f"{c} = ?" for c in _UMKM_COLS)
        values = [data.get(c) for c in _UMKM_COLS] + [umkm_id]
        self.db.execute(
            f"UPDATE umkm SET {assignments}, updated_at = datetime('now','localtime') WHERE id = ?",
            values,
        )

    def delete(self, umkm_id: int) -> None:
        self.db.execute("DELETE FROM umkm WHERE id = ?", (umkm_id,))

    def count_demo(self) -> int:
        return self.db.query_one("SELECT COUNT(*) AS n FROM umkm WHERE is_demo = 1")["n"]

    def delete_demo(self) -> int:
        n = self.count_demo()
        self.db.execute("DELETE FROM umkm WHERE is_demo = 1")
        return n


class StatsRepository:
    def __init__(self, db: Database):
        self.db = db

    def totals(self) -> dict:
        row = self.db.query_one(
            """SELECT
                 (SELECT COUNT(*) FROM umkm) AS total_umkm,
                 (SELECT COUNT(*) FROM kategori) AS total_kategori,
                 (SELECT COUNT(DISTINCT kecamatan) FROM wilayah) AS total_kecamatan,
                 (SELECT COUNT(*) FROM wilayah WHERE kelurahan <> '') AS total_kelurahan,
                 (SELECT COUNT(*) FROM umkm
                    WHERE latitude IS NOT NULL AND longitude IS NOT NULL) AS total_berkoordinat"""
        )
        return dict(row)

    def by_kategori(self):
        return self.db.query(
            """SELECT k.nama AS nama, k.warna AS warna, COUNT(u.id) AS jumlah
               FROM kategori k LEFT JOIN umkm u ON u.kategori_id = k.id
               GROUP BY k.id ORDER BY jumlah DESC, k.nama COLLATE NOCASE"""
        )

    def by_kecamatan(self):
        return self.db.query(
            """SELECT w.kecamatan AS nama, COUNT(u.id) AS jumlah
               FROM wilayah w LEFT JOIN umkm u ON u.wilayah_id = w.id
               GROUP BY w.kecamatan COLLATE NOCASE
               ORDER BY jumlah DESC, w.kecamatan COLLATE NOCASE"""
        )

    def latest(self, limit: int = 8):
        return self.db.query(UMKM_SELECT + " ORDER BY u.id DESC LIMIT ?", (limit,))

"""Koneksi SQLite, pembuatan skema otomatis, dan data awal."""
import sqlite3
from contextlib import closing
from pathlib import Path

from config import (
    DB_PATH,
    DEFAULT_ADMIN_PASSWORD,
    DEFAULT_ADMIN_USERNAME,
    DEFAULT_KATEGORI,
    DEFAULT_KECAMATAN,
)
from database.security import hash_password


class DataError(Exception):
    """Kesalahan data yang pesannya aman ditampilkan ke pengguna."""


def translate_integrity_error(exc: Exception) -> DataError:
    msg = str(exc).upper()
    if "UNIQUE" in msg:
        return DataError("Data dengan nilai yang sama sudah ada.")
    if "FOREIGN KEY" in msg:
        return DataError(
            "Data masih digunakan oleh data lain sehingga tidak dapat diubah atau dihapus."
        )
    if "NOT NULL" in msg or "CHECK" in msg:
        return DataError("Data tidak lengkap atau tidak valid.")
    return DataError(f"Kesalahan integritas data: {exc}")


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nama_lengkap  TEXT NOT NULL DEFAULT '',
    role          TEXT NOT NULL DEFAULT 'operator' CHECK (role IN ('admin', 'operator')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS kategori (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nama       TEXT NOT NULL UNIQUE COLLATE NOCASE,
    warna      TEXT NOT NULL DEFAULT 'blue',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS wilayah (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    kecamatan TEXT NOT NULL COLLATE NOCASE,
    kelurahan TEXT NOT NULL DEFAULT '' COLLATE NOCASE,
    UNIQUE (kecamatan, kelurahan)
);

CREATE TABLE IF NOT EXISTS umkm (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    kode          TEXT UNIQUE,
    nama_usaha    TEXT NOT NULL,
    nama_pemilik  TEXT NOT NULL,
    kategori_id   INTEGER NOT NULL REFERENCES kategori (id) ON DELETE RESTRICT,
    wilayah_id    INTEGER NOT NULL REFERENCES wilayah (id) ON DELETE RESTRICT,
    alamat        TEXT NOT NULL DEFAULT '',
    nomor_telepon TEXT NOT NULL DEFAULT '',
    tahun_berdiri INTEGER,
    latitude      REAL CHECK (latitude  IS NULL OR latitude  BETWEEN -90  AND 90),
    longitude     REAL CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180),
    deskripsi     TEXT NOT NULL DEFAULT '',
    is_demo       INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_umkm_nama     ON umkm (nama_usaha);
CREATE INDEX IF NOT EXISTS idx_umkm_kategori ON umkm (kategori_id);
CREATE INDEX IF NOT EXISTS idx_umkm_wilayah  ON umkm (wilayah_id);
"""


class Database:
    def __init__(self, path: Path = DB_PATH):
        self.path = Path(path)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.path), timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def query(self, sql: str, params=()) -> list[sqlite3.Row]:
        try:
            with closing(self.connect()) as conn:
                return conn.execute(sql, params).fetchall()
        except sqlite3.Error as exc:
            raise DataError(f"Kesalahan database: {exc}") from exc

    def query_one(self, sql: str, params=()):
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def execute(self, sql: str, params=()) -> int:
        """Jalankan INSERT/UPDATE/DELETE dan commit. Mengembalikan lastrowid."""
        try:
            with closing(self.connect()) as conn, conn:
                return conn.execute(sql, params).lastrowid
        except sqlite3.IntegrityError as exc:
            raise translate_integrity_error(exc) from exc
        except sqlite3.Error as exc:
            raise DataError(f"Kesalahan database: {exc}") from exc

    def initialize(self) -> None:
        """Buat file database, tabel, dan data awal bila belum ada."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as conn, conn:
            conn.executescript(SCHEMA)
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version < 1:
                self._seed(conn)
                conn.execute("PRAGMA user_version = 1")

    @staticmethod
    def _seed(conn: sqlite3.Connection) -> None:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (?,?,?,?)",
                (
                    DEFAULT_ADMIN_USERNAME,
                    hash_password(DEFAULT_ADMIN_PASSWORD),
                    "Administrator",
                    "admin",
                ),
            )
        for nama, warna in DEFAULT_KATEGORI:
            conn.execute(
                "INSERT OR IGNORE INTO kategori (nama, warna) VALUES (?, ?)", (nama, warna)
            )
        for kec in DEFAULT_KECAMATAN:
            conn.execute(
                "INSERT OR IGNORE INTO wilayah (kecamatan, kelurahan) VALUES (?, '')", (kec,)
            )

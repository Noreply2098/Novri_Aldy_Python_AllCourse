"""Penyimpanan JSON lokal: data/users.json, kriteria.json, alternatif.json,
konversi.json, hasil.json.

- File dibuat otomatis bila belum ada.
- Penulisan atomik (tulis ke file sementara lalu os.replace) agar file tidak
  rusak/tertimpa sebagian ketika aplikasi tertutup mendadak.
- File JSON rusak dilaporkan, tidak ditimpa diam-diam.
- Hasil perhitungan menyimpan sidik jari (fingerprint) data. Bila kriteria,
  bobot, konversi, atau alternatif berubah, sidik jari berbeda sehingga hasil
  lama otomatis dianggap kedaluwarsa.
"""
import copy
import hashlib
import json
import os
import sys
from datetime import datetime

from core.defaults import KONVERSI_AWAL, KRITERIA_AWAL


def _base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


DATA_DIR = os.path.join(_base_dir(), "data")
FILES = ["users", "kriteria", "konversi", "alternatif", "hasil"]
KUOTA_AWAL = 10


class StorageError(Exception):
    pass


class Storage:
    def __init__(self, data_dir=DATA_DIR):
        self.dir = data_dir
        os.makedirs(self.dir, exist_ok=True)
        self.cache = {}

    # ---------- utilitas file ----------
    def path(self, nama):
        return os.path.join(self.dir, f"{nama}.json")

    def _default(self, nama):
        if nama == "users":
            from services.auth import buat_hash
            return {"users": [dict(username="admin", nama="Administrator", **buat_hash("admin123"))]}
        if nama == "kriteria":
            return {"kriteria": copy.deepcopy(KRITERIA_AWAL)}
        if nama == "konversi":
            return {"konversi": copy.deepcopy(KONVERSI_AWAL)}
        if nama == "alternatif":
            from core.dummy_gen import buat_dummy
            return {"alternatif": buat_dummy(20, KRITERIA_AWAL, KONVERSI_AWAL, set(), seed=42)}
        if nama == "hasil":
            return {"kuota": KUOTA_AWAL, "hasil": None}
        raise KeyError(nama)

    def _tulis(self, nama, data):
        p = self.path(nama)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, p)
        self.cache[nama] = data

    def _baca(self, nama):
        p = self.path(nama)
        if not os.path.exists(p):
            self._tulis(nama, self._default(nama))
            return self.cache[nama]
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise StorageError(f"File {nama}.json rusak: {e}")
        kunci = {"users": "users", "kriteria": "kriteria", "konversi": "konversi",
                 "alternatif": "alternatif", "hasil": "kuota"}[nama]
        if not isinstance(data, dict) or kunci not in data:
            raise StorageError(f"File {nama}.json tidak memiliki struktur yang benar.")
        self.cache[nama] = data
        return data

    def periksa_semua(self):
        """Muat semua file. Kembalikan list (nama, pesan) untuk file yang rusak."""
        rusak = []
        for n in FILES:
            try:
                self._baca(n)
            except StorageError as e:
                rusak.append((n, str(e)))
        return rusak

    def pulihkan(self, nama):
        """Ganti nama file rusak menjadi cadangan lalu buat ulang file default."""
        p = self.path(nama)
        if os.path.exists(p):
            stamp = datetime.now().strftime("%Y%m%d%H%M%S")
            os.replace(p, f"{p}.rusak-{stamp}")
        self._tulis(nama, self._default(nama))

    def get(self, nama):
        if nama not in self.cache:
            self._baca(nama)
        return self.cache[nama]

    # ---------- akses data ----------
    @property
    def kriteria(self):
        return self.get("kriteria")["kriteria"]

    @property
    def konversi(self):
        return self.get("konversi")["konversi"]

    @property
    def alternatif(self):
        return self.get("alternatif")["alternatif"]

    @property
    def users(self):
        return self.get("users")["users"]

    def simpan_kriteria(self, daftar):
        self._tulis("kriteria", {"kriteria": daftar})

    def simpan_konversi(self, data):
        self._tulis("konversi", {"konversi": data})

    def simpan_alternatif(self, daftar):
        self._tulis("alternatif", {"alternatif": daftar})

    # ---------- kuota & hasil ----------
    @property
    def kuota(self):
        return int(self.get("hasil").get("kuota", KUOTA_AWAL))

    def set_kuota(self, k):
        d = dict(self.get("hasil"))
        d["kuota"] = int(k)
        self._tulis("hasil", d)

    def fingerprint(self):
        isi = json.dumps([self.kriteria, self.konversi, self.alternatif], sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(isi.encode("utf-8")).hexdigest()

    def simpan_hasil(self, hasil):
        d = dict(self.get("hasil"))
        d["hasil"] = hasil
        self._tulis("hasil", d)

    def hasil_mentah(self):
        return self.get("hasil").get("hasil")

    def status_hasil(self):
        """'kosong' | 'kedaluwarsa' | 'valid'"""
        h = self.hasil_mentah()
        if not h:
            return "kosong"
        return "valid" if h.get("fingerprint") == self.fingerprint() else "kedaluwarsa"

    def hasil_valid(self):
        """Hasil hanya dikembalikan bila masih sesuai dengan data terkini."""
        return self.hasil_mentah() if self.status_hasil() == "valid" else None


_store = None


def store():
    global _store
    if _store is None:
        _store = Storage()
    return _store

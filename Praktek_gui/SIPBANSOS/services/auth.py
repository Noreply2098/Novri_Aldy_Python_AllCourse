"""Autentikasi sederhana. Password disimpan sebagai hash PBKDF2-SHA256 + salt."""
import hashlib
import hmac
import os

ITERASI = 200_000


def buat_hash(password, salt=None, iterasi=ITERASI):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), iterasi).hex()
    return {"salt": salt, "hash": h, "iterasi": iterasi}


def verifikasi(username, password, users):
    """Kembalikan dict user bila cocok, None bila gagal."""
    for u in users:
        if u["username"] == username:
            cek = buat_hash(password, u["salt"], u.get("iterasi", ITERASI))["hash"]
            if hmac.compare_digest(cek, u["hash"]):
                return u
            return None
    # tetap lakukan hash agar waktu respons tidak membocorkan username
    buat_hash(password)
    return None

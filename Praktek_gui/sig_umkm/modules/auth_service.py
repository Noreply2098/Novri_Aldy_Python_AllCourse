"""Logika autentikasi (tanpa GUI)."""
from config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from database.db import DataError
from database.security import verify_password
from modules.validators import validate_password_change


class AuthService:
    def __init__(self, user_repo):
        self.users = user_repo

    def login(self, username: str, password: str):
        """Mengembalikan dict user bila berhasil, None bila gagal."""
        row = self.users.get_by_username((username or "").strip())
        if row and verify_password(password or "", row["password_hash"]):
            return {k: row[k] for k in ("id", "username", "nama_lengkap", "role")}
        return None

    def default_admin_active(self) -> bool:
        """True bila akun admin awal masih memakai password bawaan."""
        row = self.users.get_by_username(DEFAULT_ADMIN_USERNAME)
        return bool(row and verify_password(DEFAULT_ADMIN_PASSWORD, row["password_hash"]))

    def change_password(self, user_id: int, old: str, new: str, confirm: str) -> None:
        error = validate_password_change(old, new, confirm)
        if error:
            raise DataError(error)
        row = self.users.get(user_id)
        if not row or not verify_password(old, row["password_hash"]):
            raise DataError("Password lama salah.")
        self.users.update_password(user_id, new)

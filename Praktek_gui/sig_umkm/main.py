"""Titik masuk aplikasi SIG UMKM.  Jalankan:  python main.py"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import EXPORT_DIR, LOG_PATH  # noqa: E402


def main() -> int:
    logging.basicConfig(filename=LOG_PATH, level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        import customtkinter  # noqa: F401
    except ImportError:
        print("Library belum terpasang. Jalankan:  pip install -r requirements.txt")
        return 1

    from app import App
    from components.theme import setup_theme
    from database import Database
    from database.db import DataError
    from database.repositories import (KategoriRepository, StatsRepository, UmkmRepository,
                                       UserRepository, WilayahRepository)
    from modules.auth_service import AuthService
    from modules.context import AppContext
    from modules.map_service import MapService

    try:
        db = Database()
        db.initialize()
    except Exception as exc:  # noqa: BLE001
        logging.exception("Inisialisasi database gagal")
        from tkinter import Tk, messagebox
        root = Tk()
        root.withdraw()
        messagebox.showerror("SIG UMKM", f"Database tidak dapat dibuka/dibuat:\n{exc}")
        return 1

    users, kategori = UserRepository(db), KategoriRepository(db)
    ctx = AppContext(db=db, users=users, kategori=kategori, wilayah=WilayahRepository(db),
                     umkm=UmkmRepository(db), stats=StatsRepository(db), auth=AuthService(users),
                     map_service=MapService(kategori))
    setup_theme()
    App(ctx).mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

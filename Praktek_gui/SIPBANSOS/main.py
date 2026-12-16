"""Entry point SIPBANSOS."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk  # noqa: E402

from services.storage import store  # noqa: E402
from ui import theme  # noqa: E402
from ui.login import LoginFrame  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("SIPBANSOS - Sistem Pendukung Keputusan Penerima Bantuan Sosial")
        self.geometry("1366x768")
        self.minsize(1100, 650)
        self.configure(fg_color=theme.BG)
        theme.siapkan_style(self)
        self.store = store()
        self.frame = None
        self.user = None
        if self._periksa_data():
            self.tampil_login()
        else:
            self.after(10, self.destroy)

    def _periksa_data(self):
        for nama, pesan in self.store.periksa_semua():
            ok = theme.konfirmasi(
                "File data rusak",
                f"{pesan}\n\nPulihkan dengan data awal? File lama tidak dihapus, "
                f"tetapi diganti nama menjadi cadangan (.rusak-...).\n\nPilih 'No' untuk menutup aplikasi.",
                parent=self)
            if not ok:
                return False
            self.store.pulihkan(nama)
        return True

    def _ganti(self, frame):
        if self.frame is not None:
            self.frame.destroy()
        self.frame = frame
        frame.pack(fill="both", expand=True)

    def tampil_login(self):
        self.user = None
        self._ganti(LoginFrame(self, self))

    def login_berhasil(self, user):
        self.user = user
        self._ganti(MainWindow(self, self))

    def logout(self):
        if theme.konfirmasi("Logout", "Keluar dari aplikasi dan kembali ke halaman login?", parent=self):
            self.tampil_login()


if __name__ == "__main__":
    App().mainloop()

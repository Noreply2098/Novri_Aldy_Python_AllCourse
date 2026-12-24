"""Jendela utama: berpindah antara layar login dan tampilan utama (sidebar + navbar + halaman)."""
import logging

import customtkinter as ctk

from components.layout import Navbar, Sidebar
from components.theme import apply_treeview_style
from components.widgets import show_error
from config import APP_FULL_NAME, APP_NAME, COLORS
from database.db import DataError
from modules.auth import ChangePasswordDialog, LoginFrame
from modules.dashboard_page import DashboardPage
from modules.kategori_page import KategoriPage
from modules.laporan_page import LaporanPage
from modules.peta_page import PetaPage
from modules.umkm_page import UmkmPage
from modules.wilayah_page import WilayahPage

log = logging.getLogger(__name__)

PAGES = {
    "dashboard": DashboardPage, "umkm": UmkmPage, "peta": PetaPage,
    "kategori": KategoriPage, "wilayah": WilayahPage, "laporan": LaporanPage,
}


class MainView(ctk.CTkFrame):
    def __init__(self, master, ctx, on_logout):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.ctx = ctx
        self.pages: dict[str, ctk.CTkFrame] = {}
        self.current_key = None
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, self.navigate, on_logout)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        self.navbar = Navbar(right, ctx.user, lambda: ChangePasswordDialog(self, ctx))
        self.navbar.grid(row=0, column=0, sticky="ew")
        self.holder = ctk.CTkFrame(right, fg_color="transparent")
        self.holder.grid(row=1, column=0, sticky="nsew", padx=22, pady=18)
        self.holder.grid_columnconfigure(0, weight=1)
        self.holder.grid_rowconfigure(0, weight=1)

        ctx.navigate = self.navigate
        self.navigate("dashboard")

    def navigate(self, key: str) -> None:
        if self.current_key and self.current_key in self.pages:
            self.pages[self.current_key].grid_remove()
        page = self.pages.get(key)
        if page is None:
            page = PAGES[key](self.holder, self.ctx)
            self.pages[key] = page
        page.grid(row=0, column=0, sticky="nsew")
        self.current_key = key
        self.navbar.set_title(page.title)
        self.sidebar.set_active(key)
        try:
            page.refresh()
        except DataError as exc:
            show_error(str(exc))


class App(ctk.CTk):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.title(f"{APP_NAME} - {APP_FULL_NAME}")
        self.geometry("1280x780")
        self.minsize(1080, 680)
        self.configure(fg_color=COLORS["bg"])
        apply_treeview_style(self)
        self.view = None
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show_login()

    def _swap(self, widget):
        if self.view is not None:
            self.view.destroy()
        self.view = widget
        self.view.pack(fill="both", expand=True)

    def show_login(self):
        self.ctx.user = None
        self._swap(LoginFrame(self, self.ctx.auth, self._on_login))

    def _on_login(self, user):
        self.ctx.user = user
        self._swap(MainView(self, self.ctx, self.show_login))

    def _on_close(self):
        try:
            self.ctx.map_service.close()
        finally:
            self.destroy()

    def report_callback_exception(self, exc, val, tb):
        log.error("Kesalahan tak tertangani di GUI", exc_info=(exc, val, tb))
        show_error(f"Terjadi kesalahan tak terduga:\n{val}\n\nRincian dicatat di sig_umkm.log.", "Kesalahan")

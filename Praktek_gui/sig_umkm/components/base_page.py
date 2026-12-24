import customtkinter as ctk


class BasePage(ctk.CTkFrame):
    """Dasar semua halaman. `refresh()` dipanggil setiap halaman ditampilkan."""

    title = ""

    def __init__(self, master, ctx):
        super().__init__(master, fg_color="transparent")
        self.ctx = ctx

    def refresh(self) -> None:  # pragma: no cover - ditimpa subclass
        pass

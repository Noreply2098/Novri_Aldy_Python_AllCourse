"""Sidebar navigasi (kiri) dan navbar (atas)."""
import customtkinter as ctk

from components.theme import font
from components.widgets import make_button
from config import APP_NAME, COLORS, WILAYAH_NAMA

MENU_ITEMS = [
    ("dashboard", "⌂", "Dashboard"),
    ("umkm", "☰", "Data UMKM"),
    ("peta", "◉", "Peta Persebaran"),
    ("kategori", "⚑", "Kategori"),
    ("wilayah", "▤", "Wilayah"),
    ("laporan", "▥", "Statistik & Laporan"),
]


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_logout):
        super().__init__(master, width=240, corner_radius=0, fg_color=COLORS["primary"])
        self.grid_propagate(False)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.buttons = {}

        ctk.CTkLabel(self, text="◉  " + APP_NAME, font=font(22, "bold"), text_color="#FFFFFF", anchor="w"
                     ).pack(fill="x", padx=22, pady=(26, 0))
        ctk.CTkLabel(self, text="Pemetaan UMKM\n" + WILAYAH_NAMA.split(",")[0] + ", Asahan", font=font(11),
                     text_color="#94A3B8", anchor="w", justify="left").pack(fill="x", padx=22, pady=(2, 22))

        for key, icon, label in MENU_ITEMS:
            btn = ctk.CTkButton(
                self, text=f"  {icon}   {label}", anchor="w", height=42, corner_radius=8,
                fg_color="transparent", hover_color=COLORS["primary_hover"], text_color="#E2E8F0",
                font=font(14), command=lambda k=key: self.on_navigate(k),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.buttons[key] = btn

        ctk.CTkFrame(self, fg_color="transparent").pack(fill="both", expand=True)
        ctk.CTkButton(
            self, text="  ⏻   Keluar", anchor="w", height=42, corner_radius=8, fg_color="transparent",
            hover_color=COLORS["danger"], text_color="#E2E8F0", font=font(14), command=on_logout,
        ).pack(fill="x", padx=12, pady=(0, 16))

    def set_active(self, key: str) -> None:
        for k, btn in self.buttons.items():
            btn.configure(fg_color=COLORS["secondary"] if k == key else "transparent",
                          text_color="#FFFFFF" if k == key else "#E2E8F0")


class Navbar(ctk.CTkFrame):
    def __init__(self, master, user: dict, on_change_password):
        super().__init__(master, height=62, corner_radius=0, fg_color=COLORS["card"])
        self.grid_columnconfigure(0, weight=1)
        self.title_lbl = ctk.CTkLabel(self, text="", font=font(20, "bold"), text_color=COLORS["primary"], anchor="w")
        self.title_lbl.grid(row=0, column=0, sticky="w", padx=24, pady=14)
        role = "Administrator" if user["role"] == "admin" else "Operator"
        ctk.CTkLabel(self, text=f"{user['nama_lengkap'] or user['username']}  •  {role}", font=font(12),
                     text_color=COLORS["muted"]).grid(row=0, column=1, padx=(0, 12))
        make_button(self, "Ubah Password", on_change_password, kind="neutral", width=130, height=32
                    ).grid(row=0, column=2, padx=(0, 20))

    def set_title(self, text: str) -> None:
        self.title_lbl.configure(text=text)

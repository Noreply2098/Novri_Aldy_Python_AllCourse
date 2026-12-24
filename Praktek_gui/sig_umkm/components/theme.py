"""Tema visual: font, mode tampilan, dan gaya tabel."""
from tkinter import ttk

import customtkinter as ctk

from config import COLORS

FONT_FAMILY = "Segoe UI"


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


def setup_theme() -> None:
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def apply_treeview_style(root) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "Modern.Treeview",
        background="#FFFFFF", fieldbackground="#FFFFFF", foreground=COLORS["text"],
        rowheight=30, borderwidth=0, font=(FONT_FAMILY, 10),
    )
    style.map(
        "Modern.Treeview",
        background=[("selected", COLORS["secondary"])],
        foreground=[("selected", "#FFFFFF")],
    )
    style.configure(
        "Modern.Treeview.Heading",
        background=COLORS["primary"], foreground="#FFFFFF",
        font=(FONT_FAMILY, 10, "bold"), relief="flat", padding=(8, 7),
    )
    style.map("Modern.Treeview.Heading", background=[("active", COLORS["secondary"])])
    style.layout("Modern.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

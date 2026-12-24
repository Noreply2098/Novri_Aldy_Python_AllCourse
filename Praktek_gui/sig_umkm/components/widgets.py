"""Widget bersama: Card, StatCard, DataTable, ChartPanel, notifikasi, tombol."""
import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from components.theme import font
from config import COLORS


class Card(ctk.CTkFrame):
    def __init__(self, master, **kw):
        kw.setdefault("fg_color", COLORS["card"])
        kw.setdefault("corner_radius", 12)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", COLORS["border"])
        super().__init__(master, **kw)


def make_button(master, text, command, kind="primary", width=None, height=34, **kw):
    palette = {
        "primary": (COLORS["secondary"], COLORS["secondary_hover"], "#FFFFFF"),
        "accent": (COLORS["accent"], COLORS["accent_hover"], "#FFFFFF"),
        "danger": (COLORS["danger"], COLORS["danger_hover"], "#FFFFFF"),
        "neutral": ("#E2E8F0", "#CBD5E1", COLORS["text"]),
        "navy": (COLORS["primary"], COLORS["primary_hover"], "#FFFFFF"),
    }
    fg, hover, txt = palette[kind]
    opts = dict(text=text, command=command, fg_color=fg, hover_color=hover, text_color=txt,
                text_color_disabled="#94A3B8", corner_radius=8, height=height, font=font(13, "bold"))
    if width:
        opts["width"] = width
    opts.update(kw)
    return ctk.CTkButton(master, **opts)


class StatCard(Card):
    def __init__(self, master, title: str, icon: str, accent: str):
        super().__init__(master)
        self.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(self, text=icon, width=52, height=52, corner_radius=26, fg_color=accent,
                     text_color="#FFFFFF", font=font(22)).grid(row=0, column=0, rowspan=3, padx=16, pady=16)
        ctk.CTkLabel(self, text=title, font=font(12), text_color=COLORS["muted"], anchor="w"
                     ).grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=(14, 0))
        self.value_lbl = ctk.CTkLabel(self, text="0", font=font(28, "bold"), text_color=COLORS["primary"], anchor="w")
        self.value_lbl.grid(row=1, column=1, sticky="ew", padx=(0, 12))
        self.sub_lbl = ctk.CTkLabel(self, text="", font=font(11), text_color=COLORS["muted"], anchor="w")
        self.sub_lbl.grid(row=2, column=1, sticky="ew", padx=(0, 12), pady=(0, 12))

    def set(self, value, subtitle: str = "") -> None:
        self.value_lbl.configure(text=str(value))
        self.sub_lbl.configure(text=subtitle)


class DataTable(ctk.CTkFrame):
    """Tabel modern berbasis ttk.Treeview dengan scrollbar dan sortir kolom."""

    def __init__(self, master, columns, height: int = 10, on_double_click=None):
        """columns: list of (key, judul, lebar, anchor)"""
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.column_keys = [c[0] for c in columns]
        self._sort_reverse = {}
        self.tree = ttk.Treeview(self, columns=self.column_keys, show="headings", height=height,
                                 style="Modern.Treeview", selectmode="browse")
        for key, title, width, anchor in columns:
            self.tree.heading(key, text=title, command=lambda k=key: self._sort(k))
            self.tree.column(key, width=width, minwidth=50, anchor=anchor, stretch=True)
        vsb = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
        hsb = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.tree.tag_configure("odd", background=COLORS["row_alt"])
        if on_double_click:
            self.tree.bind("<Double-1>", lambda e: on_double_click() if self.tree.identify_row(e.y) else None)

    def set_rows(self, rows, ids=None, tag_for=None) -> None:
        self.tree.delete(*self.tree.get_children())
        for i, values in enumerate(rows):
            iid = str(ids[i]) if ids is not None else str(i)
            tags = ["odd"] if i % 2 else []
            if tag_for and tag_for(i):
                tags.append(tag_for(i))
            self.tree.insert("", "end", iid=iid, values=values, tags=tags)

    def selected_id(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _sort(self, key) -> None:
        reverse = self._sort_reverse.get(key, False)
        items = [(self.tree.set(iid, key), iid) for iid in self.tree.get_children("")]

        def sort_key(item):
            text = item[0].replace("%", "").replace(",", ".")
            try:
                return (0, float(text), "")
            except ValueError:
                return (1, 0.0, text.lower())

        items.sort(key=sort_key, reverse=reverse)
        for index, (_, iid) in enumerate(items):
            self.tree.move(iid, "", index)
            tags = [t for t in self.tree.item(iid, "tags") if t != "odd"]
            if index % 2:
                tags.append("odd")
            self.tree.item(iid, tags=tags)
        self._sort_reverse[key] = not reverse


class ChartPanel(Card):
    """Kartu berisi satu grafik Matplotlib (Figure) yang ikut menyesuaikan ukuran jendela."""

    def __init__(self, master, title: str):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(self, text=title, font=font(14, "bold"), text_color=COLORS["primary"], anchor="w"
                     ).grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 0))
        self._fig_canvas = None

    def set_figure(self, fig) -> None:
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        if self._fig_canvas is not None:
            self._fig_canvas.get_tk_widget().destroy()
        self._fig_canvas = FigureCanvasTkAgg(fig, master=self)
        widget = self._fig_canvas.get_tk_widget()
        widget.configure(bg="#FFFFFF", highlightthickness=0)
        widget.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self._fig_canvas.draw()


# ---------------------------------------------------------------- notifikasi
_TOAST_COLORS = {
    "success": COLORS["success"], "error": COLORS["danger"],
    "info": COLORS["secondary"], "warning": COLORS["warning"],
}


def notify(widget, message: str, kind: str = "success", ms: int = 3200) -> None:
    """Toast di pojok kanan bawah jendela utama."""
    try:
        root = widget.nametowidget(".")
        label = ctk.CTkLabel(root, text=f"  {message}  ", fg_color=_TOAST_COLORS.get(kind, COLORS["secondary"]),
                             text_color="#FFFFFF", corner_radius=8, font=font(13, "bold"), height=40)
        label.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se")
        label.lift()

        def remove():
            try:
                label.destroy()
            except tk.TclError:
                pass

        label.after(ms, remove)
    except tk.TclError:
        pass


def confirm(title: str, message: str, parent=None) -> bool:
    return messagebox.askyesno(title, message, icon="warning", parent=parent)


def show_error(message: str, title: str = "Gagal", parent=None) -> None:
    messagebox.showerror(title, message, parent=parent)


def show_info(message: str, title: str = "Informasi", parent=None) -> None:
    messagebox.showinfo(title, message, parent=parent)

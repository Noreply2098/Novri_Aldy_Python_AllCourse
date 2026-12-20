"""Dialog memilih salah satu hasil geocoding."""
import tkinter as tk

import customtkinter as ctk

from components.theme import font
from components.widgets import make_button
from config import COLORS


class GeocodeChooser(ctk.CTkToplevel):
    def __init__(self, master, results: list[dict], on_choose):
        super().__init__(master)
        self.title("Hasil Pencarian Lokasi")
        self.geometry("560x420")
        self.minsize(480, 320)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())
        self.results, self.on_choose = results, on_choose
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Pilih lokasi yang sesuai", font=font(15, "bold"), text_color=COLORS["primary"]
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 4))
        box = ctk.CTkScrollableFrame(self, fg_color=COLORS["card"])
        box.grid(row=1, column=0, sticky="nsew", padx=20, pady=4)
        box.grid_columnconfigure(0, weight=1)
        self.choice = tk.IntVar(value=0)
        for i, r in enumerate(results):
            ctk.CTkRadioButton(
                box, text=f"{r['nama']}\n({r['lat']:.6f}, {r['lon']:.6f})", variable=self.choice, value=i,
                font=font(12), text_color=COLORS["text"],
            ).grid(row=i, column=0, sticky="w", padx=8, pady=6)
        ctk.CTkLabel(self, text="Periksa hasilnya sebelum dipakai; geocoding tidak selalu tepat sampai tingkat bangunan.",
                     font=font(11), text_color=COLORS["muted"], wraplength=500, justify="left"
                     ).grid(row=2, column=0, sticky="w", padx=20, pady=(4, 0))
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=3, column=0, sticky="e", padx=20, pady=14)
        make_button(bar, "Batal", self.destroy, kind="neutral", width=90).pack(side="left", padx=6)
        make_button(bar, "Gunakan Lokasi Ini", self._use, width=170).pack(side="left")
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.focus_force()
        except tk.TclError:
            pass

    def _use(self):
        chosen = self.results[self.choice.get()]
        self.destroy()
        self.on_choose(chosen)

"""Layar login dan dialog ubah password."""
import tkinter as tk

import customtkinter as ctk

from components.theme import font
from components.widgets import Card, make_button, notify, show_error
from config import APP_FULL_NAME, APP_NAME, COLORS, DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME, WILAYAH_NAMA
from database.db import DataError


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, auth, on_success):
        super().__init__(master, fg_color=COLORS["primary"], corner_radius=0)
        self.auth, self.on_success = auth, on_success
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = Card(self, corner_radius=16)
        card.grid(row=0, column=0, padx=24, pady=24)
        ctk.CTkLabel(card, text="◉", font=font(40), text_color=COLORS["secondary"]).pack(pady=(28, 0))
        ctk.CTkLabel(card, text=APP_NAME, font=font(26, "bold"), text_color=COLORS["primary"]).pack()
        ctk.CTkLabel(card, text=f"{APP_FULL_NAME}\n{WILAYAH_NAMA}", font=font(11), text_color=COLORS["muted"],
                     justify="center").pack(pady=(2, 18), padx=40)

        self.user_entry = ctk.CTkEntry(card, width=300, height=40, placeholder_text="Username", font=font(13))
        self.user_entry.pack(pady=6, padx=40)
        self.pass_entry = ctk.CTkEntry(card, width=300, height=40, placeholder_text="Password", show="•", font=font(13))
        self.pass_entry.pack(pady=6, padx=40)
        self.show_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(card, text="Tampilkan password", variable=self.show_var, font=font(12),
                        command=lambda: self.pass_entry.configure(show="" if self.show_var.get() else "•")
                        ).pack(anchor="w", padx=44, pady=(2, 8))
        self.error_lbl = ctk.CTkLabel(card, text="", text_color=COLORS["danger"], font=font(12), wraplength=300)
        self.error_lbl.pack()
        make_button(card, "Masuk", self._login, width=300, height=42).pack(pady=(6, 10), padx=40)

        hint = ""
        try:
            if auth.default_admin_active():
                hint = (f"Akun awal: {DEFAULT_ADMIN_USERNAME} / {DEFAULT_ADMIN_PASSWORD}\n"
                        "Segera ganti password setelah masuk.")
        except DataError:
            pass
        ctk.CTkLabel(card, text=hint, font=font(11), text_color=COLORS["muted"], justify="center"
                     ).pack(pady=(0, 24), padx=40)

        for entry in (self.user_entry, self.pass_entry):
            entry.bind("<Return>", lambda _e: self._login())
        self.after(200, self.user_entry.focus_set)

    def _login(self):
        username, password = self.user_entry.get().strip(), self.pass_entry.get()
        if not username or not password:
            self.error_lbl.configure(text="Username dan password wajib diisi.")
            return
        try:
            user = self.auth.login(username, password)
        except DataError as exc:
            self.error_lbl.configure(text=str(exc))
            return
        if user is None:
            self.error_lbl.configure(text="Username atau password salah.")
            self.pass_entry.delete(0, "end")
            return
        self.on_success(user)


class ChangePasswordDialog(ctk.CTkToplevel):
    def __init__(self, master, ctx):
        super().__init__(master)
        self.ctx = ctx
        self.title("Ubah Password")
        self.geometry("380x360")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.transient(master.winfo_toplevel())
        ctk.CTkLabel(self, text="Ubah Password", font=font(17, "bold"), text_color=COLORS["primary"]
                     ).pack(anchor="w", padx=28, pady=(22, 10))
        self.old = self._field("Password lama")
        self.new = self._field("Password baru (min. 6 karakter)")
        self.confirm = self._field("Ulangi password baru")
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(anchor="e", padx=28, pady=20)
        make_button(bar, "Batal", self.destroy, kind="neutral", width=90).pack(side="left", padx=6)
        make_button(bar, "Simpan", self._save, width=110).pack(side="left")
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.old.focus_set()
        except tk.TclError:
            pass

    def _field(self, label):
        ctk.CTkLabel(self, text=label, font=font(12, "bold"), text_color=COLORS["text"], anchor="w"
                     ).pack(fill="x", padx=28, pady=(6, 0))
        entry = ctk.CTkEntry(self, show="•", height=36)
        entry.pack(fill="x", padx=28)
        return entry

    def _save(self):
        try:
            self.ctx.auth.change_password(self.ctx.user["id"], self.old.get(), self.new.get(), self.confirm.get())
        except DataError as exc:
            show_error(str(exc), "Ubah Password", parent=self)
            return
        notify(self, "Password berhasil diubah.")
        self.destroy()

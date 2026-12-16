import customtkinter as ctk

from services.auth import verifikasi
from ui import theme as t


class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=t.BG, corner_radius=0)
        self.app = app
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(0, weight=1)

        kiri = ctk.CTkFrame(self, fg_color=t.NAVY, corner_radius=0)
        kiri.grid(row=0, column=0, sticky="nsew")
        isi = ctk.CTkFrame(kiri, fg_color="transparent")
        isi.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(isi, text="SIPBANSOS", font=t.f(42, "bold"), text_color=t.PUTIH).pack(anchor="w")
        ctk.CTkLabel(isi, text="Sistem Pendukung Keputusan\nPenerima Bantuan Sosial", justify="left",
                     font=t.f(18), text_color=t.BIRU_MUDA).pack(anchor="w", pady=(6, 18))
        ctk.CTkLabel(isi, text="Metode Simple Additive Weighting (SAW)", font=t.f(13),
                     text_color="#AFC6E6").pack(anchor="w")

        kanan = ctk.CTkFrame(self, fg_color=t.BG, corner_radius=0)
        kanan.grid(row=0, column=1, sticky="nsew")
        box = t.card(kanan, width=400)
        box.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(box, text="Masuk", font=t.f(26, "bold"), text_color=t.NAVY).pack(anchor="w", padx=32, pady=(30, 2))
        ctk.CTkLabel(box, text="Gunakan akun administrator", font=t.f(13), text_color=t.ABU).pack(anchor="w", padx=32)

        ctk.CTkLabel(box, text="Username", font=t.f(12, "bold"), text_color=t.TEKS).pack(anchor="w", padx=32, pady=(22, 4))
        self.e_user = ctk.CTkEntry(box, width=336, height=38, font=t.f(13), placeholder_text="admin")
        self.e_user.pack(padx=32)
        ctk.CTkLabel(box, text="Password", font=t.f(12, "bold"), text_color=t.TEKS).pack(anchor="w", padx=32, pady=(14, 4))
        baris = ctk.CTkFrame(box, fg_color="transparent")
        baris.pack(padx=32, fill="x")
        self.e_pass = ctk.CTkEntry(baris, width=256, height=38, font=t.f(13), show="•", placeholder_text="••••••••")
        self.e_pass.pack(side="left", fill="x", expand=True)
        self.b_lihat = t.tombol(baris, "Tampil", self.toggle, "netral", width=74)
        self.b_lihat.pack(side="left", padx=(6, 0))

        self.pesan = ctk.CTkLabel(box, text="", font=t.f(12), text_color=t.MERAH)
        self.pesan.pack(anchor="w", padx=32, pady=(8, 0))
        t.tombol(box, "Login", self.login, "navy", width=336).pack(padx=32, pady=(6, 30))

        self.e_user.bind("<Return>", lambda e: self.e_pass.focus_set())
        self.e_pass.bind("<Return>", lambda e: self.login())
        self.after(200, self.e_user.focus_set)

    def toggle(self):
        tampil = self.e_pass.cget("show") == ""
        self.e_pass.configure(show="•" if tampil else "")
        self.b_lihat.configure(text="Tampil" if tampil else "Sembunyi")

    def login(self):
        u, p = self.e_user.get().strip(), self.e_pass.get()
        if not u and not p:
            return self.pesan.configure(text="Username dan password wajib diisi.")
        if not u:
            return self.pesan.configure(text="Username wajib diisi.")
        if not p:
            return self.pesan.configure(text="Password wajib diisi.")
        user = verifikasi(u, p, self.app.store.users)
        if not user:
            self.e_pass.delete(0, "end")
            return self.pesan.configure(text="Username atau password salah.")
        self.app.login_berhasil(user)

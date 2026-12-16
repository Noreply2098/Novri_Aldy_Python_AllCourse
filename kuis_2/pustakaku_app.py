"""
PUSTAKAKU - Toko Buku Online (Kuis Praktek Python GUI)
=======================================================
Install : pip install customtkinter pillow
Jalankan: python pustakaku_app.py

Akun admin (demo): admin@pustakaku.id  /  admin123
Admin bisa: tambah/ubah/hapus produk dan mengunggah FOTO produk
(foto disalin ke folder 'foto_produk' di samping file ini).

Alur sistem: cari/pilih kategori -> keranjang -> checkout (wajib login)
-> alamat, kurir, pembayaran -> pesanan tersimpan -> riwayat pesanan.
"""
import os
import re
import time
import shutil
import hashlib
import datetime
import sqlite3
import tkinter.messagebox as mb
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageOps

# ----------------------------------------------------------------------
# KONFIGURASI & TEMA
# ----------------------------------------------------------------------
APP_NAME = "Pustakaku"
BASE = os.path.dirname(os.path.abspath(__file__))
FOTO_DIR = os.path.join(BASE, "foto_produk")
DB_PATH = os.path.join(BASE, "pustakaku.db")

PRIMARY = "#4F46E5"
PRIMARY_DARK = "#3730A3"
PRIMARY_SOFT = "#EEF2FF"
NAVY = "#1E1B4B"
ACCENT = "#F59E0B"
BG = "#F5F7FB"
CARD = "#FFFFFF"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
DANGER = "#EF4444"

GRATIS_ONGKIR = 250000
ctk.set_appearance_mode("light")


def rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def to_int(s):
    return int(re.sub(r"\D", "", str(s)) or 0)


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# ----------------------------------------------------------------------
# DATA AWAL
# ----------------------------------------------------------------------
V_LENTERA = "Lentera Literary"
V_WIDYA = "Widya Sarana Pustaka"
V_BINA = "Bina Ilmu Populer"
V_ELMEDIA = "Elmedia Komputindo"
V_UTAMA = "Pustaka Utama Nusantara"
V_KARTINI = "Kartini Comics"
V_KEPUS = "Kepustakaan Rakyat Populer"
VENDORS = [V_LENTERA, V_WIDYA, V_BINA, V_ELMEDIA, V_UTAMA, V_KARTINI, V_KEPUS]
VENDOR_WARNA = ["#EC4899", "#0EA5E9", "#8B5CF6", "#EF4444", "#4F46E5", "#F59E0B", "#10B981"]

DIGITAL = "Pustakaku Digital"
CHIPS = [("🎒", "Bags"), ("🆕", "New Arrival"), ("⚽", "Sport"), ("📘", "English Books"),
         ("✏️", "Stationery"), ("🧸", "Toys"), ("💻", "IT"), ("📱", DIGITAL)]
TERLARIS = ["Komik Aksi & Petualangan", "Fiksi Romantis", "Fiksi Fantasi",
            "Fiksi Sejarah", "Fiksi Misteri & Detektif"]
TERLARIS_WARNA = [("#EF4444", "#F97316"), ("#EC4899", "#F43F5E"), ("#7C3AED", "#4F46E5"),
                  ("#0D9488", "#0EA5E9"), ("#334155", "#475569")]
ALL_CATS = [c for _, c in CHIPS] + TERLARIS
SARAN = ["Laut Bercerita", "Eversac Backpack Junio Re", "Kukiko Vinlaa Puzzle Wish", "Pulpen Estudee Chiik"]

# (id, nama, brand, kategori, harga, harga_coret, terjual, emoji, warna, tipe)
SEED = [
    ("P01", "Kukiko Keychain Plush Corn Yx25815", "Kukiko", "Toys", 24500, 49000, 7, "🌽", "#FEF3C7", "ready"),
    ("P02", "Eversac Backpack Junio Omega Navy", "Eversac", "Bags", 171600, 429000, 5, "🎒", "#DBEAFE", "ready"),
    ("P03", "Kukiko Keychain Plush Flower Bear White", "Kukiko", "Toys", 29950, 59900, 5, "🧸", "#F3F4F6", "ready"),
    ("P04", "Piknik Backpack Capetown Grey", "Piknik", "Bags", 189500, 379000, 8, "🎒", "#E5E7EB", "ready"),
    ("P05", "Kukiko Keychain Plush Fries Yx23722", "Kukiko", "Toys", 29950, 59900, 3, "🍟", "#FEE2E2", "ready"),
    ("P06", "Eversac Backpack X Pakai Lagi", "Eversac", "Bags", 175600, 439000, 5, "🎒", "#D1D5DB", "ready"),
    ("PO1", "Bu, Tolong Hidup Selamanya, Ya!", V_UTAMA, "Fiksi Romantis", 89000, 89000, 0, "📖", "#FDE68A", "preorder"),
    ("PO2", "Gokurakugai 6 Special Set", V_ELMEDIA, "Komik Aksi & Petualangan", 265000, 265000, 0, "📚", "#CBD5E1", "preorder"),
    ("PO3", "As Good As Dead", V_UTAMA, "English Books", 149000, 159000, 0, "📕", "#FECACA", "preorder"),
    ("PO4", "Autumn in Paris", V_UTAMA, "Fiksi Romantis", 159000, 159000, 0, "🍂", "#FED7AA", "preorder"),
    ("B01", "Laut Bercerita", V_KEPUS, "Fiksi Sejarah", 99000, 110000, 120, "🌊", "#BAE6FD", "ready"),
    ("B02", "Kukiko Vinlaa Puzzle Wish", "Kukiko", "Toys", 79000, 99000, 4, "🧩", "#E9D5FF", "ready"),
    ("B03", "Pulpen Estudee Chiik", "Estudee", "Stationery", 12000, 15000, 30, "🖊️", "#FFEDD5", "ready"),
    ("B04", "Haikyu!! Vol. 1", V_ELMEDIA, "Komik Aksi & Petualangan", 38000, 45000, 60, "🏐", "#FED7AA", "ready"),
    ("B05", "The Hunger Games", V_UTAMA, "Fiksi Fantasi", 98000, 120000, 40, "🏹", "#D6D3D1", "ready"),
    ("B06", "Petaka di Rumah Tua", V_BINA, "Fiksi Misteri & Detektif", 75000, 85000, 22, "🔍", "#CBD5E1", "ready"),
    ("B07", "Atomic Habits", V_UTAMA, "English Books", 135000, 150000, 88, "⚛️", "#FEF08A", "ready"),
    ("B08", "Python untuk Pemula", V_ELMEDIA, "IT", 85000, 95000, 35, "🐍", "#BBF7D0", "ready"),
    ("B09", "Raket Badminton Seri Pemula", "Sportiva", "Sport", 120000, 160000, 12, "🏸", "#DCFCE7", "ready"),
    ("B10", "Dear Tara", V_UTAMA, "Fiksi Romantis", 79000, 89000, 18, "💌", "#FBCFE8", "ready"),
    ("B11", "Kumpulan Puisi Senja", V_LENTERA, "Fiksi Romantis", 65000, 72000, 9, "🌇", "#FBCFE8", "ready"),
    ("B12", "Kamus Lengkap Inggris-Indonesia", V_WIDYA, "English Books", 110000, 125000, 41, "📗", "#BAE6FD", "ready"),
    ("B13", "Si Kancil Komik Edisi Spesial", V_KARTINI, "Komik Aksi & Petualangan", 45000, 50000, 15, "🦌", "#FDE68A", "ready"),
    ("E01", "E-Book The Midnight Library", DIGITAL, DIGITAL, 59000, 89000, 210, "📱", "#DDD6FE", "ebook"),
    ("EV1", "Lomba Mewarnai Online Kaligrafi", "Pustakaku Event", "Event", 39000, 39000, 0, "🎨", "#FFFFFF", "event"),
]
EVENTS = [
    dict(id="EV1", nama="Lomba Mewarnai Online Kaligrafi",
         waktu="7 Desember 2026 – 26 Januari 2027 | 00.00 – 23.59 WIB",
         lokasi="ONLINE", harga=39000, peserta=None, warna="#F59E0B"),
    dict(id="EV2", nama="BOOK TOUR: Seratus Menjadi Semesta bersama A. Fuadi [PADANG]",
         waktu="15 Desember 2026 | 16.00 – 18.00 WIB", lokasi="Pustakaku Padang",
         harga=0, peserta=95, warna="#4F46E5"),
    dict(id="EV3", nama="BOOK TOUR: Seratus Menjadi Semesta bersama A. Fuadi [JEMBER]",
         waktu="18 Desember 2026 | 19.00 – 20.30 WIB", lokasi="Pustakaku Jember",
         harga=0, peserta=50, warna="#EC4899"),
]
KURIR = {"Reguler (2-4 hari)": 15000, "Express (1 hari)": 30000}
BAYAR = ["Transfer Bank (Virtual Account)", "QRIS", "GoPay / OVO", "Kartu Kredit"]

PRODUCTS = []   # diisi dari database
ITEMS = {}


def diskon(p):
    if p["coret"] > p["harga"]:
        return round((1 - p["harga"] / p["coret"]) * 100)
    return 0


def foto_abs(name):
    return os.path.join(FOTO_DIR, name) if name else None


# ----------------------------------------------------------------------
# GAMBAR (PIL): gradasi, banner, foto produk
# ----------------------------------------------------------------------
_FONTS = {}


def pil_font(size, bold=False):
    key = (size, bold)
    if key in _FONTS:
        return _FONTS[key]
    names = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else \
            ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    f = None
    for n in names:
        try:
            f = ImageFont.truetype(n, size)
            break
        except OSError:
            continue
    if f is None:
        try:
            f = ImageFont.load_default(size)
        except TypeError:
            f = ImageFont.load_default()
    _FONTS[key] = f
    return f


def wrap(text, font, max_w):
    lines, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if font.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def gradient(w, h, c1, c2):
    v = Image.linear_gradient("L").resize((w, h))
    hz = v.rotate(90, expand=True).resize((w, h))
    mask = ImageChops.add(v, hz, scale=2)
    return Image.composite(Image.new("RGB", (w, h), c2), Image.new("RGB", (w, h), c1), mask)


def rounded_mask(w, h, radius):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def render_banner(w, h, c1, c2, tag="", title="", desc="", cta="", title_size=40, desc_size=16,
                  dots=0, active=0, seed=0, radius=22, pad=36, text_w=0.62):
    S = 2
    W, H = w * S, h * S
    base = gradient(W, H, c1, c2).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    circles = [(0.88, 0.22, 0.40), (1.0, 0.95, 0.35), (0.72, 1.05, 0.28)]
    if seed % 2:
        circles = [(0.12, 0.10, 0.30), (0.92, 0.80, 0.45), (0.78, 0.05, 0.22)]
    for cx, cy, r in circles:
        rr = int(r * min(W, H) * 1.3)
        d.ellipse((cx * W - rr, cy * H - rr, cx * W + rr, cy * H + rr), fill=(255, 255, 255, 34))
    x, y, texts = pad * S, int(H * 0.16), []
    if tag:
        f = pil_font(13 * S, True)
        tw = f.getlength(tag)
        d.rounded_rectangle((x, y, x + tw + 24 * S, y + 28 * S), radius=14 * S, fill=(255, 255, 255, 60))
        texts.append(((x + 12 * S, y + 4 * S), tag, f, (255, 255, 255)))
        y += 42 * S
    if title:
        f = pil_font(title_size * S, True)
        for ln in wrap(title, f, int(W * text_w)):
            texts.append(((x, y), ln, f, (255, 255, 255)))
            y += int(title_size * S * 1.18)
    if desc:
        f = pil_font(desc_size * S)
        y += 6 * S
        for ln in wrap(desc, f, int(W * text_w)):
            texts.append(((x, y), ln, f, (255, 255, 255)))
            y += int(desc_size * S * 1.4)
    if cta:
        f = pil_font(15 * S, True)
        cw = f.getlength(cta)
        y += 14 * S
        d.rounded_rectangle((x, y, x + cw + 36 * S, y + 40 * S), radius=20 * S, fill=(255, 255, 255, 255))
        texts.append(((x + 18 * S, y + 8 * S), cta, f, hex_rgb(c1)))
    dx = x
    for i in range(dots):
        if i == active:
            d.rounded_rectangle((dx, H - 30 * S, dx + 26 * S, H - 22 * S), radius=4 * S, fill=(255, 255, 255, 255))
            dx += 34 * S
        else:
            d.ellipse((dx, H - 30 * S, dx + 8 * S, H - 22 * S), fill=(255, 255, 255, 130))
            dx += 16 * S
    base = Image.alpha_composite(base, ov)
    dr = ImageDraw.Draw(base)
    for pos, t, f, fill in texts:
        dr.text(pos, t, font=f, fill=fill)
    base.putalpha(rounded_mask(W, H, radius * S))
    return ctk.CTkImage(light_image=base, size=(w, h))


_PHOTOS = {}


def load_photo(path, w, h, radius=14):
    if not path or not os.path.exists(path):
        return None
    key = (path, os.path.getmtime(path), w, h)
    if key in _PHOTOS:
        return _PHOTOS[key]
    try:
        im = Image.open(path).convert("RGB")
    except Exception:
        return None
    S = 2
    im = ImageOps.fit(im, (w * S, h * S), Image.LANCZOS).convert("RGBA")
    im.putalpha(rounded_mask(w * S, h * S, radius * S))
    ci = ctk.CTkImage(light_image=im, size=(w, h))
    _PHOTOS[key] = ci
    return ci


def placeholder_img(w, h, text="Belum ada foto"):
    S = 2
    im = Image.new("RGB", (w * S, h * S), "#F3F4F6")
    d = ImageDraw.Draw(im)
    f = pil_font(16 * S)
    tw = f.getlength(text)
    d.text(((w * S - tw) / 2, h * S / 2 - 12 * S), text, font=f, fill="#9CA3AF")
    return ctk.CTkImage(light_image=im, size=(w, h))


def simpan_foto(src, pid):
    os.makedirs(FOTO_DIR, exist_ok=True)
    ext = os.path.splitext(src)[1].lower() or ".png"
    name = f"{pid}_{int(time.time())}{ext}"
    shutil.copy(src, os.path.join(FOTO_DIR, name))
    return name


# ----------------------------------------------------------------------
# DATABASE
# ----------------------------------------------------------------------
class Database:
    COLS = ("id", "nama", "brand", "kat", "harga", "coret", "terjual", "emoji", "warna", "tipe", "foto")

    def __init__(self, path=DB_PATH):
        self.con = sqlite3.connect(path)
        self.con.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT, email TEXT UNIQUE, password TEXT, role TEXT DEFAULT 'user');
        CREATE TABLE IF NOT EXISTS products(id TEXT PRIMARY KEY, nama TEXT, brand TEXT, kat TEXT,
            harga INTEGER, coret INTEGER, terjual INTEGER, emoji TEXT, warna TEXT, tipe TEXT, foto TEXT);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER, tanggal TEXT, alamat TEXT, kurir TEXT, metode TEXT,
            ongkir INTEGER, total INTEGER);
        CREATE TABLE IF NOT EXISTS order_items(order_id INTEGER, item_id TEXT,
            nama TEXT, qty INTEGER, harga INTEGER);
        CREATE TABLE IF NOT EXISTS event_join(user_id INTEGER, event_id TEXT,
            UNIQUE(user_id, event_id));
        """)
        if self.con.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            self.con.executemany("INSERT INTO products VALUES(?,?,?,?,?,?,?,?,?,?,NULL)", SEED)
        if not self.con.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
            self.con.execute("INSERT INTO users(nama,email,password,role) VALUES(?,?,?,'admin')",
                             ("Admin Pustakaku", "admin@pustakaku.id", self._hash("admin123")))
        self.con.commit()

    @staticmethod
    def _hash(pw):
        return hashlib.sha256(("pustakaku-salt" + pw).encode()).hexdigest()

    # --- user
    def register(self, nama, email, pw):
        try:
            cur = self.con.execute("INSERT INTO users(nama,email,password,role) VALUES(?,?,?,'user')",
                                   (nama, email.lower(), self._hash(pw)))
            self.con.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError:
            return None

    def login(self, email, pw):
        return self.con.execute("SELECT id,nama,role FROM users WHERE email=? AND password=?",
                                (email.lower(), self._hash(pw))).fetchone()

    # --- produk
    def all_products(self):
        rows = self.con.execute(f"SELECT {','.join(self.COLS)} FROM products ORDER BY rowid").fetchall()
        return [dict(zip(self.COLS, r)) for r in rows]

    def save_product(self, p):
        self.con.execute(f"INSERT OR REPLACE INTO products({','.join(self.COLS)}) VALUES({','.join('?' * 11)})",
                         [p[c] for c in self.COLS])
        self.con.commit()

    def delete_product(self, pid):
        self.con.execute("DELETE FROM products WHERE id=?", (pid,))
        self.con.commit()

    # --- order & event
    def create_order(self, uid, alamat, kurir, metode, ongkir, cart):
        total = sum(ITEMS[i]["harga"] * q for i, q in cart.items()) + ongkir
        cur = self.con.execute(
            "INSERT INTO orders(user_id,tanggal,alamat,kurir,metode,ongkir,total) VALUES(?,?,?,?,?,?,?)",
            (uid, datetime.datetime.now().strftime("%d-%m-%Y %H:%M"), alamat, kurir, metode, ongkir, total))
        oid = cur.lastrowid
        for i, q in cart.items():
            self.con.execute("INSERT INTO order_items VALUES(?,?,?,?,?)",
                             (oid, i, ITEMS[i]["nama"], q, ITEMS[i]["harga"]))
        self.con.commit()
        return oid, total

    def orders_of(self, uid):
        rows = self.con.execute("SELECT id,tanggal,metode,total FROM orders WHERE user_id=? ORDER BY id DESC",
                                (uid,)).fetchall()
        return [(r, self.con.execute("SELECT nama,qty FROM order_items WHERE order_id=?", (r[0],)).fetchall())
                for r in rows]

    def join_event(self, uid, eid):
        try:
            self.con.execute("INSERT INTO event_join VALUES(?,?)", (uid, eid))
            self.con.commit()
            return True
        except sqlite3.IntegrityError:
            return False


def bind_click(w, cmd):
    try:
        w.bind("<Button-1>", lambda e: cmd(), add="+")
    except Exception:
        pass
    for c in w.winfo_children():
        bind_click(c, cmd)


# ----------------------------------------------------------------------
# APLIKASI
# ----------------------------------------------------------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} - Toko Buku Online")
        self.geometry("1340x840")
        self.minsize(1280, 700)
        self.configure(fg_color=BG)
        self.db = Database()
        self.reload_products()
        self.user = None            # (id, nama, role)
        self.cart = {}
        self.wishlist = set()
        self.cart_win = None
        self.admin_win = None
        self.banner_job = None
        self.event_count = {e["id"]: e["peserta"] for e in EVENTS}
        self.event_labels = {}
        self.refresh_view = self.show_home
        self.search_var = ctk.StringVar()
        self.cat_var = ctk.StringVar(value="Kategori")

        self.build_topbar()
        self.build_header()
        self.body = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.body.pack(fill="both", expand=True)
        self.show_home()

    def reload_products(self):
        PRODUCTS[:] = self.db.all_products()
        ITEMS.clear()
        ITEMS.update({p["id"]: p for p in PRODUCTS})

    # ------------------------------ header ------------------------------
    def build_topbar(self):
        bar = ctk.CTkFrame(self, fg_color=NAVY, corner_radius=0, height=36)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        ctk.CTkLabel(bar, text=f"🎄  Gratis ongkir pembelian di atas {rp(GRATIS_ONGKIR)}  •  Year End Sale s.d. 31 Desember 2026",
                     text_color="#C7D2FE", font=ctk.CTkFont(size=12)).pack(side="left", padx=60)
        links = {"Promo": self.show_promo,
                 "Toko Kami": lambda: mb.showinfo("Toko Kami", f"{APP_NAME} Padang, Jember, dan kota lainnya."),
                 "Hubungi Kami": lambda: mb.showinfo("Hubungi Kami", f"Customer Care {APP_NAME}\nWA: 0812-0000-0000")}
        for t, cmd in links.items():
            ctk.CTkButton(bar, text=t, command=cmd, fg_color="transparent", hover_color="#312E81",
                          text_color="white", width=70, height=26,
                          font=ctk.CTkFont(size=12)).pack(side="right", padx=4)

    def build_header(self):
        head = ctk.CTkFrame(self, fg_color="white", corner_radius=0)
        head.pack(fill="x")
        row = ctk.CTkFrame(head, fg_color="white")
        row.pack(fill="x", padx=50, pady=(12, 4))
        logo = ctk.CTkFrame(row, fg_color="white", cursor="hand2")
        logo.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(logo, text="📚", font=ctk.CTkFont(size=28)).pack(side="left")
        ctk.CTkLabel(logo, text="Pustaka", text_color=PRIMARY, font=ctk.CTkFont(size=27, weight="bold")).pack(side="left")
        ctk.CTkLabel(logo, text="ku", text_color=ACCENT, font=ctk.CTkFont(size=27, weight="bold")).pack(side="left")
        bind_click(logo, self.show_home)

        ctk.CTkOptionMenu(row, values=ALL_CATS, variable=self.cat_var, width=130, height=40,
                          fg_color=PRIMARY_SOFT, button_color=PRIMARY_SOFT, button_hover_color="#E0E7FF",
                          text_color=PRIMARY, dropdown_fg_color="white", dropdown_text_color=TEXT,
                          font=ctk.CTkFont(size=14, weight="bold"), corner_radius=20,
                          command=self.pilih_kategori).pack(side="left", padx=(0, 12))

        box = ctk.CTkFrame(row, fg_color="#F3F4F6", corner_radius=22, height=44)
        box.pack(side="left", fill="x", expand=True, padx=6)
        box.pack_propagate(False)
        ctk.CTkLabel(box, text="🔍", font=ctk.CTkFont(size=15)).pack(side="left", padx=(16, 0))
        ent = ctk.CTkEntry(box, textvariable=self.search_var, border_width=0, fg_color="#F3F4F6",
                           placeholder_text="Cari produk, judul buku, atau penulis", height=38)
        ent.pack(side="left", fill="x", expand=True, padx=6)
        ent.bind("<Return>", lambda e: self.cari())
        ctk.CTkButton(box, text="Cari", width=70, height=34, corner_radius=17, fg_color=PRIMARY,
                      hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"),
                      command=self.cari).pack(side="right", padx=5)

        self.cart_btn = ctk.CTkButton(row, text="🛒  0", width=80, height=40, corner_radius=20,
                                      fg_color=PRIMARY_SOFT, hover_color="#E0E7FF", text_color=PRIMARY,
                                      font=ctk.CTkFont(size=14, weight="bold"), command=self.open_cart)
        self.cart_btn.pack(side="left", padx=10)
        self.auth_frame = ctk.CTkFrame(row, fg_color="white")
        self.auth_frame.pack(side="left")
        self.refresh_auth()

        sug = ctk.CTkFrame(head, fg_color="white")
        sug.pack(fill="x", padx=50, pady=(0, 8))
        ctk.CTkLabel(sug, text="Populer:", text_color=MUTED, font=ctk.CTkFont(size=12)).pack(side="left", padx=(160, 4))
        for s in SARAN:
            ctk.CTkButton(sug, text=s, fg_color="transparent", hover_color=PRIMARY_SOFT, text_color=MUTED,
                          width=10, height=22, corner_radius=11, font=ctk.CTkFont(size=12),
                          command=lambda s=s: self.cari(s)).pack(side="left", padx=3)
        ctk.CTkFrame(self, height=1, fg_color=BORDER, corner_radius=0).pack(fill="x")

    def refresh_auth(self):
        for w in self.auth_frame.winfo_children():
            w.destroy()
        if self.user:
            ctk.CTkLabel(self.auth_frame, text=f"👤 {self.user[1].split()[0]}", text_color=TEXT,
                         font=ctk.CTkFont(weight="bold")).pack(side="left", padx=6)
            if self.user[2] == "admin":
                ctk.CTkButton(self.auth_frame, text="⚙ Admin", width=80, height=38, corner_radius=19,
                              fg_color=ACCENT, hover_color="#D97706", text_color="#1F2937",
                              font=ctk.CTkFont(weight="bold"), command=self.open_admin).pack(side="left", padx=3)
            else:
                ctk.CTkButton(self.auth_frame, text="Pesanan", width=80, height=38, corner_radius=19,
                              fg_color="white", text_color=PRIMARY, border_width=1, border_color=PRIMARY,
                              hover_color=PRIMARY_SOFT, command=self.open_orders).pack(side="left", padx=3)
            ctk.CTkButton(self.auth_frame, text="Keluar", width=70, height=38, corner_radius=19,
                          fg_color=PRIMARY, hover_color=PRIMARY_DARK, command=self.logout).pack(side="left", padx=3)
        else:
            ctk.CTkButton(self.auth_frame, text="Masuk", width=90, height=40, corner_radius=20, fg_color="white",
                          text_color=PRIMARY, border_width=2, border_color=PRIMARY, hover_color=PRIMARY_SOFT,
                          font=ctk.CTkFont(weight="bold"),
                          command=lambda: self.open_auth("masuk")).pack(side="left", padx=3)
            ctk.CTkButton(self.auth_frame, text="Daftar", width=90, height=40, corner_radius=20, fg_color=PRIMARY,
                          hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"),
                          command=lambda: self.open_auth("daftar")).pack(side="left", padx=3)

    def update_cart_badge(self):
        self.cart_btn.configure(text=f"🛒  {sum(self.cart.values())}")

    # ------------------------------ navigasi ------------------------------
    def clear_body(self):
        if self.banner_job:
            self.after_cancel(self.banner_job)
            self.banner_job = None
        for w in self.body.winfo_children():
            w.destroy()
        try:
            self.body._parent_canvas.yview_moveto(0)
        except Exception:
            pass

    def pilih_kategori(self, cat):
        self.cat_var.set("Kategori")
        self.show_category(cat)

    def show_category(self, cat):
        self.refresh_view = lambda: self.show_category(cat)
        if cat == "New Arrival":
            items = [p for p in PRODUCTS if p["tipe"] == "preorder"]
        else:
            items = [p for p in PRODUCTS if p["kat"] == cat and p["tipe"] != "event"]
        self.show_results(f"Kategori: {cat}", items)

    def cari(self, q=None):
        if q is not None:
            self.search_var.set(q)
        raw = self.search_var.get().strip()
        if not raw:
            self.show_home()
            return
        self.refresh_view = self.cari
        q = raw.lower()
        items = [p for p in PRODUCTS if p["tipe"] != "event" and
                 q in (p["nama"] + " " + p["brand"] + " " + p["kat"]).lower()]
        self.show_results(f'Hasil pencarian "{raw}"', items)

    def show_vendor(self, v):
        self.refresh_view = lambda: self.show_vendor(v)
        self.show_results(f"Official Store: {v}", [p for p in PRODUCTS if p["brand"] == v])

    def sale_items(self):
        return [p for p in PRODUCTS if p["tipe"] == "ready" and diskon(p) >= 40]

    def show_promo(self):
        self.refresh_view = self.show_promo
        self.show_results("Semua Promo", [p for p in PRODUCTS if diskon(p) > 0 and p["tipe"] != "event"])

    def show_sale(self):
        self.refresh_view = self.show_sale
        self.show_results("Year End Sale", self.sale_items())

    def show_preorder(self):
        self.refresh_view = self.show_preorder
        self.show_results("Serba Pre-Order", [p for p in PRODUCTS if p["tipe"] == "preorder"])

    def show_results(self, title, items):
        self.clear_body()
        top = ctk.CTkFrame(self.body, fg_color="transparent")
        top.pack(fill="x", padx=60, pady=(24, 6))
        ctk.CTkButton(top, text="← Beranda", width=100, height=34, corner_radius=17, fg_color="white",
                      text_color=PRIMARY, hover_color=PRIMARY_SOFT, border_width=1, border_color=BORDER,
                      command=self.show_home).pack(side="left")
        ctk.CTkLabel(top, text=title, text_color=TEXT, font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=16)
        ctk.CTkLabel(top, text=f"{len(items)} produk", text_color=MUTED).pack(side="left")
        if not items:
            ctk.CTkLabel(self.body, text="😕\nBelum ada produk di sini. Coba kata kunci atau kategori lain.",
                         text_color=MUTED, font=ctk.CTkFont(size=16)).pack(pady=100)
        else:
            self.card_grid(self.body, items, cols=6)
        self.build_footer()

    # ------------------------------ komponen ------------------------------
    def section_title(self, text, link_cmd=None):
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", padx=60, pady=(36, 8))
        ctk.CTkFrame(row, width=6, height=28, corner_radius=3, fg_color=ACCENT).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(row, text=text, text_color=TEXT, font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        if link_cmd:
            ctk.CTkButton(row, text="Lihat Semua →", command=link_cmd, fg_color="transparent",
                          hover_color=PRIMARY_SOFT, text_color=PRIMARY, width=100,
                          font=ctk.CTkFont(weight="bold")).pack(side="right")

    def card_grid(self, parent, items, cols=6, w=184):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=54, pady=4)
        for i, p in enumerate(items):
            self.product_card(grid, p, w).grid(row=i // cols, column=i % cols, padx=6, pady=8, sticky="n")

    def product_card(self, parent, p, w=184):
        iw, ih = w - 20, (124 if w < 250 else 160)
        card = ctk.CTkFrame(parent, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=16)
        foto = load_photo(foto_abs(p.get("foto")), iw, ih)
        if foto:
            ctk.CTkLabel(card, text="", image=foto, width=iw, height=ih).pack(padx=10, pady=(10, 6))
        else:
            box = ctk.CTkFrame(card, fg_color=p["warna"], corner_radius=14, width=iw, height=ih)
            box.pack(padx=10, pady=(10, 6))
            box.pack_propagate(False)
            ctk.CTkLabel(box, text=p["emoji"], font=ctk.CTkFont(size=48)).pack(expand=True)
        y = 18
        if p["tipe"] == "preorder":
            ctk.CTkLabel(card, text=" PRE-ORDER ", fg_color=ACCENT, text_color="#1F2937", corner_radius=8,
                         font=ctk.CTkFont(size=10, weight="bold")).place(x=18, y=y)
            y += 26
        if diskon(p):
            ctk.CTkLabel(card, text=f" -{diskon(p)}% ", fg_color=DANGER, text_color="white", corner_radius=8,
                         font=ctk.CTkFont(size=11, weight="bold")).place(x=18, y=y)
        heart = ctk.CTkButton(card, text="♥", width=30, height=30, corner_radius=15, fg_color="white",
                              hover_color="#FEE2E2", font=ctk.CTkFont(size=16),
                              text_color=DANGER if p["id"] in self.wishlist else "#9CA3AF")
        heart.configure(command=lambda: self.toggle_wish(p["id"], heart))
        heart.place(x=w - 46, y=16)

        ctk.CTkLabel(card, text=f"★ N/A  •  {p['terjual']} terjual", text_color=MUTED,
                     font=ctk.CTkFont(size=11)).pack(anchor="w", padx=12)
        ctk.CTkLabel(card, text=p["brand"], text_color=PRIMARY, font=ctk.CTkFont(size=11, weight="bold"),
                     wraplength=w - 24, justify="left", anchor="w").pack(anchor="w", padx=12)
        ctk.CTkLabel(card, text=p["nama"], text_color=TEXT, wraplength=w - 26, justify="left", anchor="nw",
                     height=52 if w < 250 else 24, font=ctk.CTkFont(size=12)).pack(anchor="w", padx=12)
        pr = ctk.CTkFrame(card, fg_color=CARD)
        pr.pack(anchor="w", padx=12, pady=(2, 0))
        ctk.CTkLabel(pr, text=rp(p["harga"]), text_color=TEXT, font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        if diskon(p):
            ctk.CTkLabel(pr, text=rp(p["coret"]), text_color="#9CA3AF",
                         font=ctk.CTkFont(size=10, overstrike=True)).pack(side="left", padx=5)
        label = "Pre-Order" if p["tipe"] == "preorder" else "+ Keranjang"
        btn = ctk.CTkButton(card, text=label, height=32, corner_radius=16, fg_color=PRIMARY,
                            hover_color=PRIMARY_DARK, font=ctk.CTkFont(size=12, weight="bold"))
        btn.configure(command=lambda: self.add_cart(p["id"], btn, label))
        btn.pack(fill="x", padx=12, pady=(8, 12))
        return card

    def toggle_wish(self, pid, btn):
        if pid in self.wishlist:
            self.wishlist.discard(pid)
            btn.configure(text_color="#9CA3AF")
        else:
            self.wishlist.add(pid)
            btn.configure(text_color=DANGER)

    def add_cart(self, pid, btn=None, label=""):
        self.cart[pid] = self.cart.get(pid, 0) + 1
        self.update_cart_badge()
        if btn is not None:
            btn.configure(text="✓ Ditambahkan", fg_color="#10B981", hover_color="#059669")
            self.after(900, lambda: btn.winfo_exists() and btn.configure(
                text=label, fg_color=PRIMARY, hover_color=PRIMARY_DARK))
        if self.cart_win and self.cart_win.winfo_exists():
            self.refresh_cart()

    def banner_label(self, parent, img, cmd):
        lb = ctk.CTkLabel(parent, text="", image=img, cursor="hand2")
        lb.bind("<Button-1>", lambda e: cmd())
        return lb

    # ------------------------------ beranda ------------------------------
    def show_home(self):
        self.refresh_view = self.show_home
        self.clear_body()
        self.search_var.set("")
        self.build_banner()
        self.build_chips()

        po = [p for p in PRODUCTS if p["tipe"] == "preorder"][:4]
        self.section_title("Serba Pre-Order", self.show_preorder)
        self.card_grid(self.body, po, cols=4, w=290)

        self.section_title("Kategori Terlaris")
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", padx=54)
        for i, (c, (c1, c2)) in enumerate(zip(TERLARIS, TERLARIS_WARNA)):
            img = render_banner(228, 124, c1, c2, title=c, desc="Lihat koleksi →", title_size=19,
                                desc_size=12, seed=i, radius=18, pad=20, text_w=0.8)
            self.banner_label(row, img, lambda c=c: self.show_category(c)).grid(row=0, column=i, padx=6, pady=6)

        sale = self.sale_items()
        self.section_title("Year End Sale", self.show_sale)
        self.card_grid(self.body, sale[:6], cols=6)

        self.section_title("Official Store")
        vrow = ctk.CTkFrame(self.body, fg_color="transparent")
        vrow.pack(fill="x", padx=54)
        for i, v in enumerate(VENDORS):
            c = ctk.CTkFrame(vrow, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=16,
                             width=164, height=140, cursor="hand2")
            c.grid(row=0, column=i, padx=6, pady=8)
            c.pack_propagate(False)
            ctk.CTkLabel(c, text=v[0].upper(), width=56, height=56, corner_radius=28, fg_color=VENDOR_WARNA[i],
                         text_color="white", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(18, 6))
            ctk.CTkLabel(c, text=v, wraplength=140, text_color=TEXT, font=ctk.CTkFont(size=12)).pack()
            bind_click(c, lambda v=v: self.show_vendor(v))

        self.build_promo_banners()
        self.build_events()
        self.build_footer()

    BANNERS = [
        ("#4338CA", "#7C3AED", "Tersedia Sekarang", "NINTENDO SWITCH 2", "Dijual 10 Desember 2026", "Belanja Sekarang"),
        ("#0EA5E9", "#2563EB", "Layanan Baru", "Beli & Pasang e-Meterai Resmi", "100% resmi & aman  •  Proses kilat", "Beli e-Meterai"),
        ("#F97316", "#DC2626", "Year End Sale", "Diskon hingga 60%", "Tas, boneka & aksesori pilihan", "Lihat Promo"),
        ("#059669", "#0D9488", "Special Offer", "Cuma nambah 30k, dapat E-Book", "Buku-buku pilihan Pustakaku", "Lihat E-Book"),
        ("#DB2777", "#9333EA", "Serba Pre-Order", "Bonus eksklusif setiap pembelian buku", "Cek pre-order terbaru", "Pre-Order"),
    ]

    def build_banner(self):
        wrap_ = ctk.CTkFrame(self.body, fg_color="transparent")
        wrap_.pack(fill="x", padx=54, pady=(22, 4))
        acts = [self.show_promo,
                lambda: mb.showinfo("e-Meterai", "Fitur beli & pasang e-Meterai (contoh tampilan)."),
                self.show_sale, lambda: self.show_category(DIGITAL), self.show_preorder]
        n = len(self.BANNERS)
        self.banner_imgs = [render_banner(820, 400, c1, c2, tag, t, d, cta, title_size=44, desc_size=18,
                                          dots=n, active=i, seed=i)
                            for i, (c1, c2, tag, t, d, cta) in enumerate(self.BANNERS)]
        self.banner_acts = acts
        self.banner_idx = 0
        self.b_label = ctk.CTkLabel(wrap_, text="", image=self.banner_imgs[0], cursor="hand2")
        self.b_label.pack(side="left", padx=(6, 14))
        self.b_label.bind("<Button-1>", lambda e: self.banner_acts[self.banner_idx]())

        right = ctk.CTkFrame(wrap_, fg_color="transparent")
        right.pack(side="left", fill="y")
        s1 = render_banner(380, 190, "#F59E0B", "#EF4444", "Alat Tulis & Seni", "Diskon 15%",
                           "Perlengkapan kreatif pilihan", "", title_size=32, desc_size=14, seed=1, pad=26, text_w=0.8)
        s2 = render_banner(380, 190, "#6D28D9", "#2563EB", "Special Offer", "Tambah 30k dapat E-Book",
                           "Akses lewat aplikasi & website", "", title_size=26, desc_size=14, seed=0, pad=26, text_w=0.8)
        self.banner_label(right, s1, lambda: self.show_category("Stationery")).pack(pady=(0, 20))
        self.banner_label(right, s2, lambda: self.show_category(DIGITAL)).pack()
        self.banner_job = self.after(3500, self.next_banner)

    def next_banner(self):
        if not self.b_label.winfo_exists():
            return
        self.banner_idx = (self.banner_idx + 1) % len(self.banner_imgs)
        self.b_label.configure(image=self.banner_imgs[self.banner_idx])
        self.banner_job = self.after(3500, self.next_banner)

    def build_chips(self):
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(pady=(26, 0))
        for i, (ic, name) in enumerate(CHIPS):
            ctk.CTkButton(row, text=f"{ic}  {name}", width=140, height=56, fg_color=CARD, text_color=TEXT,
                          border_width=1, border_color=BORDER, hover_color=PRIMARY_SOFT, corner_radius=28,
                          font=ctk.CTkFont(size=14), command=lambda n=name: self.show_category(n)
                          ).grid(row=0, column=i, padx=5)

    def build_promo_banners(self):
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", padx=54, pady=(36, 4))
        big = render_banner(790, 260, "#F59E0B", "#F97316", "Baca di mana saja", f"{DIGITAL}",
                            "Inspirasi di ujung jari", "Akses Sekarang", title_size=42, seed=0)
        self.banner_label(row, big, lambda: self.show_category(DIGITAL)).pack(side="left", padx=(6, 14))
        col = ctk.CTkFrame(row, fg_color="transparent")
        col.pack(side="left")
        m = render_banner(390, 120, "#2563EB", "#4F46E5", "", "Mitra Pustakaku",
                          "Makin banyak transaksi, makin untung!", "", title_size=24, desc_size=13, seed=1, pad=24, text_w=0.9)
        s = render_banner(390, 120, "#0D9488", "#0EA5E9", "", "Social Hub",
                          "Where interest and stories intersect", "", title_size=24, desc_size=13, seed=0, pad=24, text_w=0.9)
        self.banner_label(col, m, lambda: mb.showinfo("Mitra", "Program kemitraan reseller (contoh).")).pack(pady=(0, 20))
        self.banner_label(col, s, lambda: mb.showinfo("Social Hub", "Ruang berkumpul komunitas pembaca (contoh).")).pack()

    def build_events(self):
        self.section_title("Event")
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", padx=54)
        self.event_labels = {}
        for i, e in enumerate(EVENTS):
            c = ctk.CTkFrame(row, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=16,
                             width=388, height=230)
            c.grid(row=0, column=i, padx=6, pady=8)
            c.pack_propagate(False)
            ctk.CTkFrame(c, fg_color=e["warna"], height=8, corner_radius=4).pack(fill="x", padx=14, pady=(12, 0))
            ctk.CTkLabel(c, text=e["nama"], wraplength=350, justify="left", anchor="w", text_color=TEXT,
                         font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=18, pady=(10, 4))
            ctk.CTkLabel(c, text="📅  " + e["waktu"], wraplength=350, justify="left", text_color=MUTED,
                         font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18)
            ctk.CTkLabel(c, text="📍  " + e["lokasi"], text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18)
            if e["peserta"] is not None:
                lbl = ctk.CTkLabel(c, text=f"👥 {self.event_count[e['id']]}+ sudah bergabung",
                                   text_color=PRIMARY, font=ctk.CTkFont(size=12, weight="bold"))
                lbl.pack(anchor="w", padx=18, pady=(6, 0))
                self.event_labels[e["id"]] = lbl
            bot = ctk.CTkFrame(c, fg_color=CARD)
            bot.pack(side="bottom", fill="x", padx=18, pady=12)
            ctk.CTkLabel(bot, text=rp(e["harga"]) if e["harga"] else "Gratis", text_color=TEXT,
                         font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
            ctk.CTkButton(bot, text="Gabung", width=90, height=34, corner_radius=17, fg_color=PRIMARY,
                          hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"),
                          command=lambda e=e: self.gabung_event(e)).pack(side="right")

    def gabung_event(self, e):
        if e["harga"] > 0:
            if e["id"] not in ITEMS:
                mb.showinfo("Event", "Event ini belum tersedia.")
                return
            self.add_cart(e["id"])
            mb.showinfo("Event", f"'{e['nama']}' masuk keranjang.\nSelesaikan pembayaran lewat Checkout.")
            return
        if not self.user:
            mb.showinfo("Event", "Silakan Masuk terlebih dahulu untuk bergabung.")
            self.open_auth("masuk")
            return
        if self.db.join_event(self.user[0], e["id"]):
            self.event_count[e["id"]] += 1
            lbl = self.event_labels.get(e["id"])
            if lbl and lbl.winfo_exists():
                lbl.configure(text=f"👥 {self.event_count[e['id']]}+ sudah bergabung")
            mb.showinfo("Event", f"Berhasil bergabung di:\n{e['nama']}\n{e['waktu']}\n{e['lokasi']}")
        else:
            mb.showinfo("Event", "Anda sudah terdaftar di event ini.")

    def build_footer(self):
        top = ctk.CTkFrame(self.body, fg_color="transparent")
        top.pack(fill="x", padx=60, pady=(40, 14))
        ctk.CTkLabel(top, text=f"📚 {APP_NAME}", text_color=PRIMARY,
                     font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        ctk.CTkLabel(top, text="Toko buku online terlengkap dan terpercaya", text_color=MUTED,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(side="right")
        foot = ctk.CTkFrame(self.body, fg_color=NAVY, corner_radius=0)
        foot.pack(fill="x")
        kolom = {f"Produk {APP_NAME}": ["Affiliate", "Mitra"],
                 "Informasi Berbelanja": ["Berbelanja", "Pembayaran", "Pengiriman"],
                 f"Tentang {APP_NAME}": ["Tentang Kami", "Toko Kami"],
                 "Lainnya": ["Blog", "Syarat & Ketentuan", "Kebijakan Privasi", "Hubungi Kami", "Kerja Sama"]}
        for i, (h, links) in enumerate(kolom.items()):
            f = ctk.CTkFrame(foot, fg_color=NAVY)
            f.grid(row=0, column=i, sticky="n", padx=(70, 24), pady=28)
            ctk.CTkLabel(f, text=h, text_color="white", font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", pady=(0, 4))
            for l in links:
                ctk.CTkButton(f, text=l, fg_color="transparent", hover=False, text_color="#C7D2FE", height=22,
                              anchor="w", width=10, font=ctk.CTkFont(size=12),
                              command=lambda l=l: self.info_footer(l)).pack(anchor="w")
        app = ctk.CTkFrame(foot, fg_color=NAVY)
        app.grid(row=0, column=4, sticky="n", padx=30, pady=28)
        ctk.CTkLabel(app, text="Aplikasi Seluler Kami", text_color="white",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(app, text=f"Download aplikasi {APP_NAME}\ntersedia di iOS dan Android",
                     text_color="#C7D2FE", justify="left").pack(anchor="w", pady=4)
        r = ctk.CTkFrame(app, fg_color=NAVY)
        r.pack(anchor="w")
        for t in ("  App Store  ", "  Google Play  "):
            ctk.CTkLabel(r, text=t, fg_color="#312E81", text_color="white", corner_radius=8,
                         height=34).pack(side="left", padx=3)
        ctk.CTkLabel(foot, text=f"© 2026 {APP_NAME} (kuis praktek)", text_color="#818CF8").grid(
            row=1, column=0, columnspan=5, sticky="w", padx=70, pady=(0, 16))

    def info_footer(self, nama):
        isi = {"Pembayaran": "Metode: " + ", ".join(BAYAR),
               "Pengiriman": "Kurir: " + ", ".join(f"{k} {rp(v)}" for k, v in KURIR.items())}
        mb.showinfo(nama, isi.get(nama, f"Halaman '{nama}' (contoh)."))

    # ------------------------------ akun ------------------------------
    def open_auth(self, mode="masuk"):
        win = ctk.CTkToplevel(self, fg_color="white")
        win.title("Masuk" if mode == "masuk" else "Daftar")
        win.geometry("400x" + ("470" if mode == "daftar" else "420"))
        win.after(150, win.focus)
        ctk.CTkLabel(win, text=f"📚 {APP_NAME}", text_color=PRIMARY, font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(24, 2))
        ctk.CTkLabel(win, text="Masuk ke akun Anda" if mode == "masuk" else "Buat akun baru",
                     text_color=MUTED, font=ctk.CTkFont(size=14)).pack(pady=(0, 14))
        nama = ctk.CTkEntry(win, placeholder_text="Nama lengkap", width=310, height=40, corner_radius=20)
        email = ctk.CTkEntry(win, placeholder_text="Email", width=310, height=40, corner_radius=20)
        pw = ctk.CTkEntry(win, placeholder_text="Kata sandi (min. 6 karakter)", show="•", width=310, height=40, corner_radius=20)
        if mode == "daftar":
            nama.pack(pady=6)
        email.pack(pady=6)
        pw.pack(pady=6)

        def submit():
            em, pa = email.get().strip(), pw.get()
            if "@" not in em or len(pa) < 6:
                mb.showwarning("Validasi", "Email harus valid dan kata sandi minimal 6 karakter.", parent=win)
                return
            if mode == "daftar":
                nm = nama.get().strip()
                if not nm:
                    mb.showwarning("Validasi", "Nama wajib diisi.", parent=win)
                    return
                uid = self.db.register(nm, em, pa)
                if uid is None:
                    mb.showerror("Daftar", "Email sudah terdaftar.", parent=win)
                    return
                self.user = (uid, nm, "user")
            else:
                row = self.db.login(em, pa)
                if not row:
                    mb.showerror("Masuk", "Email atau kata sandi salah.", parent=win)
                    return
                self.user = row
            self.refresh_auth()
            win.destroy()

        ctk.CTkButton(win, text="Masuk" if mode == "masuk" else "Daftar", width=310, height=42, corner_radius=21,
                      fg_color=PRIMARY, hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"),
                      command=submit).pack(pady=14)
        alt = "Belum punya akun? Daftar" if mode == "masuk" else "Sudah punya akun? Masuk"
        ctk.CTkButton(win, text=alt, fg_color="transparent", hover=False, text_color=PRIMARY,
                      command=lambda: (win.destroy(), self.open_auth("daftar" if mode == "masuk" else "masuk"))).pack()
        if mode == "masuk":
            ctk.CTkLabel(win, text="Admin demo: admin@pustakaku.id / admin123", text_color=MUTED,
                         font=ctk.CTkFont(size=11)).pack(pady=(10, 0))

    def logout(self):
        self.user = None
        self.refresh_auth()

    # ------------------------------ keranjang ------------------------------
    def open_cart(self):
        if not (self.cart_win and self.cart_win.winfo_exists()):
            self.cart_win = ctk.CTkToplevel(self, fg_color="white")
            self.cart_win.title("Keranjang Belanja")
            self.cart_win.geometry("640x580")
        self.refresh_cart()
        self.cart_win.after(150, self.cart_win.focus)

    def refresh_cart(self):
        win = self.cart_win
        for w in win.winfo_children():
            w.destroy()
        ctk.CTkLabel(win, text="🛒 Keranjang Belanja", text_color=TEXT,
                     font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=22, pady=(18, 6))
        if not self.cart:
            ctk.CTkLabel(win, text="Keranjang kamu masih kosong", text_color=MUTED).pack(pady=100)
            return
        lst = ctk.CTkScrollableFrame(win, fg_color="white", height=350)
        lst.pack(fill="both", expand=True, padx=15)
        for pid, q in list(self.cart.items()):
            p = ITEMS[pid]
            r = ctk.CTkFrame(lst, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=14)
            r.pack(fill="x", pady=5, padx=4)
            foto = load_photo(foto_abs(p.get("foto")), 56, 56, 10)
            if foto:
                ctk.CTkLabel(r, text="", image=foto, width=56, height=56).pack(side="left", padx=10, pady=8)
            else:
                ctk.CTkLabel(r, text=p["emoji"], width=56, height=56, corner_radius=10, fg_color=p["warna"],
                             font=ctk.CTkFont(size=26)).pack(side="left", padx=10, pady=8)
            info = ctk.CTkFrame(r, fg_color=CARD)
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=p["nama"], wraplength=230, justify="left", anchor="w", text_color=TEXT).pack(anchor="w")
            ctk.CTkLabel(info, text=rp(p["harga"]), text_color=PRIMARY, font=ctk.CTkFont(weight="bold")).pack(anchor="w")
            ctl = ctk.CTkFrame(r, fg_color=CARD)
            ctl.pack(side="right", padx=10)
            ctk.CTkButton(ctl, text="−", width=28, height=28, corner_radius=14, fg_color=PRIMARY_SOFT,
                          text_color=PRIMARY, hover_color="#E0E7FF",
                          command=lambda i=pid: self.ubah_qty(i, -1)).pack(side="left")
            ctk.CTkLabel(ctl, text=str(q), width=30).pack(side="left")
            ctk.CTkButton(ctl, text="+", width=28, height=28, corner_radius=14, fg_color=PRIMARY_SOFT,
                          text_color=PRIMARY, hover_color="#E0E7FF",
                          command=lambda i=pid: self.ubah_qty(i, 1)).pack(side="left")
            ctk.CTkButton(ctl, text="🗑", width=28, height=28, fg_color="transparent", text_color=DANGER,
                          hover_color="#FEE2E2", command=lambda i=pid: self.ubah_qty(i, -999)).pack(side="left", padx=(6, 0))
        sub = sum(ITEMS[i]["harga"] * q for i, q in self.cart.items())
        bar = ctk.CTkFrame(win, fg_color=PRIMARY_SOFT, corner_radius=16)
        bar.pack(fill="x", padx=18, pady=14)
        ctk.CTkLabel(bar, text="Subtotal", text_color=MUTED).pack(side="left", padx=(16, 6), pady=12)
        ctk.CTkLabel(bar, text=rp(sub), text_color=TEXT, font=ctk.CTkFont(size=19, weight="bold")).pack(side="left")
        ctk.CTkButton(bar, text="Checkout", fg_color=PRIMARY, hover_color=PRIMARY_DARK, width=130, height=38,
                      corner_radius=19, font=ctk.CTkFont(weight="bold"), command=self.checkout).pack(side="right", padx=14)

    def ubah_qty(self, pid, d):
        self.cart[pid] = self.cart.get(pid, 0) + d
        if self.cart[pid] <= 0:
            del self.cart[pid]
        self.update_cart_badge()
        self.refresh_cart()

    # ------------------------------ checkout ------------------------------
    def checkout(self):
        if not self.cart:
            return
        if not self.user:
            mb.showinfo("Checkout", "Silakan Masuk atau Daftar terlebih dahulu untuk checkout.", parent=self.cart_win)
            self.open_auth("masuk")
            return
        digital = all(ITEMS[i]["tipe"] in ("ebook", "event") for i in self.cart)
        win = ctk.CTkToplevel(self, fg_color="white")
        win.title("Checkout")
        win.geometry("540x640")
        win.after(150, win.focus)
        ctk.CTkLabel(win, text="Checkout", text_color=TEXT, font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=22, pady=(18, 0))
        ctk.CTkLabel(win, text=f"Pemesan: {self.user[1]}", text_color=MUTED).pack(anchor="w", padx=22)
        alamat = ctk.CTkTextbox(win, height=80, border_width=1, border_color=BORDER)
        kurir_var = ctk.StringVar(value=list(KURIR)[0])
        bayar_var = ctk.StringVar(value=BAYAR[0])
        if digital:
            ctk.CTkLabel(win, text="Pesanan digital/event: tidak perlu alamat & ongkir.", text_color=PRIMARY).pack(anchor="w", padx=22, pady=10)
        else:
            ctk.CTkLabel(win, text="Alamat pengiriman", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=22, pady=(12, 0))
            alamat.pack(fill="x", padx=22, pady=4)
            ctk.CTkLabel(win, text="Pengiriman", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=22, pady=(8, 0))
            for k, v in KURIR.items():
                ctk.CTkRadioButton(win, text=f"{k} - {rp(v)}", variable=kurir_var, value=k,
                                   command=lambda: ringkas()).pack(anchor="w", padx=32, pady=2)
        ctk.CTkLabel(win, text="Metode pembayaran", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=22, pady=(8, 0))
        for b in BAYAR:
            ctk.CTkRadioButton(win, text=b, variable=bayar_var, value=b).pack(anchor="w", padx=32, pady=2)
        ring = ctk.CTkLabel(win, text="", justify="left", font=ctk.CTkFont(size=13))
        ring.pack(anchor="w", padx=22, pady=12)

        def hitung():
            sub = sum(ITEMS[i]["harga"] * q for i, q in self.cart.items())
            ong = 0 if (digital or sub >= GRATIS_ONGKIR) else KURIR[kurir_var.get()]
            return sub, ong

        def ringkas():
            sub, ong = hitung()
            ket = "  (GRATIS ONGKIR 🎉)" if (not digital and ong == 0) else ""
            ring.configure(text=f"Subtotal : {rp(sub)}\nOngkir   : {rp(ong)}{ket}\nTOTAL    : {rp(sub + ong)}")
        ringkas()

        def bayar():
            al = alamat.get("1.0", "end").strip()
            if not digital and len(al) < 10:
                mb.showwarning("Checkout", "Alamat pengiriman wajib diisi (min. 10 karakter).", parent=win)
                return
            sub, ong = hitung()
            oid, total = self.db.create_order(self.user[0], al or "-", "Digital" if digital else kurir_var.get(),
                                              bayar_var.get(), ong, self.cart)
            struk = [f"PESANAN #{oid} BERHASIL DIBUAT", "=" * 44, f"Pemesan : {self.user[1]}",
                     f"Tanggal : {datetime.datetime.now():%d-%m-%Y %H:%M}", ""]
            for i, q in self.cart.items():
                struk.append(f"{ITEMS[i]['nama'][:26]:<26} x{q}  {rp(ITEMS[i]['harga'] * q)}")
            struk += ["", f"Ongkir  : {rp(ong)}", f"TOTAL   : {rp(total)}", f"Bayar   : {bayar_var.get()}",
                      f"Kode bayar: 8808{oid:010d}", "", "Selesaikan pembayaran dalam 24 jam."]
            self.cart.clear()
            self.update_cart_badge()
            win.destroy()
            self.refresh_cart()
            self.tampil_struk("\n".join(struk))

        ctk.CTkButton(win, text="Bayar Sekarang", height=42, corner_radius=21, fg_color=PRIMARY,
                      hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"),
                      command=bayar).pack(fill="x", padx=22, pady=8)

    def tampil_struk(self, teks):
        w = ctk.CTkToplevel(self, fg_color="white")
        w.title("Pesanan Berhasil")
        w.geometry("500x430")
        w.after(150, w.focus)
        tb = ctk.CTkTextbox(w, font=ctk.CTkFont(family="Courier New", size=12))
        tb.pack(fill="both", expand=True, padx=15, pady=15)
        tb.insert("1.0", teks)
        tb.configure(state="disabled")

    def open_orders(self):
        w = ctk.CTkToplevel(self, fg_color="white")
        w.title("Pesanan Saya")
        w.geometry("540x500")
        w.after(150, w.focus)
        ctk.CTkLabel(w, text="Pesanan Saya", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=20, pady=12)
        sf = ctk.CTkScrollableFrame(w, fg_color="white")
        sf.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        data = self.db.orders_of(self.user[0])
        if not data:
            ctk.CTkLabel(sf, text="Belum ada pesanan.", text_color=MUTED).pack(pady=60)
        for (oid, tgl, metode, total), its in data:
            c = ctk.CTkFrame(sf, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=14)
            c.pack(fill="x", pady=5)
            ctk.CTkLabel(c, text=f"#{oid}  •  {tgl}  •  {metode}", text_color=MUTED).pack(anchor="w", padx=14, pady=(10, 0))
            ctk.CTkLabel(c, text=", ".join(f"{n} x{q}" for n, q in its), wraplength=450, justify="left").pack(anchor="w", padx=14)
            ctk.CTkLabel(c, text=rp(total), text_color=PRIMARY, font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=14, pady=(0, 10))

    # ------------------------------ PANEL ADMIN ------------------------------
    def open_admin(self):
        if not self.user or self.user[2] != "admin":
            return
        if self.admin_win and self.admin_win.winfo_exists():
            self.admin_win.focus()
            return
        win = self.admin_win = ctk.CTkToplevel(self, fg_color="white")
        win.title("Panel Admin - Kelola Produk & Foto")
        win.geometry("1000x680")
        win.after(150, win.focus)
        self.adm = dict(sel=None, foto=None, src=None)

        left = ctk.CTkFrame(win, fg_color=BG, corner_radius=0, width=320)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        ctk.CTkLabel(left, text="Daftar Produk", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=16, pady=(16, 6))
        ctk.CTkButton(left, text="➕  Produk Baru", height=36, corner_radius=18, fg_color=PRIMARY,
                      hover_color=PRIMARY_DARK, command=self.admin_new).pack(fill="x", padx=16, pady=(0, 8))
        self.adm_list = ctk.CTkScrollableFrame(left, fg_color=BG)
        self.adm_list.pack(fill="both", expand=True, padx=6, pady=(0, 10))

        right = ctk.CTkFrame(win, fg_color="white")
        right.pack(side="left", fill="both", expand=True, padx=24, pady=16)
        self.adm_title = ctk.CTkLabel(right, text="Produk Baru", text_color=TEXT, font=ctk.CTkFont(size=20, weight="bold"))
        self.adm_title.pack(anchor="w")

        form = ctk.CTkFrame(right, fg_color="white")
        form.pack(fill="x", pady=10)
        self.f_nama = ctk.CTkEntry(form, width=330)
        self.f_brand = ctk.CTkEntry(form, width=330)
        self.f_kat = ctk.CTkComboBox(form, values=sorted(set(ALL_CATS)), width=330)
        self.f_tipe = ctk.CTkOptionMenu(form, values=["ready", "preorder", "ebook"], width=330, fg_color=PRIMARY_SOFT,
                                        button_color=PRIMARY, text_color=PRIMARY)
        self.f_harga = ctk.CTkEntry(form, width=330)
        self.f_coret = ctk.CTkEntry(form, width=330, placeholder_text="kosongkan jika tanpa diskon")
        self.f_terjual = ctk.CTkEntry(form, width=330)
        self.f_emoji = ctk.CTkEntry(form, width=330, placeholder_text="ikon cadangan jika belum ada foto")
        for i, (lbl, w) in enumerate([("Nama produk", self.f_nama), ("Brand / Toko", self.f_brand),
                                      ("Kategori", self.f_kat), ("Tipe", self.f_tipe), ("Harga (Rp)", self.f_harga),
                                      ("Harga coret (Rp)", self.f_coret), ("Terjual", self.f_terjual),
                                      ("Emoji", self.f_emoji)]):
            ctk.CTkLabel(form, text=lbl, text_color=MUTED, anchor="w", width=120).grid(row=i, column=0, sticky="w", pady=4)
            w.grid(row=i, column=1, pady=4, padx=6)

        photo = ctk.CTkFrame(form, fg_color=BG, corner_radius=16)
        photo.grid(row=0, column=2, rowspan=8, padx=20, sticky="n")
        self.adm_prev = ctk.CTkLabel(photo, text="", image=placeholder_img(240, 190))
        self.adm_prev.pack(padx=12, pady=(12, 6))
        ctk.CTkButton(photo, text="📷  Pilih Foto…", height=36, corner_radius=18, fg_color=ACCENT, hover_color="#D97706",
                      text_color="#1F2937", font=ctk.CTkFont(weight="bold"), command=self.admin_pick_photo).pack(fill="x", padx=12, pady=3)
        ctk.CTkButton(photo, text="Hapus Foto", height=32, corner_radius=16, fg_color="white", text_color=DANGER,
                      border_width=1, border_color=DANGER, hover_color="#FEE2E2",
                      command=self.admin_remove_photo).pack(fill="x", padx=12, pady=(3, 12))

        btns = ctk.CTkFrame(right, fg_color="white")
        btns.pack(anchor="w", pady=14)
        ctk.CTkButton(btns, text="💾  Simpan", width=140, height=40, corner_radius=20, fg_color=PRIMARY,
                      hover_color=PRIMARY_DARK, font=ctk.CTkFont(weight="bold"), command=self.admin_save).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btns, text="🗑  Hapus Produk", width=150, height=40, corner_radius=20, fg_color="white",
                      text_color=DANGER, border_width=1, border_color=DANGER, hover_color="#FEE2E2",
                      command=self.admin_delete).pack(side="left")
        ctk.CTkLabel(right, text=f"Foto disimpan di: {FOTO_DIR}", text_color=MUTED, font=ctk.CTkFont(size=11)).pack(anchor="w")
        self.admin_refresh_list()
        self.admin_new()

    def admin_refresh_list(self):
        for w in self.adm_list.winfo_children():
            w.destroy()
        for p in PRODUCTS:
            if p["tipe"] == "event":
                continue
            sel = p["id"] == self.adm["sel"]
            mark = "🖼" if p.get("foto") else "▫"
            ctk.CTkButton(self.adm_list, text=f"{mark}  {p['nama'][:34]}", anchor="w", height=34, corner_radius=10,
                          fg_color=PRIMARY if sel else "transparent", text_color="white" if sel else TEXT,
                          hover_color=PRIMARY_SOFT if not sel else PRIMARY,
                          command=lambda i=p["id"]: self.admin_select(i)).pack(fill="x", pady=1)

    def admin_set_preview(self):
        a = self.adm
        img = None
        if a["src"]:
            img = load_photo(a["src"], 240, 190)
        elif a["foto"]:
            img = load_photo(foto_abs(a["foto"]), 240, 190)
        self.adm_prev.configure(image=img or placeholder_img(240, 190))

    def admin_fill(self, p):
        def put(entry, val):
            entry.delete(0, "end")
            entry.insert(0, str(val))
        put(self.f_nama, p["nama"])
        put(self.f_brand, p["brand"])
        self.f_kat.set(p["kat"])
        self.f_tipe.set(p["tipe"] if p["tipe"] in ("ready", "preorder", "ebook") else "ready")
        put(self.f_harga, p["harga"])
        put(self.f_coret, p["coret"] if p["coret"] > p["harga"] else "")
        put(self.f_terjual, p["terjual"])
        put(self.f_emoji, p["emoji"])

    def admin_select(self, pid):
        p = ITEMS[pid]
        self.adm.update(sel=pid, foto=p.get("foto"), src=None)
        self.adm_title.configure(text=f"Ubah Produk  •  {pid}")
        self.admin_fill(p)
        self.admin_set_preview()
        self.admin_refresh_list()

    def admin_new(self):
        self.adm.update(sel=None, foto=None, src=None)
        self.adm_title.configure(text="Produk Baru")
        self.admin_fill(dict(nama="", brand=APP_NAME, kat="Toys", tipe="ready", harga="", coret=0,
                             terjual=0, emoji="🎁"))
        self.admin_set_preview()
        self.admin_refresh_list()

    def admin_pick_photo(self):
        path = filedialog.askopenfilename(parent=self.admin_win, title="Pilih foto produk",
                                          filetypes=[("Gambar", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"),
                                                     ("Semua file", "*.*")])
        if not path:
            return
        try:
            Image.open(path).verify()
        except Exception:
            mb.showerror("Foto", "File bukan gambar yang valid.", parent=self.admin_win)
            return
        self.adm["src"] = path
        self.admin_set_preview()

    def admin_remove_photo(self):
        self.adm.update(foto=None, src=None)
        self.admin_set_preview()

    def admin_save(self):
        nama = self.f_nama.get().strip()
        harga = to_int(self.f_harga.get())
        if not nama or harga <= 0:
            mb.showwarning("Admin", "Nama dan harga wajib diisi (harga > 0).", parent=self.admin_win)
            return
        coret = to_int(self.f_coret.get()) or harga
        coret = max(coret, harga)
        lama = ITEMS.get(self.adm["sel"]) if self.adm["sel"] else None
        pid = self.adm["sel"] or f"N{int(time.time())}"
        foto = self.adm["foto"]
        if self.adm["src"]:
            foto = simpan_foto(self.adm["src"], pid)
        p = dict(id=pid, nama=nama, brand=self.f_brand.get().strip() or APP_NAME,
                 kat=self.f_kat.get().strip() or "Toys", harga=harga, coret=coret,
                 terjual=to_int(self.f_terjual.get()), emoji=self.f_emoji.get().strip() or "🎁",
                 warna=lama["warna"] if lama else "#E0E7FF", tipe=self.f_tipe.get(), foto=foto)
        self.db.save_product(p)
        self.reload_products()
        self.adm.update(sel=pid, foto=foto, src=None)
        self.adm_title.configure(text=f"Ubah Produk  •  {pid}")
        self.admin_refresh_list()
        self.admin_set_preview()
        self.refresh_view()
        mb.showinfo("Admin", "Produk tersimpan. Tampilan toko sudah diperbarui.", parent=self.admin_win)

    def admin_delete(self):
        pid = self.adm["sel"]
        if not pid:
            return
        if not mb.askyesno("Hapus", f"Hapus produk '{ITEMS[pid]['nama']}'?", parent=self.admin_win):
            return
        self.db.delete_product(pid)
        self.cart.pop(pid, None)
        self.wishlist.discard(pid)
        self.update_cart_badge()
        self.reload_products()
        self.admin_new()
        self.refresh_view()


if __name__ == "__main__":
    App().mainloop()

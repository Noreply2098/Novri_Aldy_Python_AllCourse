"""Konfigurasi global aplikasi SIG UMKM."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "sig_umkm.db"
EXPORT_DIR = BASE_DIR / "exports"
ASSETS_DIR = BASE_DIR / "assets"
LOG_PATH = BASE_DIR / "sig_umkm.log"

APP_NAME = "SIG UMKM"
APP_FULL_NAME = "Sistem Informasi Geografis Pemetaan UMKM"
APP_VERSION = "1.0.0"
WILAYAH_NAMA = "Kisaran, Kabupaten Asahan, Sumatera Utara"

# Pusat peta awal: Kota Kisaran
MAP_CENTER = (2.9833, 99.6167)
MAP_ZOOM = 13
# Kotak perkiraan Kabupaten Asahan (lat_min, lon_min, lat_max, lon_max).
# Hanya dipakai untuk PERINGATAN bila koordinat jauh di luar wilayah.
ASAHAN_BBOX = (2.3, 99.0, 3.4, 100.2)

DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"

COLORS = {
    "primary": "#172B4D",
    "primary_hover": "#22386A",
    "secondary": "#2563EB",
    "secondary_hover": "#1D4ED8",
    "bg": "#F4F6F9",
    "card": "#FFFFFF",
    "text": "#263238",
    "accent": "#14B8A6",
    "accent_hover": "#0D9488",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "success": "#16A34A",
    "danger": "#DC2626",
    "danger_hover": "#B91C1C",
    "warning": "#D97706",
    "row_alt": "#F8FAFC",
}

# Kategori bawaan: (nama, warna marker Folium)
DEFAULT_KATEGORI = [
    ("Kuliner", "red"),
    ("Perdagangan", "blue"),
    ("Fashion", "purple"),
    ("Kerajinan", "orange"),
    ("Jasa", "green"),
    ("Pertanian", "darkgreen"),
    ("Lainnya", "gray"),
]

# Wilayah awal (tingkat kecamatan). Kelurahan ditambahkan admin lewat menu Wilayah.
DEFAULT_KECAMATAN = ["Kisaran Barat", "Kisaran Timur"]

# Warna marker yang didukung Folium -> kode hex (untuk legenda & grafik)
MARKER_COLORS = {
    "red": "#D33D2A",
    "blue": "#38A9DC",
    "green": "#72AF26",
    "purple": "#D252B9",
    "orange": "#F69730",
    "darkred": "#A23336",
    "lightred": "#FF8E7F",
    "beige": "#FFCB92",
    "darkblue": "#0067A3",
    "darkgreen": "#728224",
    "cadetblue": "#436978",
    "darkpurple": "#5B396B",
    "pink": "#FF91EA",
    "lightblue": "#8ADAFF",
    "lightgreen": "#BBF970",
    "gray": "#575757",
    "black": "#303030",
    "lightgray": "#A3A3A3",
}

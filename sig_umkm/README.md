# SIG UMKM — Sistem Informasi Geografis Pemetaan UMKM

Aplikasi desktop (Windows 10/11) untuk mengelola data UMKM dan menampilkan persebarannya pada peta
interaktif. Wilayah awal: **Kisaran, Kabupaten Asahan, Sumatera Utara**.

Teknologi: Python 3 · CustomTkinter · SQLite · Folium (OpenStreetMap) · pywebview · Pandas · OpenPyXL · ReportLab · Matplotlib.

## Struktur folder

```
sig_umkm/
├── main.py                 # titik masuk
├── app.py                  # jendela utama (login ⇄ sidebar + navbar + halaman)
├── config.py               # konstanta: warna tema, pusat peta, akun awal, kategori bawaan
├── requirements.txt
├── database/
│   ├── db.py               # koneksi, skema 4 tabel, data awal (dibuat otomatis)
│   ├── repositories.py     # CRUD & statistik
│   ├── security.py         # hashing password (PBKDF2-SHA256 + salt)
│   └── sig_umkm.db         # dibuat otomatis saat pertama dijalankan
├── modules/                # logika & halaman
│   ├── auth.py, auth_service.py          # login, ubah password
│   ├── dashboard_page.py                 # kartu statistik, grafik, UMKM terbaru
│   ├── umkm_page.py, umkm_dialogs.py     # CRUD UMKM, detail, geocoding alamat
│   ├── peta_page.py, map_service.py, map_window.py   # peta Folium
│   ├── kategori_page.py, wilayah_page.py
│   ├── laporan_page.py, report_service.py            # rekap, Excel, PDF, cetak
│   ├── geocoding_service.py              # Nominatim (gratis) + cek internet
│   ├── validators.py, demo_data.py, context.py
├── components/             # sidebar, navbar, tabel, kartu, grafik, tema
├── assets/
├── exports/                # hasil ekspor Excel/PDF dan peta_umkm.html
└── tests/                  # tes otomatis
```

## Instalasi

1. Pasang **Python 3.10 – 3.12** (disarankan 3.11/3.12) dari python.org; centang *Add Python to PATH*.
   > Python 3.13+ belum disarankan karena dukungan `pywebview`/`pythonnet` di Windows bisa belum tersedia.
2. Buka Command Prompt/PowerShell di folder `sig_umkm`, lalu:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. Peta dibuka dengan **WebView2** (sudah ada di Windows 11 dan umumnya di Windows 10 yang ter-update).
   Bila tidak ada, aplikasi otomatis membuka peta di browser bawaan.

## Menjalankan

```bat
python main.py
```

Database `database/sig_umkm.db` dibuat otomatis pada penjalankan pertama. Data tersimpan permanen di file tersebut.

## Akun administrator awal

| Username | Password   |
|----------|------------|
| `admin`  | `admin123` |

**Segera ganti password** lewat tombol *Ubah Password* di navbar. Password disimpan sebagai hash, bukan teks asli.
Peran `admin` dapat mengelola kategori dan wilayah serta data demo; peran `operator` (bila ditambahkan lewat database)
dapat mengelola data UMKM tetapi hanya melihat kategori/wilayah.

## Cara memakai (alur yang disarankan)

1. **Wilayah** → tambahkan kelurahan/desa pada kecamatan yang ada (awalnya hanya *Kisaran Barat* dan *Kisaran Timur*
   tingkat kecamatan; **periksa dan lengkapi sesuai data resmi**).
2. **Kategori** → gunakan 7 kategori bawaan atau tambah sendiri; tiap kategori punya warna marker.
3. **Data UMKM** → *Tambah UMKM*. Koordinat dapat diisi **manual** atau lewat tombol
   *Cari Koordinat dari Alamat* (geocoding Nominatim/OpenStreetMap, perlu internet, gratis tanpa kunci API).
   Periksa selalu hasil geocoding — alamat di daerah sering hanya ditemukan sampai tingkat jalan/kelurahan.
   Lebih akurat: ambil koordinat dari Google/OSM (klik kanan pada peta → salin koordinat) lalu isi manual.
4. **Peta Persebaran** → filter lalu *Tampilkan Peta*. Klik marker untuk popup informasi; tersedia kontrol
   lapisan per kategori, layar penuh, dan pencarian lokasi.
5. **Statistik & Laporan** → pilih filter, lalu *Excel*, *PDF*, atau *Cetak*. File tersimpan di `exports/`.

## Data demo

Dari **Dashboard** (admin) tombol *Muat Data Demo* menambahkan 8 baris berlabel **DATA DEMO**
(nama diawali `[DEMO]`, flag `is_demo`). Koordinatnya hanya perkiraan untuk menguji tampilan peta.
Tombol *Hapus Data Demo* menghapus semuanya tanpa menyentuh data nyata. Tidak ada data demo yang dimuat otomatis.

## Perilaku tanpa internet

- Aplikasi (CRUD, dashboard, laporan) tetap berfungsi penuh offline.
- Peta memerlukan internet (tile OpenStreetMap dan pustaka Leaflet). Saat offline, jendela peta menampilkan
  **daftar lokasi + koordinat** dan pesan penjelasan.
- Geocoding offline menampilkan pesan agar koordinat diisi manual.

## Pengujian

```bat
python -m unittest discover -s tests -v     :: logika: database, validasi, laporan, demo
python tests/smoke_gui_stub.py              :: uji asap GUI tanpa layar (memakai stub)
```

Tes ini tidak menggantikan uji manual di Windows. Daftar uji manual singkat:
login salah/benar → tambah/edit/hapus UMKM → validasi koordinat → Tampilkan Peta (online & offline) →
ekspor Excel/PDF → tutup lalu buka lagi aplikasi (data harus tetap ada).

## Catatan teknis

- **Peta di jendela terpisah.** `pywebview` memerlukan main-thread sendiri sehingga tidak bisa ditanam dalam jendela
  Tkinter. `map_service.py` membuat `exports/peta_umkm.html`, lalu `map_window.py` membukanya di proses terpisah.
- **Geocoding.** Memakai Nominatim publik: batas wajar ±1 permintaan/detik, wajib User-Agent (sudah diatur).
  Untuk pemakaian massal gunakan server Nominatim sendiri.
- **Integritas data.** Kategori/wilayah yang masih dipakai UMKM tidak bisa dihapus (foreign key `RESTRICT`).
- **Peringatan koordinat.** Koordinat di luar perkiraan Kabupaten Asahan memunculkan konfirmasi (bukan penolakan),
  untuk membantu mendeteksi latitude/longitude yang tertukar.
- **Log kesalahan:** `sig_umkm.log` di folder aplikasi.
- **Dibuat jadi .exe (opsional):** `pip install pyinstaller`, lalu `pyinstaller --noconfirm --windowed main.py`.
  Karena peta memakai proses terpisah, uji hasil .exe dengan teliti (atau gunakan opsi *Buka di Browser*).

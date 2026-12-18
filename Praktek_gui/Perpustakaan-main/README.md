# 📚 Pustakaku – Toko Buku Online (Python GUI)

Kuis Praktek: contoh program Python GUI yang tampilan dan proses sistemnya mengikuti web toko buku online (beranda, pre-order, year end sale, official store, event, keranjang, checkout).

Dibuat dengan **customtkinter**, **Pillow**, dan **SQLite**.

---

## ✨ Fitur

### Tampilan (mengikuti web toko)
- Top bar (Promo, Toko Kami, Hubungi Kami) dan header: logo, dropdown **Kategori**, pencarian, keranjang, **Masuk / Daftar**
- **Banner carousel** otomatis (gradasi) dengan indikator titik, plus 2 banner promo di sisi kanan
- Chip kategori cepat: Bags, New Arrival, Sport, English Books, Stationery, Toys, IT, Pustakaku Digital
- Bagian **Serba Pre-Order**, **Kategori Terlaris**, **Year End Sale**, **Official Store**
- Banner Pustakaku Digital, Mitra, dan Social Hub
- Bagian **Event** (gratis dan berbayar) dan footer lengkap

### Proses sistem
1. Cari produk, pilih kategori, atau klik Official Store
2. Tambah ke **keranjang**, ubah jumlah (+/−), atau hapus item
3. **Checkout** (wajib login/daftar)
4. Isi alamat, pilih kurir dan metode pembayaran
5. Pesanan tersimpan di database, struk dan kode bayar ditampilkan
6. Riwayat pesanan dapat dilihat lewat tombol **Pesanan**

Aturan khusus:
- **Gratis ongkir** untuk subtotal ≥ Rp250.000
- Pesanan **E-Book/Event** tidak memerlukan alamat dan ongkir
- Event gratis hanya bisa diikuti setelah login (jumlah peserta bertambah)
- Event berbayar masuk keranjang seperti produk biasa

### Panel Admin (kelola produk dan foto)
- Tambah, ubah, dan hapus produk
- **Unggah foto produk** (PNG, JPG, JPEG, WEBP, BMP, GIF) dengan pratinjau sebelum disimpan
- Produk tanpa foto otomatis memakai ikon emoji
- Setelah disimpan, tampilan toko langsung diperbarui

---

## 🧰 Kebutuhan

- Python 3.9 atau lebih baru (tkinter sudah termasuk pada instalasi Python Windows/macOS)
- Library:

```bash
pip install customtkinter pillow
```

> Pada Linux, jika tkinter belum ada: `sudo apt install python3-tk`

---

## ▶️ Cara Menjalankan

```bash
python pustakaku_app.py
```

File database `pustakaku.db` dan folder `foto_produk/` dibuat otomatis di folder yang sama dengan file program.

---

## 🔑 Akun Demo

| Peran | Email | Kata sandi |
|-------|-------|------------|
| Admin | `admin@pustakaku.id` | `admin123` |
| Pembeli | Daftar sendiri lewat tombol **Daftar** | min. 6 karakter |

---

## 🖼️ Cara Menambah Foto Produk (Admin)

1. Klik **Masuk**, lalu login sebagai admin
2. Klik tombol **⚙ Admin** di header
3. Pilih produk di daftar kiri (atau klik **➕ Produk Baru**)
4. Klik **📷 Pilih Foto…**, pilih gambar, lalu lihat pratinjaunya
5. Klik **💾 Simpan**. Foto langsung tampil di kartu produk dan di keranjang

Foto disalin ke folder `foto_produk/`. Tombol **Hapus Foto** mengembalikan produk ke ikon emoji. Penanda 🖼 di daftar menunjukkan produk yang sudah punya foto.

---

## 🗂️ Struktur File

```
.
├── pustakaku_app.py     # seluruh program
├── README.md
├── pustakaku.db         # database SQLite (otomatis)
└── foto_produk/         # foto produk dari admin (otomatis)
```

### Tabel database

| Tabel | Isi |
|-------|-----|
| `users` | akun (nama, email, kata sandi ter-hash, role `user`/`admin`) |
| `products` | produk (nama, brand, kategori, harga, harga coret, terjual, emoji, warna, tipe, foto) |
| `orders` | pesanan (tanggal, alamat, kurir, metode bayar, ongkir, total) |
| `order_items` | rincian barang pada tiap pesanan |
| `event_join` | peserta event yang sudah mendaftar |

Tipe produk: `ready` (barang biasa), `preorder`, `ebook`, `event`.

---

## 🛠️ Pemecahan Masalah

| Masalah | Solusi |
|---------|--------|
| `ModuleNotFoundError: No module named 'PIL'` | `pip install pillow` |
| `ModuleNotFoundError: No module named 'customtkinter'` | `pip install customtkinter` |
| Teks banner tampak kecil atau berbeda font | Program mencari font Segoe UI, Arial, lalu DejaVu. Tanpa ketiganya dipakai font bawaan Pillow |
| Ingin mengulang data dari awal | Tutup program, hapus `pustakaku.db` (dan folder `foto_produk/` bila perlu), lalu jalankan lagi |

---

## 📝 Catatan

- Data produk adalah **contoh** untuk keperluan kuis, termasuk beberapa judul dan harga yang diisi sendiri karena tidak terbaca penuh pada tampilan referensi.
- Pembayaran hanya simulasi: sistem membuat kode bayar, tanpa koneksi ke payment gateway.
- Kata sandi disimpan dalam bentuk hash SHA-256 dengan salt tetap, cukup untuk tugas kuliah tetapi belum standar produksi.
- Admin demo sebaiknya diganti jika program dipakai di luar keperluan kuis.

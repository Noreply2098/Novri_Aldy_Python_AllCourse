# SIPBANSOS
**Sistem Pendukung Keputusan Penerima Bantuan Sosial** — aplikasi desktop (CustomTkinter) dengan metode **Simple Additive Weighting (SAW)**. Tugas Pemrograman Python, materi GUI.

> Hasil aplikasi adalah rekomendasi berdasarkan simulasi data dan bobot, bukan keputusan resmi penetapan penerima bantuan sosial. Semua data bersifat sintetis.

## Akun demonstrasi
| Username | Password |
|---|---|
| admin | admin123 |

Password disimpan sebagai hash PBKDF2-SHA256 + salt di `data/users.json` (tidak ada plaintext).

## Instalasi
Butuh Python 3.11 atau lebih baru. Di Windows, Tkinter sudah ikut installer Python resmi.

```bash
cd SIPBANSOS
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
```
Linux: bila muncul `No module named tkinter`, pasang `sudo apt install python3-tk`.

## Menjalankan
```bash
python main.py
```
Menjalankan unit test:
```bash
python -m unittest discover -s tests -v
```

## Struktur folder
```
SIPBANSOS/
├── main.py                 entry point, login ↔ main window
├── requirements.txt
├── README.md, HASIL_PENGUJIAN.md
├── assets/icons, assets/images
├── data/                   users, kriteria, konversi, alternatif, hasil (.json)
├── ui/                     theme, login, main_window, dashboard, kriteria, konversi,
│                           alternatif, dummy, perhitungan, ranking, laporan
├── core/                   saw, normalisasi, scoring, validasi, defaults, dummy_gen
├── services/               storage, auth, report
└── tests/                  test_saw.py, test_validasi.py
```
GUI (`ui/`), perhitungan (`core/`), dan penyimpanan/laporan (`services/`) terpisah. Modul `core` tidak meng-import GUI.

## Keputusan teknis yang perlu diketahui
1. **Konversi angka memakai rentang.** Umur, Pendapatan, Jumlah Tanggungan, dan Desil diinput sebagai angka lalu dicocokkan ke rentang `batas bawah ≤ x < batas atas`. Kriteria lain memakai kategori teks.
2. **Arah skor.** Benefit: skor tinggi = lebih membutuhkan. Cost (Pendapatan, Desil, Aset): skor tinggi = lebih mampu sehingga kurang diprioritaskan. Umur memakai kelompok kerentanan (lansia & KRT sangat muda lebih tinggi dari usia produktif). Disabilitas: "Tidak ada" = skor 1.
3. **Ranking seri** diurutkan berdasarkan desil lebih rendah, lalu ID alternatif.
4. **Hasil kedaluwarsa otomatis.** Hasil menyimpan sidik jari (hash) data kriteria, konversi, dan alternatif. Bila salah satu berubah, hasil lama tidak ditampilkan dan ekspor dikunci sampai Hitung Ulang. Mengubah kuota tidak membuat hasil kedaluwarsa karena kuota tidak mengubah nilai SAW.
5. **Kriteria dinamis.** Kriteria baru wajib diberi aturan konversi dan nilai di setiap alternatif; jika belum lengkap perhitungan menolak berjalan dan menyebut alternatif/kriteria yang bermasalah. Mengubah atribut Benefit↔Cost meminta konfirmasi karena membalik arah prioritas.
6. **Nilai sama di satu kriteria.** Normalisasi menghasilkan 1,0 untuk semua alternatif (X/X); sah dan tidak ada pembagian nol karena skor minimal 1. Nilai kosong tidak pernah dianggap nol.
7. **File JSON rusak.** Saat start aplikasi menawarkan pemulihan; file lama diganti nama menjadi `*.rusak-<waktu>` (tidak dihapus). Penulisan file memakai file sementara + `os.replace` agar tidak tertimpa sebagian.
8. **Data dummy** ditandai `"dummy": true`, sehingga Hapus Data Dummy tidak menyentuh data manual. Data awal berisi 20 alternatif dummy (seed tetap, hasil konsisten).

## Panduan demonstrasi (±8 menit)
| No | Langkah | Yang ditunjukkan |
|---|---|---|
| 1 | Jalankan `python main.py` | Halaman login |
| 2 | Coba password salah, lalu `admin` / `admin123`; klik Tampil | Validasi login, toggle password |
| 3 | Dashboard | 4 kartu statistik, banner "belum ada hasil", grafik desil |
| 4 | Data Kriteria | 10 kriteria, total bobot 100% hijau. Edit C1 jadi 20% → indikator merah, kembalikan 10% |
| 5 | Konversi Skor | Pilih Pekerjaan, Pendapatan (rentang), Disabilitas; jelaskan arah Benefit/Cost |
| 6 | Data Dummy → Generate 20 Data | Konfirmasi, notifikasi, data manual tetap aman |
| 7 | Data Alternatif | Cari nama, filter desil/pekerjaan, tambah satu data manual |
| 8 | Perhitungan SAW → Proses Perhitungan | Jelaskan 6 tab: X → acuan max/min & R → W → Y → V → ranking |
| 9 | Hasil Ranking | Prioritas vs Cadangan, filter status, Lihat Detail (X, R, W×R per kriteria) |
| 10 | Dashboard → kuota 20 → Terapkan | Status prioritas dan grafik berubah, nilai SAW tetap |
| 11 | Ubah satu data alternatif, buka Hasil Ranking | Banner kedaluwarsa, lalu Hitung Ulang |
| 12 | Laporan → Ekspor PDF & Ekspor Excel | Buka kedua file hasil |

Tips: sebelum merekam, hapus folder `data/` bila ingin kembali ke data awal (dibuat ulang otomatis).

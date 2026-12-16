# Hasil Pengujian SIPBANSOS

## 1. Contoh perhitungan manual (tests/test_saw.py)
2 kriteria, 3 alternatif. C1 Benefit bobot 0,60; C2 Cost bobot 0,40.

| Alt | X C1 | X C2 | R C1 (X/5) | R C2 (1/X) | V = 0,6·R1 + 0,4·R2 | Rank |
|---|---|---|---|---|---|---|
| A001 | 5 | 2 | 1,0000 | 0,5000 | 0,8000 | 1 |
| A002 | 3 | 1 | 0,6000 | 1,0000 | 0,7600 | 2 |
| A003 | 4 | 4 | 0,8000 | 0,2500 | 0,5800 | 3 |

Program menghasilkan angka yang sama persis (diuji dengan `assert_allclose`).

## 2. Unit test otomatis
    test_dataframe_normalisasi (test_saw.TestDataFrame.test_dataframe_normalisasi) ... ok
    test_kategori (test_saw.TestKonversi.test_kategori) ... ok
    test_kosong (test_saw.TestKonversi.test_kosong) ... ok
    test_rentang_batas (test_saw.TestKonversi.test_rentang_batas) ... ok
    test_benefit (test_saw.TestNormalisasi.test_benefit) ... ok
    test_cost (test_saw.TestNormalisasi.test_cost) ... ok
    test_nilai_sama_semua (test_saw.TestNormalisasi.test_nilai_sama_semua) ... ok
    test_tolak_nol_dan_kosong (test_saw.TestNormalisasi.test_tolak_nol_dan_kosong) ... ok
    test_bobot_bukan_100 (test_saw.TestSAW.test_bobot_bukan_100) ... ok
    test_data_kosong (test_saw.TestSAW.test_data_kosong) ... ok
    test_matriks_keputusan (test_saw.TestSAW.test_matriks_keputusan) ... ok
    test_matriks_terbobot (test_saw.TestSAW.test_matriks_terbobot) ... ok
    test_nilai_kosong_tidak_dianggap_nol (test_saw.TestSAW.test_nilai_kosong_tidak_dianggap_nol) ... ok
    test_nilai_preferensi (test_saw.TestSAW.test_nilai_preferensi) ... ok
    test_ranking (test_saw.TestSAW.test_ranking) ... ok
    test_status_kuota (test_saw.TestSAW.test_status_kuota) ... ok
    test_tanpa_angka_manual (test_saw.TestSAW.test_tanpa_angka_manual)
    Ubah data -> ranking ikut berubah; hasil tidak dikunci. ... ok
    test_tie_break_desil_lalu_id (test_saw.TestSAW.test_tie_break_desil_lalu_id) ... ok
    test_desil_di_luar_rentang (test_validasi.TestAlternatif.test_desil_di_luar_rentang) ... ok
    test_id_ganda (test_validasi.TestAlternatif.test_id_ganda) ... ok
    test_pendapatan_negatif (test_validasi.TestAlternatif.test_pendapatan_negatif) ... ok
    test_umur_negatif (test_validasi.TestAlternatif.test_umur_negatif) ... ok
    test_valid (test_validasi.TestAlternatif.test_valid) ... ok
    test_wajib_isi (test_validasi.TestAlternatif.test_wajib_isi) ... ok
    test_login (test_validasi.TestAuth.test_login) ... ok
    test_dummy_valid_dan_bervariasi (test_validasi.TestDummyDanStorage.test_dummy_valid_dan_bervariasi) ... ok
    test_hapus_dummy_tidak_hapus_manual (test_validasi.TestDummyDanStorage.test_hapus_dummy_tidak_hapus_manual) ... ok
    test_storage_kedaluwarsa_dan_file_rusak (test_validasi.TestDummyDanStorage.test_storage_kedaluwarsa_dan_file_rusak) ... ok
    test_rentang_tabrakan (test_validasi.TestKonversiValidasi.test_rentang_tabrakan) ... ok
    test_skor (test_validasi.TestKonversiValidasi.test_skor) ... ok
    test_bobot_negatif (test_validasi.TestKriteria.test_bobot_negatif) ... ok
    test_edit_kode_sendiri (test_validasi.TestKriteria.test_edit_kode_sendiri) ... ok
    test_kode_ganda (test_validasi.TestKriteria.test_kode_ganda) ... ok
    test_total_awal_100 (test_validasi.TestKriteria.test_total_awal_100) ... ok
    test_valid (test_validasi.TestKriteria.test_valid) ... ok
    
    ----------------------------------------------------------------------
    Ran 35 tests in 0.445s
    
    OK

## 3. Uji integrasi GUI (dijalankan otomatis di layar virtual Xvfb, Python 3.12, CustomTkinter 5.2.2)
Skrip menekan tombol lewat kode dan memeriksa data yang tersimpan. Hasil:

| Skenario | Hasil |
|---|---|
| Login password salah → pesan "Username atau password salah." | Lulus |
| Login admin/admin123 → Main Window; Logout → kembali ke Login | Lulus |
| Membuka 8 menu tanpa error, termasuk sebelum ada hasil | Lulus |
| Proses Perhitungan → hasil valid, ranking terbentuk | Lulus |
| Ubah kuota 10 → 5 → 5 Prioritas, 15 Cadangan; filter status Prioritas = 5 baris | Lulus |
| Lihat Detail hasil ranking | Lulus |
| Ekspor PDF & Excel (4 sheet) | Lulus |
| Tambah alternatif lewat form → tersimpan, hasil jadi kedaluwarsa, tombol ekspor nonaktif | Lulus |
| Generate 10 dummy (ganti lama) → data manual tetap; Hapus dummy → hanya manual tersisa | Lulus |
| Edit bobot C1 jadi 20% → indikator "110%" merah, perhitungan ditolak dengan pesan | Lulus |
| Ganti nama kategori Pekerjaan → nilai alternatif ikut berganti saat Simpan | Lulus |

## 4. Yang TIDAK diuji di sini
- Tampilan dan rasa langsung di Windows (font Segoe UI, skala DPI). Pengujian dilakukan di Linux virtual; jalankan sendiri sekali sebelum merekam video.
- Dialog pilih lokasi simpan file (filedialog) tidak diklik manual; fungsi ekspor diuji langsung.

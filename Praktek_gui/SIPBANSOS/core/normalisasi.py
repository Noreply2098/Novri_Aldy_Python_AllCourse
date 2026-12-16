"""Normalisasi matriks keputusan metode SAW.

Benefit : R_ij = X_ij / max(X_j)
Cost    : R_ij = min(X_j) / X_ij

Perilaku kasus khusus (terdokumentasi):
- Jika semua alternatif memiliki nilai sama pada suatu kriteria, rumus di atas
  menghasilkan 1.0 untuk semua alternatif (X/X). Kriteria tersebut tidak
  membedakan alternatif, tetapi perhitungan tetap sah. Tidak ada pembagian nol
  selama semua skor > 0.
- Skor <= 0 ditolak (ValueError), karena skala skor adalah 1-5 dan pembagian
  dengan nol/negatif tidak bermakna pada rumus SAW.
"""
import numpy as np


def normalisasi(X, atribut):
    """X: array (m alternatif x n kriteria). atribut: list 'benefit'/'cost'.

    Mengembalikan (R, acuan) dengan acuan = nilai max (benefit) / min (cost)
    per kriteria.
    """
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.shape[0] == 0:
        raise ValueError("Matriks keputusan kosong.")
    if X.shape[1] != len(atribut):
        raise ValueError("Jumlah kolom tidak sama dengan jumlah kriteria.")
    if np.isnan(X).any():
        raise ValueError("Matriks keputusan berisi nilai kosong.")
    if (X <= 0).any():
        raise ValueError("Skor harus lebih besar dari 0 (skala 1-5).")

    R = np.zeros_like(X)
    acuan = np.zeros(X.shape[1])
    for j, atr in enumerate(atribut):
        kol = X[:, j]
        if atr == "benefit":
            acuan[j] = kol.max()
            R[:, j] = kol / acuan[j]
        elif atr == "cost":
            acuan[j] = kol.min()
            R[:, j] = acuan[j] / kol
        else:
            raise ValueError(f"Atribut '{atr}' tidak dikenal.")
    return R, acuan

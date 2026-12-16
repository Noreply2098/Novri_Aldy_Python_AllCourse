"""Perhitungan Simple Additive Weighting (SAW). Tidak bergantung pada GUI."""
from datetime import datetime

import numpy as np

from core.normalisasi import normalisasi
from core.scoring import KonversiError, konversi_nilai
from core import validasi


class SAWError(Exception):
    """Perhitungan tidak dapat dijalankan; pesan ditujukan untuk pengguna."""


def bentuk_matriks(alternatif, kriteria, konversi):
    """Bentuk matriks keputusan X dari data mentah. Kumpulkan semua error."""
    X = np.zeros((len(alternatif), len(kriteria)))
    errors = []
    for i, alt in enumerate(alternatif):
        for j, k in enumerate(kriteria):
            nilai = alt.get("nilai", {}).get(k["kode"])
            try:
                X[i, j] = konversi_nilai(nilai, konversi.get(k["kode"], {}))
            except KonversiError as e:
                errors.append(f"{alt['id']} - {k['kode']} ({k['nama']}): {e}")
    return X, errors


def urutkan(V, alternatif, kriteria):
    """Urutan ranking: nilai SAW terbesar dulu.

    Tie-break bila nilai SAW sama: desil lebih rendah didahulukan
    (bila kriteria Desil ada), lalu ID alternatif secara alfabetis.
    """
    kode_desil = next((k["kode"] for k in kriteria if k["nama"].strip().lower() == "desil"), None)

    def kunci(i):
        desil = 99.0
        if kode_desil:
            try:
                desil = float(alternatif[i]["nilai"].get(kode_desil))
            except (TypeError, ValueError):
                pass
        return (-round(float(V[i]), 10), desil, alternatif[i]["id"])

    return sorted(range(len(V)), key=kunci)


def hitung_saw(alternatif, kriteria, konversi, fingerprint=""):
    """Jalankan seluruh tahapan SAW dan kembalikan dict hasil siap disimpan."""
    if not alternatif:
        raise SAWError("Data alternatif belum tersedia. Tambahkan data atau generate data dummy.")
    if not kriteria:
        raise SAWError("Data kriteria belum tersedia.")
    total = validasi.total_bobot(kriteria)
    if not validasi.bobot_valid(kriteria):
        raise SAWError(f"Total bobot harus 100%. Total saat ini {total:g}%.")

    X, errors = bentuk_matriks(alternatif, kriteria, konversi)
    if errors:
        daftar = "\n".join(errors[:12])
        sisa = f"\n... dan {len(errors) - 12} masalah lain." if len(errors) > 12 else ""
        raise SAWError("Ada nilai yang tidak dapat dikonversi:\n" + daftar + sisa)

    atribut = [k["atribut"] for k in kriteria]
    W = np.array([float(k["bobot"]) / 100.0 for k in kriteria])
    try:
        R, acuan = normalisasi(X, atribut)
    except ValueError as e:
        raise SAWError(str(e))
    Y = R * W
    V = Y.sum(axis=1)
    urutan = urutkan(V, alternatif, kriteria)

    return {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "fingerprint": fingerprint,
        "kriteria": [{"kode": k["kode"], "nama": k["nama"], "atribut": k["atribut"],
                      "bobot": float(k["bobot"]), "w": float(W[j])} for j, k in enumerate(kriteria)],
        "alternatif": [{"id": a["id"], "nama": a["nama"]} for a in alternatif],
        "X": X.tolist(),
        "acuan": acuan.tolist(),
        "R": R.tolist(),
        "Y": Y.tolist(),
        "V": V.tolist(),
        "ranking": [{"rank": r + 1, "idx": int(i), "id": alternatif[i]["id"],
                     "nama": alternatif[i]["nama"], "v": float(V[i])} for r, i in enumerate(urutan)],
    }


def status_prioritas(rank, kuota):
    return "Prioritas" if rank <= kuota else "Cadangan"


def ke_dataframe(hasil, matriks):
    """Ubah matriks hasil ('X', 'R', 'Y') menjadi pandas DataFrame berindeks ID alternatif."""
    import pandas as pd

    kolom = [k["kode"] for k in hasil["kriteria"]]
    df = pd.DataFrame(hasil[matriks], columns=kolom, index=[a["id"] for a in hasil["alternatif"]])
    df.insert(0, "Nama", [a["nama"] for a in hasil["alternatif"]])
    df.index.name = "ID"
    return df

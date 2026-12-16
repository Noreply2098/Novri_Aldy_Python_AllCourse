"""Ekspor laporan PDF (ReportLab) dan Excel (Openpyxl).

Ekspor hanya boleh dipanggil dengan hasil yang masih valid; pemeriksaan
dilakukan di sini juga sebagai pengaman.
"""
from datetime import datetime

from core.saw import ke_dataframe, status_prioritas

NAVY = "1F3A68"
BIRU_MUDA = "DCE8F7"


class ReportError(Exception):
    pass


def _cek(store):
    h = store.hasil_valid()
    if not h:
        raise ReportError("Hasil perhitungan belum tersedia atau sudah kedaluwarsa. Lakukan perhitungan ulang.")
    return h


def _f4(x):
    return f"{x:.4f}"


def ekspor_pdf(store, path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    h = _cek(store)
    kuota = store.kuota
    navy = colors.HexColor("#" + NAVY)
    muda = colors.HexColor("#" + BIRU_MUDA)

    doc = SimpleDocTemplate(path, pagesize=landscape(A4), leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.4 * cm, bottomMargin=1.4 * cm, title="Laporan SIPBANSOS")
    ss = getSampleStyleSheet()
    judul = ParagraphStyle("j", parent=ss["Title"], textColor=navy, fontSize=22, spaceAfter=2)
    sub = ParagraphStyle("s", parent=ss["Normal"], alignment=1, fontSize=11, textColor=colors.HexColor("#4A5568"))
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=navy, spaceBefore=10)
    teks = ParagraphStyle("t", parent=ss["Normal"], fontSize=9.5, leading=13)

    def tabel(data, lebar, rata_kanan=()):
        t = Table(data, colWidths=lebar, repeatRows=1)
        gaya = [
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8FC")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]
        for c in rata_kanan:
            gaya.append(("ALIGN", (c, 1), (c, -1), "RIGHT"))
        t.setStyle(TableStyle(gaya))
        return t

    el = [
        Paragraph("SIPBANSOS", judul),
        Paragraph("Sistem Pendukung Keputusan Penerima Bantuan Sosial", sub),
        Spacer(1, 10),
    ]
    n_pri = min(kuota, len(h["ranking"]))
    info = [["Tanggal laporan", datetime.now().strftime("%d-%m-%Y %H:%M")],
            ["Waktu perhitungan", h["waktu"]],
            ["Metode", "Simple Additive Weighting (SAW)"],
            ["Jumlah alternatif", str(len(h["ranking"]))],
            ["Kuota penerima", str(kuota)],
            ["Prioritas / Cadangan", f"{n_pri} / {len(h['ranking']) - n_pri}"]]
    ti = Table(info, colWidths=[5 * cm, 12 * cm])
    ti.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9.5),
                            ("BACKGROUND", (0, 0), (0, -1), muda),
                            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E0"))]))
    el += [ti, Spacer(1, 8)]

    el.append(Paragraph("Metode SAW", h2))
    el.append(Paragraph(
        "Nilai setiap alternatif dikonversi menjadi skor 1-5, lalu dinormalisasi: "
        "kriteria Benefit memakai R<sub>ij</sub> = X<sub>ij</sub> / max(X<sub>j</sub>) dan kriteria Cost memakai "
        "R<sub>ij</sub> = min(X<sub>j</sub>) / X<sub>ij</sub>. Nilai preferensi dihitung dengan "
        "V<sub>i</sub> = &Sigma; W<sub>j</sub> &times; R<sub>ij</sub>, kemudian diurutkan dari terbesar. "
        "Alternatif peringkat 1 sampai kuota berstatus Prioritas, sisanya Cadangan.", teks))

    el.append(Paragraph("Kriteria dan Bobot", h2))
    data = [["Kode", "Nama Kriteria", "Atribut", "Bobot (%)", "Bobot (desimal)"]]
    for k in h["kriteria"]:
        data.append([k["kode"], k["nama"], k["atribut"].capitalize(), f"{k['bobot']:g}", f"{k['w']:.2f}"])
    el.append(tabel(data, [2 * cm, 8 * cm, 3 * cm, 3 * cm, 3.5 * cm], rata_kanan=(3, 4)))

    el.append(Paragraph("Hasil Ranking", h2))
    data = [["Ranking", "ID", "Nama Calon Penerima", "Nilai Preferensi (V)", "Status"]]
    for r in h["ranking"]:
        data.append([str(r["rank"]), r["id"], r["nama"], _f4(r["v"]), status_prioritas(r["rank"], kuota)])
    t = tabel(data, [2.2 * cm, 2.5 * cm, 9 * cm, 4.5 * cm, 3.5 * cm], rata_kanan=(3,))
    for i, r in enumerate(h["ranking"], start=1):
        if r["rank"] <= kuota:
            t.setStyle(TableStyle([("TEXTCOLOR", (4, i), (4, i), colors.HexColor("#1E7B3C")),
                                   ("FONTNAME", (4, i), (4, i), "Helvetica-Bold")]))
    el.append(t)
    el.append(Spacer(1, 10))
    el.append(Paragraph(
        "<i>Catatan: hasil ini merupakan rekomendasi berdasarkan simulasi data dan bobot kriteria, "
        "bukan keputusan resmi penetapan penerima bantuan sosial.</i>", teks))

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(1.5 * cm, 0.8 * cm, "SIPBANSOS - Laporan Hasil Perhitungan SAW")
        canvas.drawRightString(landscape(A4)[0] - 1.5 * cm, 0.8 * cm, f"Halaman {d.page}")
        canvas.restoreState()

    doc.build(el, onFirstPage=footer, onLaterPages=footer)


def ekspor_excel(store, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    h = _cek(store)
    kuota = store.kuota
    wb = Workbook()
    head_font = Font(bold=True, color="FFFFFF")
    head_fill = PatternFill("solid", fgColor=NAVY)
    tipis = Side(style="thin", color="CBD5E0")
    border = Border(left=tipis, right=tipis, top=tipis, bottom=tipis)

    def isi_sheet(ws, judul, header, baris, angka_kolom=()):
        ws.append([judul])
        ws["A1"].font = Font(bold=True, size=13, color=NAVY)
        ws.append([f"Dicetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}  |  Waktu perhitungan: {h['waktu']}"])
        ws.append([])
        ws.append(header)
        for c in range(1, len(header) + 1):
            sel = ws.cell(row=4, column=c)
            sel.font, sel.fill, sel.border = head_font, head_fill, border
            sel.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for b in baris:
            ws.append(b)
        for row in ws.iter_rows(min_row=5, max_row=ws.max_row, max_col=len(header)):
            for sel in row:
                sel.border = border
                if sel.column in angka_kolom and isinstance(sel.value, float):
                    sel.number_format = "0.0000"
        for c in range(1, len(header) + 1):
            panjang = max(len(str(ws.cell(row=r, column=c).value or "")) for r in range(4, ws.max_row + 1))
            ws.column_dimensions[get_column_letter(c)].width = min(max(10, panjang + 2), 45)
        ws.freeze_panes = "A5"

    # 1. Data Alternatif (nilai mentah)
    ws = wb.active
    ws.title = "Data Alternatif"
    alt_map = {a["id"]: a for a in store.alternatif}
    header = ["ID", "Nama"] + [f"{k['kode']} {k['nama']}" for k in h["kriteria"]]
    baris = []
    for a in h["alternatif"]:
        nilai = alt_map.get(a["id"], {}).get("nilai", {})
        baris.append([a["id"], a["nama"]] + [nilai.get(k["kode"], "") for k in h["kriteria"]])
    isi_sheet(ws, "Data Alternatif", header, baris)

    # 2. Data Kriteria
    ws = wb.create_sheet("Data Kriteria")
    isi_sheet(ws, "Data Kriteria", ["Kode", "Nama Kriteria", "Atribut", "Bobot (%)", "Bobot (desimal)"],
              [[k["kode"], k["nama"], k["atribut"].capitalize(), k["bobot"], k["w"]] for k in h["kriteria"]])

    # 3. Matriks Normalisasi
    ws = wb.create_sheet("Matriks Normalisasi")
    n = len(h["kriteria"])
    header = ["ID", "Nama"] + [k["kode"] for k in h["kriteria"]]
    df = ke_dataframe(h, "R").round(4).reset_index()
    baris = df.values.tolist()
    isi_sheet(ws, "Matriks Normalisasi (R)", header, baris, angka_kolom=range(3, 3 + n))

    # 4. Hasil Ranking
    ws = wb.create_sheet("Hasil Ranking")
    baris = [[r["rank"], r["id"], r["nama"], round(r["v"], 4), status_prioritas(r["rank"], kuota)]
             for r in h["ranking"]]
    isi_sheet(ws, f"Hasil Ranking (kuota {kuota})", ["Ranking", "ID", "Nama", "Nilai SAW", "Status"],
              baris, angka_kolom=(4,))
    hijau = PatternFill("solid", fgColor="E3F4E8")
    for r in range(5, ws.max_row + 1):
        if ws.cell(row=r, column=5).value == "Prioritas":
            for c in range(1, 6):
                ws.cell(row=r, column=c).fill = hijau
    ws.append([])
    ws.append(["Catatan: hasil merupakan rekomendasi berdasarkan simulasi data dan bobot, "
               "bukan keputusan resmi penetapan penerima bantuan sosial."])
    wb.save(path)

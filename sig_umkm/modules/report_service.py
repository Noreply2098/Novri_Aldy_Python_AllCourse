"""Rekap statistik, ekspor Excel, ekspor PDF, dan pencetakan laporan."""
import io
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from components.charts import bar_chart, category_colors, figure_to_png
from config import APP_FULL_NAME, COLORS, WILAYAH_NAMA

DATA_HEADERS = [
    "Kode", "Nama Usaha", "Nama Pemilik", "Kategori", "Alamat", "Kecamatan", "Kelurahan",
    "Telepon", "Tahun Berdiri", "Latitude", "Longitude", "Deskripsi", "Data Demo",
]


def compute_rekap(rows, all_names: list[str], key: str) -> list[tuple[str, int, float]]:
    """Hitung rekap jumlah UMKM per `key` ('kategori' / 'kecamatan'), termasuk yang bernilai 0."""
    counter = Counter(r[key] for r in rows)
    total = len(rows)
    names = list(all_names) + [n for n in counter if n not in all_names]
    result = [(n, counter.get(n, 0), (counter.get(n, 0) / total * 100) if total else 0.0) for n in names]
    return sorted(result, key=lambda t: (-t[1], t[0].lower()))


def filter_description(kategori: str | None, kecamatan: str | None) -> str:
    return f"Filter - Kategori: {kategori or 'Semua'}; Kecamatan: {kecamatan or 'Semua'}"


def _records(rows) -> list[list]:
    return [
        [
            r["kode"] or "", r["nama_usaha"], r["nama_pemilik"], r["kategori"], r["alamat"],
            r["kecamatan"], r["kelurahan"] or "-", r["nomor_telepon"], r["tahun_berdiri"],
            r["latitude"], r["longitude"], r["deskripsi"], "Ya" if r["is_demo"] else "",
        ]
        for r in rows
    ]


def default_filename(ext: str) -> str:
    return f"Laporan_UMKM_{datetime.now():%Y%m%d_%H%M%S}.{ext}"


# ------------------------------------------------------------------ Excel
def export_excel(path, rows, rekap_kat, rekap_kec, filter_desc: str, user_name: str) -> Path:
    import pandas as pd
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    now = f"{datetime.now():%d-%m-%Y %H:%M}"
    ringkasan = pd.DataFrame(
        [
            ["Laporan", f"Data UMKM - {WILAYAH_NAMA}"],
            ["Dibuat", now],
            ["Dibuat oleh", user_name],
            ["Cakupan data", filter_desc],
            ["Total UMKM", len(rows)],
            ["Data demo", sum(1 for r in rows if r["is_demo"])],
        ],
        columns=["Keterangan", "Nilai"],
    )
    df_data = pd.DataFrame(_records(rows), columns=DATA_HEADERS)
    df_kat = pd.DataFrame(rekap_kat, columns=["Kategori", "Jumlah UMKM", "Persentase (%)"])
    df_kec = pd.DataFrame(rekap_kec, columns=["Kecamatan", "Jumlah UMKM", "Persentase (%)"])
    for df in (df_kat, df_kec):
        df["Persentase (%)"] = df["Persentase (%)"].round(2)

    header_fill = PatternFill("solid", fgColor=COLORS["primary"].lstrip("#"))
    header_font = Font(bold=True, color="FFFFFF")

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        sheets = {
            "Ringkasan": ringkasan, "Data UMKM": df_data,
            "Rekap Kategori": df_kat, "Rekap Kecamatan": df_kec,
        }
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            for cell in ws[1]:
                cell.fill, cell.font = header_fill, header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col_idx, col_name in enumerate(df.columns, start=1):
                values = [str(col_name)] + [str(v) for v in df.iloc[:, col_idx - 1].tolist()]
                ws.column_dimensions[get_column_letter(col_idx)].width = min(
                    max(len(v) for v in values) + 3, 60
                )
            ws.freeze_panes = "A2"
            # Teks yang diawali "=" harus tetap teks (cegah injeksi rumus).
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    if isinstance(cell.value, str) and cell.value[:1] in ("=", "+", "-", "@"):
                        cell.data_type = "s"
        ws = writer.sheets["Data UMKM"]
        ws.auto_filter.ref = ws.dimensions
        for col in ("J", "K"):
            for cell in ws[col][1:]:
                cell.number_format = "0.000000"
    return path


# -------------------------------------------------------------------- PDF
def export_pdf(path, rows, rekap_kat, rekap_kec, filter_desc: str, user_name: str,
               kategori_warna: dict[str, str]) -> Path:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    navy = colors.HexColor(COLORS["primary"])
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Title"], fontSize=18, textColor=navy, alignment=0, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12, textColor=navy, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("body", parent=styles["Normal"], fontSize=9, leading=12)
    cell = ParagraphStyle("cell", parent=styles["Normal"], fontSize=7.5, leading=9)

    def P(text, style=cell):
        return Paragraph(escape("" if text is None else str(text)), style)

    def table_style(extra=()):
        return TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor(COLORS["border"])),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(COLORS["row_alt"])]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                *extra,
            ]
        )

    def rekap_table(title, data):
        tbl_rows = [[title, "Jumlah", "%"]] + [[n, j, f"{p:.1f}"] for n, j, p in data]
        tbl_rows.append(["Total", sum(j for _, j, _ in data), ""])
        t = Table(tbl_rows, colWidths=[6.2 * cm, 2.6 * cm, 2.2 * cm], repeatRows=1)
        t.setStyle(table_style([("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold")]))
        return t

    def chart_image(fig, width_cm):
        w, h = fig.get_size_inches()
        return Image(io.BytesIO(figure_to_png(fig)), width=width_cm * cm, height=width_cm * cm * h / w)

    story = [
        Paragraph("Laporan Data UMKM", h1),
        Paragraph(escape(f"{APP_FULL_NAME} - {WILAYAH_NAMA}"), body),
        Paragraph(escape(f"Dicetak: {datetime.now():%d-%m-%Y %H:%M} oleh {user_name}"), body),
        Paragraph(escape(filter_desc), body),
        Paragraph(f"<b>Total UMKM: {len(rows)}</b>"
                  + (f" &nbsp;(termasuk {sum(1 for r in rows if r['is_demo'])} DATA DEMO)"
                     if any(r["is_demo"] for r in rows) else ""), body),
        Spacer(1, 8),
        Paragraph("Rekapitulasi", h2),
        Table([[rekap_table("Kategori", rekap_kat), rekap_table("Kecamatan", rekap_kec)]],
              colWidths=[13 * cm, 13 * cm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")]),
        Spacer(1, 8),
        Paragraph("Grafik", h2),
    ]
    fig_kat = bar_chart([n for n, _, _ in rekap_kat], [j for _, j, _ in rekap_kat],
                        category_colors([kategori_warna.get(n, "") for n, _, _ in rekap_kat]), size=(5.4, 3.0))
    fig_kec = bar_chart([n for n, _, _ in rekap_kec], [j for _, j, _ in rekap_kec],
                        COLORS["secondary"], horizontal=True, size=(5.4, 3.0))
    story.append(Table([[chart_image(fig_kat, 12.4), chart_image(fig_kec, 12.4)]], colWidths=[13 * cm, 13 * cm]))
    story += [PageBreak(), Paragraph("Daftar UMKM", h2)]

    widths = [0.9, 1.9, 4.6, 3.4, 2.4, 4.1, 2.8, 2.8, 2.4, 1.4]
    data = [["No", "Kode", "Nama Usaha", "Pemilik", "Kategori", "Alamat", "Kecamatan",
             "Kelurahan", "Telepon", "Tahun"]]
    for i, r in enumerate(rows, start=1):
        data.append([
            str(i), P(r["kode"]), P(r["nama_usaha"]), P(r["nama_pemilik"]), P(r["kategori"]),
            P(r["alamat"]), P(r["kecamatan"]), P(r["kelurahan"] or "-"), P(r["nomor_telepon"]),
            str(r["tahun_berdiri"] or ""),
        ])
    if len(data) == 1:
        data.append(["", "", P("Tidak ada data."), "", "", "", "", "", "", ""])
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(table_style())
    story.append(t)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor(COLORS["muted"]))
        canvas.drawString(1.5 * cm, 0.9 * cm, "SIG UMKM - " + WILAYAH_NAMA)
        canvas.drawRightString(landscape(A4)[0] - 1.5 * cm, 0.9 * cm, f"Halaman {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(path), pagesize=landscape(A4), leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.4 * cm, bottomMargin=1.6 * cm, title="Laporan Data UMKM",
                            author=user_name)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path


# ----------------------------------------------------------------- Cetak
def open_file(path) -> None:
    path = str(path)
    if os.name == "nt":
        os.startfile(path)  # noqa: S606
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def print_file(path) -> bool:
    """Kirim PDF ke printer lewat aplikasi PDF bawaan Windows.
    True bila perintah cetak diterima; False bila hanya bisa membuka file."""
    if os.name == "nt":
        try:
            os.startfile(str(path), "print")  # noqa: S606
            return True
        except OSError:
            pass
    open_file(path)
    return False

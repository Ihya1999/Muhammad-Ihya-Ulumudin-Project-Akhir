"""Pembuatan laporan kesehatan PDF menggunakan ReportLab.

Laporan berisi identitas profil, ringkasan statistik, grafik (matplotlib),
dan tabel riwayat catatan harian.
"""
from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as GambarPDF,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from sehatku import config
from sehatku.assets import buat_logo
from sehatku.grafik import figur_ringkasan
from sehatku.hitung import hitung_bmi, kategori_bmi, kategori_tensi, umur_dari_tanggal

TEAL = colors.HexColor("#0d9488")
TEAL_GELAP = colors.HexColor("#134e4a")
ABU = colors.HexColor("#6b7280")
GARIS = colors.HexColor("#d1e7e4")
LATAR_BARIS = colors.HexColor("#f0fdfa")


def _fmt(nilai, satuan=""):
    if nilai is None:
        return "-"
    if isinstance(nilai, float):
        nilai = f"{nilai:g}"
    return f"{nilai}{satuan}"


def _rata(records, kolom):
    nilai = [r[kolom] for r in records if r[kolom] is not None]
    return round(sum(nilai) / len(nilai), 1) if nilai else None


def _gaya():
    dasar = getSampleStyleSheet()
    return {
        "judul": ParagraphStyle("Judul", parent=dasar["Title"], fontSize=20,
                                textColor=TEAL_GELAP, alignment=0, spaceAfter=2),
        "sub": ParagraphStyle("Sub", parent=dasar["Normal"], fontSize=10,
                              textColor=ABU),
        "bagian": ParagraphStyle("Bagian", parent=dasar["Heading2"], fontSize=13,
                                 textColor=TEAL, spaceBefore=14, spaceAfter=6),
        "normal": ParagraphStyle("NormalKu", parent=dasar["Normal"], fontSize=9.5,
                                 textColor=TEAL_GELAP),
        "kecil": ParagraphStyle("Kecil", parent=dasar["Normal"], fontSize=8,
                                textColor=ABU),
    }


def _tabel_pasangan(pasangan, gaya):
    """Tabel dua kolom label-nilai untuk bagian profil dan ringkasan."""
    baris = [
        [Paragraph(f"<b>{label}</b>", gaya["normal"]), Paragraph(str(nilai), gaya["normal"])]
        for label, nilai in pasangan
    ]
    tabel = Table(baris, colWidths=[5.5 * cm, 11.5 * cm])
    tabel.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [LATAR_BARIS, colors.white]),
        ("BOX", (0, 0), (-1, -1), 0.5, GARIS),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, GARIS),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return tabel


def buat_laporan_pdf(path, profil, records):
    """Menyusun dan menyimpan laporan PDF. `records` diurutkan menaik per tanggal."""
    gaya = _gaya()
    elemen = []

    # ------------------------------------------------------------- kepala
    buf_logo = BytesIO()
    buat_logo(96).save(buf_logo, format="PNG")
    buf_logo.seek(0)
    kepala = Table(
        [[
            GambarPDF(buf_logo, width=1.7 * cm, height=1.7 * cm),
            [
                Paragraph("Laporan Kesehatan Pribadi", gaya["judul"]),
                Paragraph(f"{config.NAMA_APLIKASI} — {config.TAGLINE}", gaya["sub"]),
            ],
        ]],
        colWidths=[2.2 * cm, 14.8 * cm],
    )
    kepala.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    elemen.append(kepala)

    garis = Table([[""]], colWidths=[17 * cm], rowHeights=[2.5])
    garis.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL)]))
    elemen.append(Spacer(1, 6))
    elemen.append(garis)

    # ------------------------------------------------------------- profil
    umur = umur_dari_tanggal(profil["tanggal_lahir"])
    berat_akhir = next(
        (r["berat_kg"] for r in reversed(records) if r["berat_kg"] is not None), None
    )
    bmi = hitung_bmi(berat_akhir, profil["tinggi_cm"])

    elemen.append(Paragraph("Profil Pengguna", gaya["bagian"]))
    elemen.append(_tabel_pasangan([
        ("Nama", profil["nama"] or "-"),
        ("Umur", f"{umur} tahun" if umur is not None else "-"),
        ("Jenis Kelamin", profil["jenis_kelamin"] or "-"),
        ("Tinggi Badan", _fmt(profil["tinggi_cm"] or None, " cm")),
        ("Golongan Darah", profil["golongan_darah"] or "-"),
        ("BMI Terakhir", f"{bmi} ({kategori_bmi(bmi)})" if bmi else "-"),
    ], gaya))

    # ---------------------------------------------------------- ringkasan
    tensi = next(
        ((r["sistolik"], r["diastolik"]) for r in reversed(records)
         if r["sistolik"] is not None and r["diastolik"] is not None),
        (None, None),
    )
    elemen.append(Paragraph("Ringkasan Statistik", gaya["bagian"]))
    elemen.append(Paragraph(
        f"Periode data: <b>{records[0]['tanggal']}</b> s.d. "
        f"<b>{records[-1]['tanggal']}</b> ({len(records)} catatan)",
        gaya["normal"],
    ))
    elemen.append(Spacer(1, 5))
    elemen.append(_tabel_pasangan([
        ("Rata-rata Berat Badan", _fmt(_rata(records, "berat_kg"), " kg")),
        ("Rata-rata Tekanan Darah",
         f"{_fmt(_rata(records, 'sistolik'))}/{_fmt(_rata(records, 'diastolik'))} mmHg"),
        ("Tensi Terakhir",
         f"{tensi[0]}/{tensi[1]} mmHg ({kategori_tensi(*tensi)})"
         if tensi[0] is not None else "-"),
        ("Rata-rata Gula Darah", _fmt(_rata(records, "gula_darah"), " mg/dL")),
        ("Rata-rata Tidur", _fmt(_rata(records, "tidur_jam"), " jam/hari")),
        ("Rata-rata Minum Air", _fmt(_rata(records, "air_gelas"), " gelas/hari")),
    ], gaya))

    # ------------------------------------------------------------- grafik
    elemen.append(Paragraph("Grafik Perkembangan", gaya["bagian"]))
    buf_grafik = BytesIO()
    figur_ringkasan(records, profil["tinggi_cm"]).savefig(
        buf_grafik, format="png", dpi=150, bbox_inches="tight"
    )
    buf_grafik.seek(0)
    elemen.append(GambarPDF(buf_grafik, width=17 * cm, height=10.5 * cm, kind="proportional"))

    # ------------------------------------------------------ tabel riwayat
    elemen.append(Paragraph("Riwayat Catatan Harian", gaya["bagian"]))
    header = ["Tanggal", "Berat\n(kg)", "Tensi\n(mmHg)", "Gula\n(mg/dL)",
              "Tidur\n(jam)", "Air\n(gelas)", "Catatan"]
    baris_data = [header]
    for r in reversed(records):  # terbaru di atas
        tensi_str = (
            f"{r['sistolik']}/{r['diastolik']}"
            if r["sistolik"] is not None and r["diastolik"] is not None else "-"
        )
        baris_data.append([
            r["tanggal"],
            _fmt(r["berat_kg"]),
            tensi_str,
            _fmt(r["gula_darah"]),
            _fmt(r["tidur_jam"]),
            _fmt(r["air_gelas"]),
            Paragraph(r["catatan"] or "-", gaya["kecil"]),
        ])
    tabel = Table(
        baris_data,
        colWidths=[2.4 * cm, 1.7 * cm, 2.2 * cm, 2 * cm, 1.7 * cm, 1.7 * cm, 5.3 * cm],
        repeatRows=1,
    )
    tabel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (0, 0), (-2, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LATAR_BARIS]),
        ("GRID", (0, 0), (-1, -1), 0.25, GARIS),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    elemen.append(tabel)

    # --------------------------------------------------------------- kaki
    elemen.append(Spacer(1, 14))
    elemen.append(Paragraph(
        f"Dibuat otomatis oleh aplikasi {config.NAMA_APLIKASI} v{config.VERSI} pada "
        f"{datetime.now().strftime('%d-%m-%Y %H:%M')}. "
        "Laporan ini bukan pengganti diagnosis dokter.",
        gaya["kecil"],
    ))

    dokumen = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
        title=f"Laporan Kesehatan — {config.NAMA_APLIKASI}",
        author=config.NAMA_APLIKASI,
    )
    dokumen.build(elemen)

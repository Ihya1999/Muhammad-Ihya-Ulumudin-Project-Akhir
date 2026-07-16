"""Pembuatan grafik matplotlib (objek Figure) dari data catatan kesehatan.

Semua fungsi mengembalikan matplotlib.figure.Figure sehingga dapat ditanam
di Tkinter (FigureCanvasTkAgg) maupun disimpan sebagai PNG untuk laporan PDF.
"""
from datetime import datetime

from matplotlib.figure import Figure

from sehatku.config import WARNA
from sehatku.hitung import hitung_bmi

PILIHAN_GRAFIK = (
    "Berat Badan & BMI",
    "Tekanan Darah",
    "Gula Darah",
    "Tidur & Minum Air",
)


# ------------------------------------------------------------------ util
def _tanggal(baris):
    return [datetime.strptime(r["tanggal"], "%Y-%m-%d") for r in baris]


def _saring(records, *kolom):
    """Baris yang seluruh kolom yang diminta terisi (bukan NULL)."""
    return [r for r in records if all(r[k] is not None for k in kolom)]


def _figur_kosong(pesan):
    fig = Figure(figsize=(8.6, 4.8), dpi=100, layout="constrained")
    ax = fig.add_subplot(111)
    ax.text(0.5, 0.5, pesan, ha="center", va="center",
            fontsize=13, color=WARNA["teks_muda"])
    ax.axis("off")
    return fig


def _tanpa_data(ax, pesan="Tidak ada data"):
    ax.text(0.5, 0.5, pesan, ha="center", va="center",
            fontsize=10, color=WARNA["teks_muda"], transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


# ------------------------------------------------------- fungsi plot per sumbu
def _plot_berat(ax, data, tinggi_cm):
    x = _tanggal(data)
    y = [r["berat_kg"] for r in data]
    ax.plot(x, y, marker="o", color=WARNA["primer"], linewidth=2, label="Berat (kg)")
    ax.set_ylabel("Berat (kg)", color=WARNA["primer"])
    ax.grid(True, linestyle="--", alpha=0.4)
    if tinggi_cm:
        ax2 = ax.twinx()
        bmi = [hitung_bmi(b, tinggi_cm) for b in y]
        ax2.plot(x, bmi, marker="s", linestyle="--", linewidth=1.6,
                 color=WARNA["aksen"], label="BMI")
        ax2.set_ylabel("BMI", color=WARNA["aksen"])
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, loc="best", fontsize=9)
    else:
        ax.legend(loc="best", fontsize=9)


def _plot_tensi(ax, data):
    x = _tanggal(data)
    ax.plot(x, [r["sistolik"] for r in data], marker="o", linewidth=2,
            color=WARNA["bahaya"], label="Sistolik")
    ax.plot(x, [r["diastolik"] for r in data], marker="o", linewidth=2,
            color=WARNA["biru"], label="Diastolik")
    ax.axhspan(90, 120, color=WARNA["sukses"], alpha=0.08)
    ax.axhline(140, color=WARNA["bahaya"], linestyle=":", linewidth=1, alpha=0.6)
    ax.set_ylabel("Tekanan (mmHg)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="best", fontsize=9)


def _plot_gula(ax, data):
    x = _tanggal(data)
    y = [r["gula_darah"] for r in data]
    ax.plot(x, y, marker="o", linewidth=2, color=WARNA["ungu"], label="Gula darah")
    ax.axhspan(70, 140, color=WARNA["sukses"], alpha=0.08, label="Rentang normal")
    ax.set_ylabel("Gula darah (mg/dL)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="best", fontsize=9)


def _plot_tidur_air(ax, data_air, data_tidur):
    if data_air:
        ax.bar(_tanggal(data_air), [r["air_gelas"] for r in data_air],
               color=WARNA["biru_muda"], alpha=0.85, width=0.6, label="Air (gelas)")
        ax.set_ylabel("Air (gelas)", color=WARNA["biru_muda"])
    ax.grid(True, linestyle="--", alpha=0.4)
    if data_tidur:
        ax2 = ax.twinx()
        ax2.plot(_tanggal(data_tidur), [r["tidur_jam"] for r in data_tidur],
                 marker="o", linewidth=2, color=WARNA["aksen"], label="Tidur (jam)")
        ax2.set_ylabel("Tidur (jam)", color=WARNA["aksen"])
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, loc="best", fontsize=9)
    else:
        ax.legend(loc="best", fontsize=9)


# ------------------------------------------------------------ figur utama
def _bingkai(fig, judul):
    """Judul + label tanggal miring. Layout 'constrained' menghitung ulang
    margin pada setiap penggambaran, sehingga aman saat jendela di-resize
    maupun pada layar dengan skala DPI tinggi."""
    fig.suptitle(judul, fontsize=13, fontweight="bold", color=WARNA["teks"])
    for ax in fig.get_axes():
        for label in ax.get_xticklabels():
            label.set_rotation(30)
            label.set_ha("right")
    return fig


def figur_berat_bmi(records, tinggi_cm):
    data = _saring(records, "berat_kg")
    if not data:
        return _figur_kosong("Belum ada data berat badan.")
    fig = Figure(figsize=(8.6, 4.8), dpi=100, layout="constrained")
    _plot_berat(fig.add_subplot(111), data, tinggi_cm)
    return _bingkai(fig, "Perkembangan Berat Badan & BMI")


def figur_tensi(records):
    data = _saring(records, "sistolik", "diastolik")
    if not data:
        return _figur_kosong("Belum ada data tekanan darah.")
    fig = Figure(figsize=(8.6, 4.8), dpi=100, layout="constrained")
    _plot_tensi(fig.add_subplot(111), data)
    return _bingkai(fig, "Riwayat Tekanan Darah")


def figur_gula(records):
    data = _saring(records, "gula_darah")
    if not data:
        return _figur_kosong("Belum ada data gula darah.")
    fig = Figure(figsize=(8.6, 4.8), dpi=100, layout="constrained")
    _plot_gula(fig.add_subplot(111), data)
    return _bingkai(fig, "Riwayat Gula Darah")


def figur_tidur_air(records):
    data_air = _saring(records, "air_gelas")
    data_tidur = _saring(records, "tidur_jam")
    if not data_air and not data_tidur:
        return _figur_kosong("Belum ada data tidur maupun minum air.")
    fig = Figure(figsize=(8.6, 4.8), dpi=100, layout="constrained")
    _plot_tidur_air(fig.add_subplot(111), data_air, data_tidur)
    return _bingkai(fig, "Pola Tidur & Minum Air")


def buat_figur(jenis, records, tinggi_cm):
    """Dispatcher untuk tab Statistik berdasarkan nama pilihan grafik."""
    if jenis == "Berat Badan & BMI":
        return figur_berat_bmi(records, tinggi_cm)
    if jenis == "Tekanan Darah":
        return figur_tensi(records)
    if jenis == "Gula Darah":
        return figur_gula(records)
    return figur_tidur_air(records)


def figur_ringkasan(records, tinggi_cm):
    """Empat grafik mini dalam satu figur — dipakai pada laporan PDF."""
    fig = Figure(figsize=(10, 6.2), dpi=100, layout="constrained")
    sumbu = fig.subplots(2, 2)

    data = _saring(records, "berat_kg")
    sumbu[0][0].set_title("Berat Badan & BMI", fontsize=10, fontweight="bold")
    _plot_berat(sumbu[0][0], data, tinggi_cm) if data else _tanpa_data(sumbu[0][0])

    data = _saring(records, "sistolik", "diastolik")
    sumbu[0][1].set_title("Tekanan Darah", fontsize=10, fontweight="bold")
    _plot_tensi(sumbu[0][1], data) if data else _tanpa_data(sumbu[0][1])

    data = _saring(records, "gula_darah")
    sumbu[1][0].set_title("Gula Darah", fontsize=10, fontweight="bold")
    _plot_gula(sumbu[1][0], data) if data else _tanpa_data(sumbu[1][0])

    data_air = _saring(records, "air_gelas")
    data_tidur = _saring(records, "tidur_jam")
    sumbu[1][1].set_title("Tidur & Minum Air", fontsize=10, fontweight="bold")
    if data_air or data_tidur:
        _plot_tidur_air(sumbu[1][1], data_air, data_tidur)
    else:
        _tanpa_data(sumbu[1][1])

    for baris_ax in sumbu:
        for ax in baris_ax:
            ax.tick_params(axis="both", labelsize=7)
            ax.tick_params(axis="x", rotation=30)
    return fig

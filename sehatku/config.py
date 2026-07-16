"""Konfigurasi umum aplikasi: nama, warna, dan lokasi berkas data."""
import sys
from pathlib import Path

NAMA_APLIKASI = "SehatKu"
VERSI = "1.0.0"
TAGLINE = "Pantau kesehatanmu setiap hari"

# Palet warna aplikasi (nuansa teal yang segar dan menenangkan)
WARNA = {
    "primer": "#0d9488",
    "primer_gelap": "#0f766e",
    "aksen": "#f59e0b",
    "latar": "#f0fdfa",
    "kartu": "#ffffff",
    "garis": "#d1e7e4",
    "teks": "#134e4a",
    "teks_muda": "#6b7280",
    "bahaya": "#dc2626",
    "sukses": "#16a34a",
    "biru": "#2563eb",
    "ungu": "#7c3aed",
    "biru_muda": "#38bdf8",
}


def direktori_aplikasi() -> Path:
    """Folder tempat aplikasi berjalan (mendukung mode skrip maupun EXE PyInstaller)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


def direktori_data() -> Path:
    """Folder `data` di samping aplikasi, dibuat otomatis bila belum ada."""
    d = direktori_aplikasi() / "data"
    d.mkdir(exist_ok=True)
    return d


PATH_DB = direktori_data() / "sehatku.db"

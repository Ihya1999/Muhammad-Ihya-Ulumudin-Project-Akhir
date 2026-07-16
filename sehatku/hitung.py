"""Fungsi perhitungan kesehatan: BMI, kategori tensi, umur, dan validasi angka."""
from datetime import date, datetime


def hitung_bmi(berat_kg, tinggi_cm):
    """Menghitung Indeks Massa Tubuh. Mengembalikan None bila data tidak lengkap."""
    if not berat_kg or not tinggi_cm:
        return None
    tinggi_m = tinggi_cm / 100
    return round(berat_kg / (tinggi_m ** 2), 1)


def kategori_bmi(bmi):
    """Kategori BMI menurut pedoman Kemenkes RI."""
    if bmi is None:
        return "-"
    if bmi < 18.5:
        return "Berat badan kurang"
    if bmi <= 25.0:
        return "Normal"
    if bmi <= 27.0:
        return "Berat badan lebih"
    return "Obesitas"


def kategori_tensi(sistolik, diastolik):
    """Klasifikasi tekanan darah sederhana."""
    if not sistolik or not diastolik:
        return "-"
    if sistolik < 90 or diastolik < 60:
        return "Rendah"
    if sistolik >= 140 or diastolik >= 90:
        return "Hipertensi"
    if sistolik >= 120 or diastolik >= 80:
        return "Pra-hipertensi"
    return "Normal"


def umur_dari_tanggal(tanggal_lahir_iso):
    """Menghitung umur (tahun) dari tanggal lahir berformat YYYY-MM-DD."""
    try:
        lahir = datetime.strptime(tanggal_lahir_iso or "", "%Y-%m-%d").date()
    except ValueError:
        return None
    hari_ini = date.today()
    return hari_ini.year - lahir.year - (
        (hari_ini.month, hari_ini.day) < (lahir.month, lahir.day)
    )


def ke_angka(teks, nama_kolom, bulat=False):
    """Mengubah teks isian menjadi angka. Kosong -> None, tidak valid -> ValueError."""
    teks = (teks or "").strip().replace(",", ".")
    if not teks:
        return None
    try:
        nilai = float(teks)
    except ValueError:
        raise ValueError(f"Isian '{nama_kolom}' harus berupa angka.")
    if nilai < 0:
        raise ValueError(f"Isian '{nama_kolom}' tidak boleh negatif.")
    return int(round(nilai)) if bulat else nilai


def validasi_tanggal(teks):
    """Memastikan format tanggal YYYY-MM-DD dan mengembalikannya dalam bentuk baku."""
    try:
        return datetime.strptime((teks or "").strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD, contoh: 2026-07-13.")

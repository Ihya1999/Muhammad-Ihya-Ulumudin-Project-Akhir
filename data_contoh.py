"""Mengisi database dengan akun demo + data contoh (14 hari) untuk uji coba.

Akun demo : nama pengguna "budi", kata sandi "budi123"
Jalankan  : python data_contoh.py
Untuk mengosongkan kembali, hapus berkas data/sehatku.db.
"""
import random
from datetime import date, timedelta

from sehatku import config
from sehatku.database import Database


def isi_data_contoh():
    db = Database(config.PATH_DB)

    baris = db.autentikasi("budi", "budi123")
    if baris is None:
        db.daftar_pengguna("budi", "budi123", "Budi Santoso")
        baris = db.autentikasi("budi", "budi123")
    db.atur_pengguna(baris["id"])

    profil = db.ambil_profil()
    if not profil["tinggi_cm"]:
        db.simpan_profil({
            "nama": "Budi Santoso",
            "tanggal_lahir": "2004-05-17",
            "jenis_kelamin": "Laki-laki",
            "tinggi_cm": 170,
            "golongan_darah": "O",
        })

    random.seed(42)
    berat = 68.0
    hari_ini = date.today()
    for i in range(13, -1, -1):
        tanggal = hari_ini - timedelta(days=i)
        berat += random.uniform(-0.4, 0.3)
        db.simpan_catatan({
            "tanggal": str(tanggal),
            "berat_kg": round(berat, 1),
            "sistolik": random.randint(108, 132),
            "diastolik": random.randint(70, 88),
            "gula_darah": round(random.uniform(85, 135), 0),
            "tidur_jam": round(random.uniform(5.5, 8.5), 1),
            "air_gelas": random.randint(4, 10),
            "catatan": random.choice(
                ("", "Merasa segar", "Sedikit pusing sore hari",
                 "Olahraga pagi 30 menit", "Begadang mengerjakan tugas")
            ),
        })

    if not db.semua_pengingat():
        db.tambah_pengingat("Minum air putih", "Sudah minum air belum? 💧", "09:00")
        db.tambah_pengingat("Minum obat / vitamin", "Jangan lupa vitamin harianmu.", "07:30")
        db.tambah_pengingat("Waktunya tidur", "Matikan gawai dan istirahat yang cukup.", "22:00")

    print(f"Data contoh tersimpan di {config.PATH_DB}")
    print("Akun demo -> nama pengguna: budi | kata sandi: budi123")
    print(f"Jumlah catatan: {db.jumlah_catatan()}")
    db.tutup()


if __name__ == "__main__":
    isi_data_contoh()

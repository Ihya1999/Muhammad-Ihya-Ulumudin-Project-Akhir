"""Lapisan akses data SQLite untuk aplikasi SehatKu (multi-pengguna).

Setiap pengguna memiliki profil, catatan, dan pengingat masing-masing.
Kata sandi disimpan sebagai hash PBKDF2-SHA256 dengan salt acak.
"""
import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

SKEMA = """
CREATE TABLE IF NOT EXISTS pengguna (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_pengguna TEXT NOT NULL UNIQUE COLLATE NOCASE,
    sandi_hash TEXT NOT NULL,
    garam TEXT NOT NULL,
    dibuat TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS profil (
    pengguna_id INTEGER PRIMARY KEY,
    nama TEXT NOT NULL DEFAULT '',
    tanggal_lahir TEXT NOT NULL DEFAULT '',
    jenis_kelamin TEXT NOT NULL DEFAULT 'Laki-laki',
    tinggi_cm REAL NOT NULL DEFAULT 0,
    golongan_darah TEXT NOT NULL DEFAULT '-',
    FOREIGN KEY (pengguna_id) REFERENCES pengguna (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS catatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pengguna_id INTEGER NOT NULL,
    tanggal TEXT NOT NULL,
    berat_kg REAL,
    sistolik INTEGER,
    diastolik INTEGER,
    gula_darah REAL,
    tidur_jam REAL,
    air_gelas INTEGER,
    catatan TEXT NOT NULL DEFAULT '',
    UNIQUE (pengguna_id, tanggal),
    FOREIGN KEY (pengguna_id) REFERENCES pengguna (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pengingat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pengguna_id INTEGER NOT NULL,
    judul TEXT NOT NULL,
    pesan TEXT NOT NULL DEFAULT '',
    jam TEXT NOT NULL,
    aktif INTEGER NOT NULL DEFAULT 1,
    terakhir_dikirim TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (pengguna_id) REFERENCES pengguna (id) ON DELETE CASCADE
);
"""

# Kolom catatan yang boleh dipakai pada kueri dinamis (mencegah salah ketik/injeksi)
KOLOM_CATATAN = {"berat_kg", "sistolik", "diastolik", "gula_darah", "tidur_jam", "air_gelas"}


class Database:
    def __init__(self, path):
        self.path = Path(str(path))
        self._cadangkan_skema_lama()
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SKEMA)
        self.conn.commit()
        self.pengguna_id = None

    def _cadangkan_skema_lama(self):
        """Database versi lama (tanpa tabel pengguna) diganti nama menjadi
        cadangan agar skema multi-pengguna dapat dibuat bersih."""
        if not self.path.exists():
            return
        conn = sqlite3.connect(str(self.path))
        try:
            tabel = {r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")}
        finally:
            conn.close()
        if "catatan" in tabel and "pengguna" not in tabel:
            cadangan = self.path.with_name(self.path.stem + "_lama.db")
            i = 1
            while cadangan.exists():
                cadangan = self.path.with_name(f"{self.path.stem}_lama{i}.db")
                i += 1
            self.path.rename(cadangan)

    def tutup(self):
        self.conn.close()

    # ----------------------------------------------------------- pengguna
    @staticmethod
    def _hash_sandi(sandi, garam):
        return hashlib.pbkdf2_hmac(
            "sha256", sandi.encode("utf-8"), bytes.fromhex(garam), 100_000
        ).hex()

    def daftar_pengguna(self, nama_pengguna, sandi, nama_lengkap=""):
        """Mendaftarkan akun baru. Mengembalikan (berhasil, pesan)."""
        garam = secrets.token_hex(16)
        try:
            kursor = self.conn.execute(
                "INSERT INTO pengguna (nama_pengguna, sandi_hash, garam, dibuat) "
                "VALUES (?, ?, ?, ?)",
                (nama_pengguna, self._hash_sandi(sandi, garam), garam,
                 datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
        except sqlite3.IntegrityError:
            return False, "Nama pengguna sudah terdaftar. Silakan pilih yang lain."
        self.conn.execute(
            "INSERT INTO profil (pengguna_id, nama) VALUES (?, ?)",
            (kursor.lastrowid, nama_lengkap.strip()),
        )
        self.conn.commit()
        return True, "Pendaftaran berhasil. Silakan masuk dengan akun barumu."

    def autentikasi(self, nama_pengguna, sandi):
        """Mengembalikan baris pengguna bila nama pengguna dan sandi cocok."""
        baris = self.conn.execute(
            "SELECT * FROM pengguna WHERE nama_pengguna = ?", (nama_pengguna,)
        ).fetchone()
        if baris and hmac.compare_digest(
            self._hash_sandi(sandi, baris["garam"]), baris["sandi_hash"]
        ):
            return baris
        return None

    def atur_pengguna(self, pengguna_id):
        """Menetapkan pengguna aktif; semua kueri data difilter untuknya."""
        self.pengguna_id = pengguna_id

    # ------------------------------------------------------------- profil
    def ambil_profil(self):
        baris = self.conn.execute(
            "SELECT * FROM profil WHERE pengguna_id = ?", (self.pengguna_id,)
        ).fetchone()
        if baris is None:
            self.conn.execute(
                "INSERT OR IGNORE INTO profil (pengguna_id) VALUES (?)",
                (self.pengguna_id,),
            )
            self.conn.commit()
            baris = self.conn.execute(
                "SELECT * FROM profil WHERE pengguna_id = ?", (self.pengguna_id,)
            ).fetchone()
        return baris

    def simpan_profil(self, data):
        self.conn.execute(
            """UPDATE profil SET
                   nama = :nama,
                   tanggal_lahir = :tanggal_lahir,
                   jenis_kelamin = :jenis_kelamin,
                   tinggi_cm = :tinggi_cm,
                   golongan_darah = :golongan_darah
               WHERE pengguna_id = :pengguna_id""",
            {**data, "pengguna_id": self.pengguna_id},
        )
        self.conn.commit()

    # ------------------------------------------------------------ catatan
    def simpan_catatan(self, data):
        """Menyimpan catatan harian; satu baris per tanggal per pengguna."""
        self.conn.execute(
            """INSERT INTO catatan
                   (pengguna_id, tanggal, berat_kg, sistolik, diastolik,
                    gula_darah, tidur_jam, air_gelas, catatan)
               VALUES
                   (:pengguna_id, :tanggal, :berat_kg, :sistolik, :diastolik,
                    :gula_darah, :tidur_jam, :air_gelas, :catatan)
               ON CONFLICT(pengguna_id, tanggal) DO UPDATE SET
                   berat_kg = excluded.berat_kg,
                   sistolik = excluded.sistolik,
                   diastolik = excluded.diastolik,
                   gula_darah = excluded.gula_darah,
                   tidur_jam = excluded.tidur_jam,
                   air_gelas = excluded.air_gelas,
                   catatan = excluded.catatan""",
            {**data, "pengguna_id": self.pengguna_id},
        )
        self.conn.commit()

    def semua_catatan(self, urut="DESC"):
        urut = "ASC" if urut.upper() == "ASC" else "DESC"
        return self.conn.execute(
            f"SELECT * FROM catatan WHERE pengguna_id = ? ORDER BY tanggal {urut}",
            (self.pengguna_id,),
        ).fetchall()

    def ambil_catatan(self, id_catatan):
        return self.conn.execute(
            "SELECT * FROM catatan WHERE id = ? AND pengguna_id = ?",
            (id_catatan, self.pengguna_id),
        ).fetchone()

    def ambil_catatan_tanggal(self, tanggal):
        return self.conn.execute(
            "SELECT * FROM catatan WHERE tanggal = ? AND pengguna_id = ?",
            (tanggal, self.pengguna_id),
        ).fetchone()

    def hapus_catatan(self, id_catatan):
        self.conn.execute(
            "DELETE FROM catatan WHERE id = ? AND pengguna_id = ?",
            (id_catatan, self.pengguna_id),
        )
        self.conn.commit()

    def jumlah_catatan(self):
        return self.conn.execute(
            "SELECT COUNT(*) FROM catatan WHERE pengguna_id = ?",
            (self.pengguna_id,),
        ).fetchone()[0]

    def nilai_terakhir(self, kolom):
        """Baris terakhir yang memiliki nilai pada kolom tertentu."""
        if kolom not in KOLOM_CATATAN:
            raise ValueError(f"Kolom tidak dikenal: {kolom}")
        return self.conn.execute(
            f"SELECT tanggal, {kolom} AS nilai FROM catatan "
            f"WHERE pengguna_id = ? AND {kolom} IS NOT NULL "
            f"ORDER BY tanggal DESC LIMIT 1",
            (self.pengguna_id,),
        ).fetchone()

    def tensi_terakhir(self):
        return self.conn.execute(
            "SELECT tanggal, sistolik, diastolik FROM catatan "
            "WHERE pengguna_id = ? AND sistolik IS NOT NULL "
            "AND diastolik IS NOT NULL ORDER BY tanggal DESC LIMIT 1",
            (self.pengguna_id,),
        ).fetchone()

    # ---------------------------------------------------------- pengingat
    def tambah_pengingat(self, judul, pesan, jam):
        self.conn.execute(
            "INSERT INTO pengingat (pengguna_id, judul, pesan, jam) "
            "VALUES (?, ?, ?, ?)",
            (self.pengguna_id, judul, pesan, jam),
        )
        self.conn.commit()

    def semua_pengingat(self):
        return self.conn.execute(
            "SELECT * FROM pengingat WHERE pengguna_id = ? ORDER BY jam",
            (self.pengguna_id,),
        ).fetchall()

    def set_aktif(self, id_pengingat, aktif):
        self.conn.execute(
            "UPDATE pengingat SET aktif = ? WHERE id = ? AND pengguna_id = ?",
            (1 if aktif else 0, id_pengingat, self.pengguna_id),
        )
        self.conn.commit()

    def hapus_pengingat(self, id_pengingat):
        self.conn.execute(
            "DELETE FROM pengingat WHERE id = ? AND pengguna_id = ?",
            (id_pengingat, self.pengguna_id),
        )
        self.conn.commit()

    def tandai_terkirim(self, id_pengingat, tanggal):
        self.conn.execute(
            "UPDATE pengingat SET terakhir_dikirim = ? WHERE id = ?",
            (tanggal, id_pengingat),
        )
        self.conn.commit()

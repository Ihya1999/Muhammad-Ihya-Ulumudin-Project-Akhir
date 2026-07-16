"""SehatKu — Aplikasi Desktop Pemantau Kesehatan Harian.

Titik masuk aplikasi. Jalankan dengan:  python main.py
Alur: jendela Masuk/Daftar -> jendela utama -> (Keluar) kembali ke Masuk.
"""
import ctypes
import sys


def _aktifkan_dpi_awareness():
    """Membuat tampilan tajam pada layar Windows dengan skala tinggi."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def main():
    _aktifkan_dpi_awareness()
    from sehatku import config
    from sehatku.database import Database
    from sehatku.ui.app import SehatKuApp
    from sehatku.ui.masuk import JendelaMasuk

    db = Database(config.PATH_DB)
    try:
        while True:
            masuk = JendelaMasuk(db)
            masuk.mainloop()
            if masuk.pengguna is None:  # jendela ditutup tanpa masuk
                break
            db.atur_pengguna(masuk.pengguna["id"])
            app = SehatKuApp(db, masuk.pengguna)
            app.mainloop()
            if not app.keluar_ke_login:  # ditutup biasa, bukan tombol Keluar
                break
    finally:
        db.tutup()


if __name__ == "__main__":
    main()

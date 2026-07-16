"""Notifikasi desktop menggunakan plyer.

Notifikasi dikirim dari thread terpisah agar antarmuka tidak tersendat.
"""
import sys
import threading

from plyer import notification

from sehatku import config


def kirim_notifikasi(judul, pesan):
    """Menampilkan notifikasi sistem (balon/toast Windows)."""

    def _kirim():
        try:
            notification.notify(
                title=judul,
                message=pesan or "Waktunya menjaga kesehatanmu!",
                app_name=config.NAMA_APLIKASI,
                timeout=10,
            )
        except Exception as galat:  # jangan sampai merobohkan aplikasi
            print(f"[SehatKu] Notifikasi gagal dikirim: {galat}", file=sys.stderr)

    threading.Thread(target=_kirim, daemon=True).start()

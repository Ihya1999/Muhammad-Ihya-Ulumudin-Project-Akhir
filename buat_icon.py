"""Membuat berkas icon.ico untuk PyInstaller dari logo Pillow."""
from pathlib import Path

from sehatku.assets import simpan_ikon

if __name__ == "__main__":
    tujuan = Path(__file__).parent / "icon.ico"
    simpan_ikon(tujuan)
    print(f"Ikon tersimpan: {tujuan}")

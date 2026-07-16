"""Aset visual aplikasi yang digambar langsung dengan Pillow (tanpa berkas gambar)."""
from PIL import Image, ImageDraw

WARNA_LOGO = (13, 148, 136, 255)  # teal


def buat_logo(ukuran: int = 64) -> Image.Image:
    """Menggambar logo SehatKu: kotak teal membulat berisi hati putih dan tanda plus.

    Digambar 4x lebih besar lalu diperkecil agar tepinya halus (anti-alias).
    """
    skala = 4
    s = ukuran * skala
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # latar kotak membulat
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 5, fill=WARNA_LOGO)

    # bentuk hati putih: dua lingkaran + segitiga
    lebar = s * 0.64
    x0 = (s - lebar) / 2
    y0 = s * 0.24
    r = lebar / 4
    d.ellipse([x0, y0, x0 + 2 * r, y0 + 2 * r], fill="white")
    d.ellipse([x0 + lebar / 2, y0, x0 + lebar, y0 + 2 * r], fill="white")
    d.polygon(
        [
            (x0 + lebar * 0.025, y0 + r * 1.35),
            (x0 + lebar * 0.975, y0 + r * 1.35),
            (x0 + lebar / 2, y0 + lebar * 0.92),
        ],
        fill="white",
    )

    # tanda plus (simbol kesehatan) di tengah hati
    cx = s / 2
    cy = y0 + r * 1.25
    tebal = s * 0.065
    panjang = s * 0.115
    d.rectangle([cx - panjang, cy - tebal, cx + panjang, cy + tebal], fill=WARNA_LOGO)
    d.rectangle([cx - tebal, cy - panjang, cx + tebal, cy + panjang], fill=WARNA_LOGO)

    return img.resize((ukuran, ukuran), Image.LANCZOS)


def simpan_ikon(path):
    """Menyimpan logo sebagai berkas .ico multi-ukuran untuk PyInstaller."""
    ukuran = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    buat_logo(256).save(str(path), format="ICO", sizes=ukuran)

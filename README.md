# 💚 SehatKu — Aplikasi Desktop Pemantau Kesehatan

Aplikasi desktop untuk mencatat dan memantau kondisi kesehatan harian:
berat badan & BMI, tekanan darah, gula darah, jam tidur, dan konsumsi air,
lengkap dengan login multi-akun, pengingat bernotifikasi, grafik
perkembangan, dan laporan PDF.

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| 🔐 **Masuk & Daftar** | Multi-akun dengan kata sandi ter-hash (PBKDF2-SHA256 + salt); data tiap akun terpisah |
| 🕐 **Jam langsung** | Tanggal dan jam digital berdetak di header aplikasi dan halaman masuk |
| 🏠 **Beranda** | Ringkasan kesehatan terkini (BMI, tensi, gula darah, air & tidur hari ini) + tips sehat |
| 📋 **Catatan** | Catat data kesehatan harian (satu catatan per tanggal, bisa diubah/dihapus) |
| 📈 **Statistik** | Grafik tren berat & BMI, tekanan darah, gula darah, serta pola tidur & minum air |
| ⏰ **Pengingat** | Pengingat minum obat/air/tidur dengan **notifikasi desktop** pada jam tertentu |
| 👤 **Profil** | Data diri; tinggi badan dipakai untuk perhitungan BMI otomatis |
| 🖨 **Laporan PDF** | Ekspor laporan lengkap (profil, ringkasan, grafik, riwayat) ke berkas PDF |
| ⎋ **Keluar** | Tombol logout di header untuk berganti akun tanpa menutup aplikasi |

## 🛠 Teknologi

| Library | Peran |
|---|---|
| `tkinter` + `ttk` | Antarmuka pengguna desktop |
| `sqlite3` | Penyimpanan data (berkas `data/sehatku.db`) |
| `plyer` | Notifikasi desktop untuk pengingat |
| `matplotlib` | Grafik statistik (ditanam di Tkinter & laporan PDF) |
| `Pillow` | Logo & ikon aplikasi (digambar otomatis, tanpa berkas gambar) |
| `reportlab` | Pembuatan laporan PDF |
| `pyinstaller` | Membungkus aplikasi menjadi satu berkas `.exe` |

## 🚀 Cara Menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Saat pertama dibuka, aplikasi menampilkan halaman **Masuk**. Pilih
*"Belum punya akun? Daftar di sini"* untuk membuat akun baru.

Ingin mencoba dengan akun demo + data contoh (14 hari) terlebih dahulu?

```bash
python data_contoh.py
python main.py
```

Akun demo: nama pengguna **budi**, kata sandi **budi123**.
Untuk mengosongkan data, hapus berkas `data/sehatku.db`.

## 📦 Build Menjadi EXE

Klik dua kali `build_exe.bat`, atau jalankan manual:

```bash
python buat_icon.py
python -m PyInstaller --noconfirm --clean --onefile --windowed --name SehatKu --icon icon.ico --hidden-import plyer.platforms.win.notification main.py
```

Hasil build berada di `dist/SehatKu.exe`. Database dibuat otomatis di folder
`data` di samping berkas EXE.

> Catatan: `--hidden-import plyer.platforms.win.notification` wajib disertakan
> karena plyer memuat modul platform secara dinamis dan tidak terdeteksi
> otomatis oleh PyInstaller.

## 📁 Struktur Proyek

```
projectakhirihya/
├── main.py                  # Titik masuk aplikasi
├── data_contoh.py           # Pengisi data demo (opsional)
├── buat_icon.py             # Pembuat icon.ico untuk build
├── build_exe.bat            # Skrip build PyInstaller
├── requirements.txt
└── sehatku/
    ├── config.py            # Nama aplikasi, warna, lokasi database
    ├── database.py          # SQLite: pengguna (auth), profil, catatan, pengingat
    ├── hitung.py            # BMI, kategori tensi, umur, validasi
    ├── waktu.py             # Format tanggal Indonesia
    ├── assets.py            # Logo/ikon digambar dengan Pillow
    ├── notifikasi.py        # Notifikasi desktop (plyer)
    ├── grafik.py            # Figur matplotlib
    ├── laporan.py           # Laporan PDF (reportlab)
    └── ui/
        ├── gaya.py          # Gaya ttk bersama semua jendela
        ├── masuk.py         # Jendela Masuk & Daftar (login/register)
        ├── app.py           # Jendela utama, jam header, penjadwal pengingat
        ├── beranda.py       # Tab Beranda
        ├── catatan.py       # Tab Catatan (CRUD)
        ├── statistik.py     # Tab Statistik (grafik)
        ├── pengingat.py     # Tab Pengingat
        └── profil.py        # Tab Profil
```

## ⚠️ Catatan

- Notifikasi pengingat hanya muncul selama aplikasi sedang berjalan.
- Database versi lama (sebelum ada fitur login) otomatis dicadangkan sebagai
  `data/sehatku_lama.db` saat aplikasi baru pertama kali dijalankan.
- Aplikasi ini bukan pengganti konsultasi dan diagnosis dokter.

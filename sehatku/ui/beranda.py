"""Tab Beranda: sapaan, kartu ringkasan kesehatan terkini, dan tips harian."""
import random
import tkinter as tk
from datetime import date
from tkinter import ttk

from sehatku import config
from sehatku.hitung import hitung_bmi, kategori_bmi, kategori_tensi

W = config.WARNA

TIPS = (
    "Minum air putih minimal 8 gelas sehari agar tubuh tetap terhidrasi.",
    "Tidur 7–9 jam setiap malam membantu pemulihan tubuh dan daya ingat.",
    "Jalan kaki 30 menit sehari baik untuk kesehatan jantung.",
    "Batasi gula tambahan maksimal 4 sendok makan per hari.",
    "Periksa tekanan darah secara rutin, minimal sebulan sekali.",
    "Konsumsi buah dan sayur 5 porsi setiap hari.",
    "Kelola stres dengan meditasi, olahraga ringan, atau hobi yang menyenangkan.",
    "Kurangi duduk terlalu lama — berdirilah dan bergeraklah tiap satu jam.",
)


class TabBeranda(ttk.Frame):
    def __init__(self, induk, app):
        super().__init__(induk, padding=18)
        self.app = app
        self.muat_ulang()

    # ------------------------------------------------------------------
    def muat_ulang(self):
        for anak in self.winfo_children():
            anak.destroy()

        db = self.app.db
        profil = db.ambil_profil()

        # ------------------------------------------------------- sapaan
        baris_atas = ttk.Frame(self)
        baris_atas.pack(fill="x")

        nama = profil["nama"].strip() or self.app.pengguna["nama_pengguna"]
        sapaan = f"Halo, {nama}! 👋"
        kiri = ttk.Frame(baris_atas)
        kiri.pack(side="left")
        tk.Label(kiri, text=sapaan, bg=W["latar"], fg=W["teks"],
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        pesan = ("Berikut ringkasan kesehatanmu."
                 if db.jumlah_catatan()
                 else "Mulai catat kondisi kesehatanmu hari ini, yuk!")
        if not nama:
            pesan += "  Lengkapi profilmu di tab Profil."
        tk.Label(kiri, text=pesan, bg=W["latar"], fg=W["teks_muda"],
                 font=("Segoe UI", 10)).pack(anchor="w")

        kanan = ttk.Frame(baris_atas)
        kanan.pack(side="right")
        ttk.Button(kanan, text="＋ Catat Hari Ini", style="Primer.TButton",
                   command=lambda: self.app.pilih_tab(self.app.tab_catatan)
                   ).pack(side="left", padx=(0, 8))
        ttk.Button(kanan, text="🖨 Ekspor Laporan PDF", style="Netral.TButton",
                   command=self.app.ekspor_pdf).pack(side="left")

        # ------------------------------------------------ kartu ringkasan
        wadah_kartu = ttk.Frame(self)
        wadah_kartu.pack(fill="x", pady=(18, 0))
        for i in range(5):
            wadah_kartu.columnconfigure(i, weight=1, uniform="kartu")

        berat = db.nilai_terakhir("berat_kg")
        bmi = hitung_bmi(berat["nilai"] if berat else None, profil["tinggi_cm"])
        tensi = db.tensi_terakhir()
        gula = db.nilai_terakhir("gula_darah")
        hari_ini = db.ambil_catatan_tanggal(str(date.today()))
        air_hari_ini = hari_ini["air_gelas"] if hari_ini else None
        tidur_semalam = hari_ini["tidur_jam"] if hari_ini else None

        kartu = [
            ("BMI", f"{bmi}" if bmi else "—", kategori_bmi(bmi), W["primer"]),
            ("Berat Terakhir",
             f"{berat['nilai']:g} kg" if berat else "—",
             berat["tanggal"] if berat else "belum ada data", W["aksen"]),
            ("Tekanan Darah",
             f"{tensi['sistolik']}/{tensi['diastolik']}" if tensi else "—",
             kategori_tensi(tensi["sistolik"], tensi["diastolik"])
             if tensi else "belum ada data", W["bahaya"]),
            ("Gula Darah",
             f"{gula['nilai']:g}" if gula else "—",
             f"mg/dL • {gula['tanggal']}" if gula else "belum ada data", W["ungu"]),
            ("Hari Ini",
             f"💧 {air_hari_ini if air_hari_ini is not None else '—'} gelas",
             f"😴 {f'{tidur_semalam:g} jam tidur' if tidur_semalam is not None else 'tidur belum dicatat'}",
             W["biru_muda"]),
        ]
        for i, (judul, nilai, sub, warna) in enumerate(kartu):
            self._buat_kartu(wadah_kartu, i, judul, nilai, sub, warna)

        # ----------------------------------------------------- tips sehat
        bingkai_tips = tk.Frame(self, bg="#fefce8", highlightbackground="#fde68a",
                                highlightthickness=1)
        bingkai_tips.pack(fill="x", pady=(18, 0))
        tk.Label(bingkai_tips, text="💡 Tips Sehat Hari Ini", bg="#fefce8",
                 fg="#92400e", font=("Segoe UI", 10, "bold")
                 ).pack(anchor="w", padx=14, pady=(10, 2))
        tk.Label(bingkai_tips, text=random.choice(TIPS), bg="#fefce8",
                 fg="#78350f", font=("Segoe UI", 10), wraplength=900,
                 justify="left").pack(anchor="w", padx=14, pady=(0, 10))

        # -------------------------------------------------------- statistik
        info = tk.Frame(self, bg=W["latar"])
        info.pack(fill="x", pady=(14, 0))
        terakhir = db.semua_catatan("DESC")
        teks_info = (
            f"Total catatan: {db.jumlah_catatan()}   •   "
            f"Catatan terakhir: {terakhir[0]['tanggal'] if terakhir else '—'}   •   "
            f"Pengingat aktif: {sum(1 for p in db.semua_pengingat() if p['aktif'])}"
        )
        tk.Label(info, text=teks_info, bg=W["latar"], fg=W["teks_muda"],
                 font=("Segoe UI", 9)).pack(anchor="w")

    # ------------------------------------------------------------------
    def _buat_kartu(self, induk, kolom, judul, nilai, sub, warna):
        kartu = tk.Frame(induk, bg="white", highlightbackground=W["garis"],
                         highlightthickness=1)
        kartu.grid(row=0, column=kolom, sticky="nsew",
                   padx=(0 if kolom == 0 else 10, 0))
        tk.Frame(kartu, bg=warna, height=4).pack(fill="x")
        tk.Label(kartu, text=judul, bg="white", fg=W["teks_muda"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        tk.Label(kartu, text=nilai, bg="white", fg=W["teks"],
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=12)
        tk.Label(kartu, text=sub, bg="white", fg=W["teks_muda"],
                 font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(0, 10))

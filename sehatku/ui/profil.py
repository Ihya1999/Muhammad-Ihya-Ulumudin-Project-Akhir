"""Tab Profil: data diri pengguna (nama, tanggal lahir, tinggi, dsb.)."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import ImageTk

from sehatku import config
from sehatku.assets import buat_logo
from sehatku.hitung import ke_angka, umur_dari_tanggal, validasi_tanggal

W = config.WARNA


class TabProfil(ttk.Frame):
    def __init__(self, induk, app):
        super().__init__(induk, padding=24)
        self.app = app
        self._logo = ImageTk.PhotoImage(buat_logo(72))
        self._bangun()
        self.muat_ulang()

    def _bangun(self):
        bingkai = ttk.Labelframe(self, text=" Data Diri ", padding=18)
        bingkai.pack(anchor="nw", fill="x")

        kiri = tk.Label(bingkai, image=self._logo, bg=W["latar"])
        kiri.grid(row=0, column=0, rowspan=6, sticky="n", padx=(0, 26))

        def baris(idx, label):
            ttk.Label(bingkai, text=label, foreground=W["teks_muda"],
                      font=("Segoe UI", 9)).grid(row=idx, column=1,
                                                 sticky="w", pady=(6, 0))

        baris(0, "Nama lengkap")
        self.entri_nama = ttk.Entry(bingkai, width=36, font=("Segoe UI", 10))
        self.entri_nama.grid(row=0, column=2, sticky="w", pady=(6, 0), padx=(12, 0))

        baris(1, "Tanggal lahir (YYYY-MM-DD)")
        self.entri_lahir = ttk.Entry(bingkai, width=18, font=("Segoe UI", 10))
        self.entri_lahir.grid(row=1, column=2, sticky="w", pady=(6, 0), padx=(12, 0))

        baris(2, "Jenis kelamin")
        self.pilih_kelamin = ttk.Combobox(bingkai, values=("Laki-laki", "Perempuan"),
                                          state="readonly", width=16,
                                          font=("Segoe UI", 10))
        self.pilih_kelamin.grid(row=2, column=2, sticky="w", pady=(6, 0), padx=(12, 0))

        baris(3, "Tinggi badan (cm)")
        self.entri_tinggi = ttk.Entry(bingkai, width=10, font=("Segoe UI", 10))
        self.entri_tinggi.grid(row=3, column=2, sticky="w", pady=(6, 0), padx=(12, 0))

        baris(4, "Golongan darah")
        self.pilih_goldar = ttk.Combobox(bingkai, values=("-", "A", "B", "AB", "O"),
                                         state="readonly", width=6,
                                         font=("Segoe UI", 10))
        self.pilih_goldar.grid(row=4, column=2, sticky="w", pady=(6, 0), padx=(12, 0))

        ttk.Button(bingkai, text="💾 Simpan Profil", style="Primer.TButton",
                   command=self._simpan).grid(row=5, column=2, sticky="w",
                                              pady=(16, 0), padx=(12, 0))

        self.label_info = tk.Label(self, text="", bg=W["latar"], fg=W["teks_muda"],
                                   font=("Segoe UI", 10), justify="left")
        self.label_info.pack(anchor="w", pady=(14, 0))

        tk.Label(self,
                 text="Tinggi badan dipakai untuk menghitung BMI secara otomatis "
                      "pada Beranda, Statistik, dan Laporan PDF.",
                 bg=W["latar"], fg=W["teks_muda"], font=("Segoe UI", 9),
                 wraplength=640, justify="left").pack(anchor="w", pady=(6, 0))

    # ------------------------------------------------------------ perilaku
    def muat_ulang(self):
        p = self.app.db.ambil_profil()
        self.entri_nama.delete(0, "end")
        self.entri_nama.insert(0, p["nama"])
        self.entri_lahir.delete(0, "end")
        self.entri_lahir.insert(0, p["tanggal_lahir"])
        self.pilih_kelamin.set(p["jenis_kelamin"] or "Laki-laki")
        self.entri_tinggi.delete(0, "end")
        if p["tinggi_cm"]:
            self.entri_tinggi.insert(0, f"{p['tinggi_cm']:g}")
        self.pilih_goldar.set(p["golongan_darah"] or "-")
        self._perbarui_info(p)

    def _perbarui_info(self, p):
        umur = umur_dari_tanggal(p["tanggal_lahir"])
        bagian = []
        if p["nama"]:
            bagian.append(f"👤 {p['nama']}")
        if umur is not None:
            bagian.append(f"{umur} tahun")
        bagian.append(f"Jumlah catatan tersimpan: {self.app.db.jumlah_catatan()}")
        self.label_info.config(text="   •   ".join(bagian))

    def _simpan(self):
        try:
            lahir = self.entri_lahir.get().strip()
            data = {
                "nama": self.entri_nama.get().strip(),
                "tanggal_lahir": validasi_tanggal(lahir) if lahir else "",
                "jenis_kelamin": self.pilih_kelamin.get(),
                "tinggi_cm": ke_angka(self.entri_tinggi.get(), "Tinggi badan") or 0,
                "golongan_darah": self.pilih_goldar.get(),
            }
        except ValueError as galat:
            messagebox.showwarning("Isian tidak valid", str(galat), parent=self)
            return
        self.app.db.simpan_profil(data)
        self._perbarui_info(self.app.db.ambil_profil())
        messagebox.showinfo("Tersimpan", "Profil berhasil diperbarui.", parent=self)

"""Jendela Masuk (login) dan Daftar (register) aplikasi SehatKu."""
import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from PIL import ImageTk

from sehatku import config
from sehatku.assets import buat_logo
from sehatku.ui.gaya import terapkan_gaya
from sehatku.waktu import tanggal_indonesia

W = config.WARNA


class JendelaMasuk(tk.Tk):
    """Jendela autentikasi. Setelah berhasil masuk, atribut `pengguna`
    berisi baris tabel pengguna dan jendela ditutup."""

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.pengguna = None
        self._mode = "masuk"
        self._id_jam = None

        self.title(f"{config.NAMA_APLIKASI} — Masuk")
        self.geometry("440x620")
        self.resizable(False, False)
        self.configure(bg=W["latar"])
        terapkan_gaya(self)

        self._logo = ImageTk.PhotoImage(buat_logo(80))
        self._logo_ikon = ImageTk.PhotoImage(buat_logo(64))
        self.iconphoto(True, self._logo_ikon)

        self._bangun()
        self._perbarui_jam()
        self.bind("<Return>", self._saat_enter)

    # ------------------------------------------------------------ tampilan
    def _bangun(self):
        kepala = tk.Frame(self, bg=W["primer"])
        kepala.pack(fill="x")
        tk.Label(kepala, image=self._logo, bg=W["primer"]).pack(pady=(26, 8))
        tk.Label(kepala, text=config.NAMA_APLIKASI, bg=W["primer"], fg="white",
                 font=("Segoe UI", 20, "bold")).pack()
        tk.Label(kepala, text=config.TAGLINE, bg=W["primer"], fg="#ccfbf1",
                 font=("Segoe UI", 10)).pack()
        self._label_jam = tk.Label(kepala, bg=W["primer"], fg="#99f6e4",
                                   font=("Segoe UI", 11, "bold"))
        self._label_jam.pack(pady=(8, 22))

        self._wadah = tk.Frame(self, bg=W["latar"])
        self._wadah.pack(fill="both", expand=True, padx=36, pady=(18, 10))

        self._form_masuk = self._buat_form_masuk()
        self._form_daftar = self._buat_form_daftar()
        self._tampilkan("masuk")

    def _bidang(self, induk, label, show=None):
        tk.Label(induk, text=label, bg=W["latar"], fg=W["teks_muda"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 1))
        entri = ttk.Entry(induk, width=34, font=("Segoe UI", 11), show=show or "")
        entri.pack(anchor="w", fill="x")
        return entri

    def _tautan(self, induk, teks, perintah):
        label = tk.Label(induk, text=teks, bg=W["latar"], fg=W["primer_gelap"],
                         font=("Segoe UI", 9, "underline"), cursor="hand2")
        label.pack(pady=(14, 0))
        label.bind("<Button-1>", lambda _p: perintah())

    def _buat_form_masuk(self):
        form = tk.Frame(self._wadah, bg=W["latar"])
        tk.Label(form, text="Masuk ke Akunmu", bg=W["latar"], fg=W["teks"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entri_masuk_nama = self._bidang(form, "Nama pengguna")
        self.entri_masuk_sandi = self._bidang(form, "Kata sandi", show="•")
        ttk.Button(form, text="Masuk", style="Primer.TButton",
                   command=self._masuk).pack(fill="x", pady=(18, 0))
        self._tautan(form, "Belum punya akun? Daftar di sini",
                     lambda: self._tampilkan("daftar"))
        return form

    def _buat_form_daftar(self):
        form = tk.Frame(self._wadah, bg=W["latar"])
        tk.Label(form, text="Buat Akun Baru", bg=W["latar"], fg=W["teks"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.entri_daftar_lengkap = self._bidang(form, "Nama lengkap")
        self.entri_daftar_nama = self._bidang(
            form, "Nama pengguna (3-20 huruf/angka/garis bawah)")
        self.entri_daftar_sandi = self._bidang(
            form, "Kata sandi (minimal 5 karakter)", show="•")
        self.entri_daftar_ulang = self._bidang(form, "Ulangi kata sandi", show="•")
        ttk.Button(form, text="Daftar", style="Primer.TButton",
                   command=self._daftar).pack(fill="x", pady=(18, 0))
        self._tautan(form, "Sudah punya akun? Masuk di sini",
                     lambda: self._tampilkan("masuk"))
        return form

    def _tampilkan(self, mode):
        self._mode = mode
        self._form_masuk.pack_forget()
        self._form_daftar.pack_forget()
        if mode == "masuk":
            self.geometry("440x620")
            self._form_masuk.pack(fill="both", expand=True)
            self.entri_masuk_nama.focus_set()
        else:
            self.geometry("440x760")  # form daftar lebih tinggi (4 isian)
            self._form_daftar.pack(fill="both", expand=True)
            self.entri_daftar_lengkap.focus_set()

    # ------------------------------------------------------------ perilaku
    def _perbarui_jam(self):
        if not self.winfo_exists():
            return
        kini = datetime.now()
        self._label_jam.config(
            text=f"{tanggal_indonesia(kini.date())}  •  {kini.strftime('%H:%M:%S')}")
        self._id_jam = self.after(1000, self._perbarui_jam)

    def destroy(self):
        # batalkan timer jam agar tidak menyisakan callback setelah jendela tutup
        if self._id_jam:
            self.after_cancel(self._id_jam)
            self._id_jam = None
        super().destroy()

    def _saat_enter(self, _peristiwa=None):
        if self._mode == "masuk":
            self._masuk()
        else:
            self._daftar()

    def _masuk(self):
        nama = self.entri_masuk_nama.get().strip()
        sandi = self.entri_masuk_sandi.get()
        if not nama or not sandi:
            messagebox.showwarning("Isian belum lengkap",
                                   "Isi nama pengguna dan kata sandi.", parent=self)
            return
        baris = self.db.autentikasi(nama, sandi)
        if baris is None:
            messagebox.showerror("Gagal masuk",
                                 "Nama pengguna atau kata sandi salah.", parent=self)
            self.entri_masuk_sandi.delete(0, "end")
            return
        self.pengguna = baris
        self.destroy()

    def _daftar(self):
        lengkap = self.entri_daftar_lengkap.get().strip()
        nama = self.entri_daftar_nama.get().strip()
        sandi = self.entri_daftar_sandi.get()
        ulang = self.entri_daftar_ulang.get()

        if not lengkap:
            messagebox.showwarning("Isian belum lengkap",
                                   "Isi nama lengkapmu.", parent=self)
            return
        if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", nama):
            messagebox.showwarning(
                "Nama pengguna tidak valid",
                "Nama pengguna harus 3-20 karakter dan hanya boleh berisi "
                "huruf, angka, atau garis bawah (tanpa spasi).", parent=self)
            return
        if len(sandi) < 5:
            messagebox.showwarning("Kata sandi terlalu pendek",
                                   "Kata sandi minimal 5 karakter.", parent=self)
            return
        if sandi != ulang:
            messagebox.showwarning("Kata sandi tidak cocok",
                                   "Ulangi kata sandi dengan nilai yang sama.",
                                   parent=self)
            return

        berhasil, pesan = self.db.daftar_pengguna(nama, sandi, lengkap)
        if not berhasil:
            messagebox.showwarning("Pendaftaran gagal", pesan, parent=self)
            return
        messagebox.showinfo("Pendaftaran berhasil", pesan, parent=self)
        for entri in (self.entri_daftar_lengkap, self.entri_daftar_nama,
                      self.entri_daftar_sandi, self.entri_daftar_ulang):
            entri.delete(0, "end")
        self._tampilkan("masuk")
        self.entri_masuk_nama.delete(0, "end")
        self.entri_masuk_nama.insert(0, nama)
        self.entri_masuk_sandi.focus_set()

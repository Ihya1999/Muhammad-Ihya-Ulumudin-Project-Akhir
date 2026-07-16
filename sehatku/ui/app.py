"""Jendela utama aplikasi SehatKu: header (dengan jam), tab, dan penjadwal pengingat."""
import os
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

from PIL import ImageTk

from sehatku import config
from sehatku.assets import buat_logo
from sehatku.laporan import buat_laporan_pdf
from sehatku.notifikasi import kirim_notifikasi
from sehatku.ui.beranda import TabBeranda
from sehatku.ui.catatan import TabCatatan
from sehatku.ui.gaya import terapkan_gaya
from sehatku.ui.pengingat import TabPengingat
from sehatku.ui.profil import TabProfil
from sehatku.ui.statistik import TabStatistik
from sehatku.waktu import tanggal_indonesia

W = config.WARNA


class SehatKuApp(tk.Tk):
    """Jendela utama. Dibuka setelah pengguna berhasil masuk.

    `db` sudah diatur ke pengguna aktif (db.atur_pengguna). Bila pengguna
    menekan tombol Keluar, atribut `keluar_ke_login` bernilai True sehingga
    main.py menampilkan kembali jendela masuk.
    """

    def __init__(self, db, pengguna):
        super().__init__()
        self.db = db
        self.pengguna = pengguna
        self.keluar_ke_login = False
        self._id_jam = None
        self._id_pengingat = None

        self.title(f"{config.NAMA_APLIKASI} — Aplikasi Pemantau Kesehatan")
        self.geometry("1100x720")
        self.minsize(960, 640)
        self.configure(bg=W["latar"])

        # logo digambar dengan Pillow; simpan referensi agar tidak dihapus GC
        self._logo_header = ImageTk.PhotoImage(buat_logo(46))
        self._logo_ikon = ImageTk.PhotoImage(buat_logo(64))
        self.iconphoto(True, self._logo_ikon)

        terapkan_gaya(self)
        self._bangun_header()
        self._bangun_tab()

        self._perbarui_jam()
        self._id_pengingat = self.after(3000, self._cek_pengingat)

    # ----------------------------------------------------------- header
    def _bangun_header(self):
        header = tk.Frame(self, bg=W["primer"])
        header.pack(fill="x")

        tk.Label(header, image=self._logo_header, bg=W["primer"]).pack(
            side="left", padx=(16, 10), pady=10)

        teks = tk.Frame(header, bg=W["primer"])
        teks.pack(side="left", pady=8)
        tk.Label(teks, text=config.NAMA_APLIKASI, bg=W["primer"], fg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(teks, text=config.TAGLINE, bg=W["primer"], fg="#ccfbf1",
                 font=("Segoe UI", 10)).pack(anchor="w")

        kanan = tk.Frame(header, bg=W["primer"])
        kanan.pack(side="right", padx=16)
        self._label_jam = tk.Label(kanan, bg=W["primer"], fg="#ccfbf1",
                                   font=("Segoe UI", 11))
        self._label_jam.pack(anchor="e")

        akun = tk.Frame(kanan, bg=W["primer"])
        akun.pack(anchor="e", pady=(2, 0))
        tk.Label(akun, text=f"👤 {self.pengguna['nama_pengguna']}",
                 bg=W["primer"], fg="white",
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 10))
        tombol_keluar = tk.Label(akun, text="⎋ Keluar", bg=W["primer_gelap"],
                                 fg="white", font=("Segoe UI", 9, "bold"),
                                 cursor="hand2", padx=10, pady=2)
        tombol_keluar.pack(side="left")
        tombol_keluar.bind("<Button-1>", lambda _p: self._keluar())

    def _perbarui_jam(self):
        """Jam digital pada header, diperbarui setiap detik."""
        if not self.winfo_exists():
            return
        kini = datetime.now()
        self._label_jam.config(
            text=f"{tanggal_indonesia(kini.date())}  •  🕐 {kini.strftime('%H:%M:%S')}")
        self._id_jam = self.after(1000, self._perbarui_jam)

    def destroy(self):
        # batalkan timer jam & pengingat agar tidak menyisakan callback
        for id_callback in (self._id_jam, self._id_pengingat):
            if id_callback:
                try:
                    self.after_cancel(id_callback)
                except tk.TclError:
                    pass
        self._id_jam = self._id_pengingat = None
        super().destroy()

    def _keluar(self):
        if messagebox.askyesno(
                "Keluar",
                f"Keluar dari akun {self.pengguna['nama_pengguna']} dan kembali "
                "ke halaman masuk?", parent=self):
            self.keluar_ke_login = True
            self.destroy()

    # -------------------------------------------------------------- tab
    def _bangun_tab(self):
        self.notebook = ttk.Notebook(self)

        self.tab_beranda = TabBeranda(self.notebook, self)
        self.tab_catatan = TabCatatan(self.notebook, self)
        self.tab_statistik = TabStatistik(self.notebook, self)
        self.tab_pengingat = TabPengingat(self.notebook, self)
        self.tab_profil = TabProfil(self.notebook, self)

        self.notebook.add(self.tab_beranda, text="  🏠 Beranda  ")
        self.notebook.add(self.tab_catatan, text="  📋 Catatan  ")
        self.notebook.add(self.tab_statistik, text="  📈 Statistik  ")
        self.notebook.add(self.tab_pengingat, text="  ⏰ Pengingat  ")
        self.notebook.add(self.tab_profil, text="  👤 Profil  ")

        self.notebook.pack(fill="both", expand=True, padx=10, pady=(8, 10))
        self.notebook.bind("<<NotebookTabChanged>>", self._saat_tab_berganti)

    def _saat_tab_berganti(self, _peristiwa=None):
        tab = self.nametowidget(self.notebook.select())
        if hasattr(tab, "muat_ulang"):
            tab.muat_ulang()

    def pilih_tab(self, tab):
        self.notebook.select(tab)

    # ------------------------------------------------------ laporan PDF
    def ekspor_pdf(self):
        records = self.db.semua_catatan("ASC")
        if not records:
            messagebox.showinfo(
                "Belum ada data",
                "Tambahkan catatan kesehatan terlebih dahulu sebelum membuat laporan.",
                parent=self,
            )
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Simpan Laporan Kesehatan",
            defaultextension=".pdf",
            filetypes=[("Dokumen PDF", "*.pdf")],
            initialfile=f"Laporan_SehatKu_{date.today()}.pdf",
        )
        if not path:
            return
        try:
            buat_laporan_pdf(path, self.db.ambil_profil(), records)
        except Exception as galat:
            messagebox.showerror("Gagal", f"Laporan gagal dibuat:\n{galat}", parent=self)
            return
        if messagebox.askyesno(
            "Laporan berhasil dibuat",
            f"Laporan tersimpan di:\n{path}\n\nBuka sekarang?",
            parent=self,
        ):
            try:
                os.startfile(path)
            except OSError:
                pass

    # ----------------------------------------------- penjadwal pengingat
    def _cek_pengingat(self):
        """Dipanggil tiap 20 detik: kirim notifikasi bila jam pengingat cocok."""
        kini = datetime.now()
        jam_kini = kini.strftime("%H:%M")
        hari_ini = kini.strftime("%Y-%m-%d")
        for p in self.db.semua_pengingat():
            if p["aktif"] and p["jam"] == jam_kini and p["terakhir_dikirim"] != hari_ini:
                kirim_notifikasi(f"⏰ {p['judul']}", p["pesan"])
                self.db.tandai_terkirim(p["id"], hari_ini)
        self._id_pengingat = self.after(20000, self._cek_pengingat)

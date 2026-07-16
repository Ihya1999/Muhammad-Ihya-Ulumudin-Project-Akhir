"""Tab Pengingat: kelola pengingat harian dengan notifikasi desktop (plyer)."""
import tkinter as tk
from tkinter import messagebox, ttk

from sehatku import config
from sehatku.notifikasi import kirim_notifikasi

W = config.WARNA


class TabPengingat(ttk.Frame):
    def __init__(self, induk, app):
        super().__init__(induk, padding=16)
        self.app = app
        self._bangun_form()
        self._bangun_tabel()
        self.muat_ulang()

    # ---------------------------------------------------------- formulir
    def _bangun_form(self):
        bingkai = ttk.Labelframe(self, text=" Tambah Pengingat Baru ", padding=12)
        bingkai.pack(fill="x")

        sel_judul = ttk.Frame(bingkai)
        sel_judul.grid(row=0, column=0, sticky="w", padx=(0, 18))
        ttk.Label(sel_judul, text="Judul", foreground=W["teks_muda"],
                  font=("Segoe UI", 9)).pack(anchor="w")
        self.entri_judul = ttk.Entry(sel_judul, width=26, font=("Segoe UI", 10))
        self.entri_judul.pack(anchor="w")

        sel_pesan = ttk.Frame(bingkai)
        sel_pesan.grid(row=0, column=1, sticky="w", padx=(0, 18))
        ttk.Label(sel_pesan, text="Pesan (opsional)", foreground=W["teks_muda"],
                  font=("Segoe UI", 9)).pack(anchor="w")
        self.entri_pesan = ttk.Entry(sel_pesan, width=40, font=("Segoe UI", 10))
        self.entri_pesan.pack(anchor="w")

        sel_jam = ttk.Frame(bingkai)
        sel_jam.grid(row=0, column=2, sticky="w", padx=(0, 18))
        ttk.Label(sel_jam, text="Jam", foreground=W["teks_muda"],
                  font=("Segoe UI", 9)).pack(anchor="w")
        baris_jam = ttk.Frame(sel_jam)
        baris_jam.pack(anchor="w")
        self.spin_jam = tk.Spinbox(baris_jam, from_=0, to=23, wrap=True, width=4,
                                   format="%02.0f", font=("Segoe UI", 10),
                                   justify="center")
        self.spin_jam.pack(side="left")
        ttk.Label(baris_jam, text=" : ").pack(side="left")
        self.spin_menit = tk.Spinbox(baris_jam, from_=0, to=59, wrap=True, width=4,
                                     format="%02.0f", font=("Segoe UI", 10),
                                     justify="center")
        self.spin_menit.pack(side="left")

        tombol = ttk.Frame(bingkai)
        tombol.grid(row=1, column=0, columnspan=3, sticky="w", pady=(12, 0))
        ttk.Button(tombol, text="＋ Tambah Pengingat", style="Primer.TButton",
                   command=self._tambah).pack(side="left", padx=(0, 8))
        ttk.Button(tombol, text="🔔 Uji Notifikasi", style="Netral.TButton",
                   command=self._uji_notifikasi).pack(side="left")

        ttk.Label(bingkai,
                  text="Contoh: \"Minum obat tekanan darah\" pukul 07:00. Notifikasi "
                       "muncul selama aplikasi SehatKu sedang berjalan.",
                  foreground=W["teks_muda"], font=("Segoe UI", 9)
                  ).grid(row=2, column=0, columnspan=3, sticky="w", pady=(8, 0))

    # ------------------------------------------------------------- tabel
    def _bangun_tabel(self):
        wadah = ttk.Frame(self)
        wadah.pack(fill="both", expand=True, pady=(14, 0))

        kolom = ("jam", "judul", "pesan", "status")
        judul = ("Jam", "Judul", "Pesan", "Status")
        lebar = (80, 220, 380, 100)
        self.tabel = ttk.Treeview(wadah, columns=kolom, show="headings",
                                  selectmode="browse")
        for k, j, l in zip(kolom, judul, lebar):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, width=l,
                              anchor="center" if k in ("jam", "status") else "w")

        gulir = ttk.Scrollbar(wadah, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

        bawah = ttk.Frame(self)
        bawah.pack(fill="x", pady=(10, 0))
        ttk.Button(bawah, text="Aktifkan / Nonaktifkan", style="Netral.TButton",
                   command=self._alih_aktif).pack(side="left", padx=(0, 8))
        ttk.Button(bawah, text="🗑 Hapus Pengingat", style="Bahaya.TButton",
                   command=self._hapus).pack(side="left")

    # ------------------------------------------------------------ perilaku
    def muat_ulang(self):
        self.tabel.delete(*self.tabel.get_children())
        for p in self.app.db.semua_pengingat():
            status = "✔ Aktif" if p["aktif"] else "✖ Nonaktif"
            self.tabel.insert("", "end", iid=str(p["id"]),
                              values=(p["jam"], p["judul"], p["pesan"] or "-", status))

    def _tambah(self):
        judul = self.entri_judul.get().strip()
        if not judul:
            messagebox.showwarning("Judul kosong",
                                   "Isi judul pengingat terlebih dahulu.", parent=self)
            return
        try:
            jam = int(self.spin_jam.get())
            menit = int(self.spin_menit.get())
            if not (0 <= jam <= 23 and 0 <= menit <= 59):
                raise ValueError
        except ValueError:
            messagebox.showwarning("Jam tidak valid",
                                   "Jam harus 00-23 dan menit 00-59.", parent=self)
            return
        self.app.db.tambah_pengingat(judul, self.entri_pesan.get().strip(),
                                     f"{jam:02d}:{menit:02d}")
        self.entri_judul.delete(0, "end")
        self.entri_pesan.delete(0, "end")
        self.muat_ulang()

    def _pengingat_terpilih(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Pilih pengingat",
                                "Klik salah satu baris pada tabel terlebih dahulu.",
                                parent=self)
            return None
        return int(pilihan[0])

    def _alih_aktif(self):
        id_p = self._pengingat_terpilih()
        if id_p is None:
            return
        for p in self.app.db.semua_pengingat():
            if p["id"] == id_p:
                self.app.db.set_aktif(id_p, not p["aktif"])
                break
        self.muat_ulang()

    def _hapus(self):
        id_p = self._pengingat_terpilih()
        if id_p is None:
            return
        if messagebox.askyesno("Hapus pengingat",
                               "Hapus pengingat yang dipilih?", parent=self):
            self.app.db.hapus_pengingat(id_p)
            self.muat_ulang()

    def _uji_notifikasi(self):
        kirim_notifikasi("SehatKu — Uji Notifikasi",
                         "Notifikasi berfungsi dengan baik. Tetap sehat! 💚")

"""Tab Catatan: formulir catatan kesehatan harian + tabel riwayat (CRUD)."""
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from sehatku import config
from sehatku.hitung import ke_angka, validasi_tanggal

W = config.WARNA


class TabCatatan(ttk.Frame):
    def __init__(self, induk, app):
        super().__init__(induk, padding=16)
        self.app = app
        self.entri = {}
        self._bangun_form()
        self._bangun_tabel()
        self._bersihkan()
        self.muat_ulang()

    # ---------------------------------------------------------- formulir
    def _bangun_form(self):
        bingkai = ttk.Labelframe(self, text=" Formulir Catatan Harian ", padding=12)
        bingkai.pack(fill="x")

        kolom = (
            # (kunci, label, lebar)
            ("tanggal", "Tanggal (YYYY-MM-DD)", 14),
            ("berat", "Berat (kg)", 8),
            ("sistolik", "Sistolik (mmHg)", 10),
            ("diastolik", "Diastolik (mmHg)", 10),
            ("gula", "Gula darah (mg/dL)", 12),
            ("tidur", "Tidur (jam)", 8),
            ("air", "Air (gelas)", 8),
            ("catatan", "Catatan / keluhan", 34),
        )
        for i, (kunci, label, lebar) in enumerate(kolom):
            baris, kol = divmod(i, 4)
            sel = ttk.Frame(bingkai)
            sel.grid(row=baris, column=kol, sticky="w", padx=(0, 18), pady=4)
            ttk.Label(sel, text=label, foreground=W["teks_muda"],
                      font=("Segoe UI", 9)).pack(anchor="w")
            e = ttk.Entry(sel, width=lebar, font=("Segoe UI", 10))
            e.pack(anchor="w")
            self.entri[kunci] = e

        tombol = ttk.Frame(bingkai)
        tombol.grid(row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))
        ttk.Button(tombol, text="💾 Simpan Catatan", style="Primer.TButton",
                   command=self._simpan).pack(side="left", padx=(0, 8))
        ttk.Button(tombol, text="🗑 Hapus", style="Bahaya.TButton",
                   command=self._hapus).pack(side="left", padx=(0, 8))
        ttk.Button(tombol, text="Bersihkan Formulir", style="Netral.TButton",
                   command=self._bersihkan).pack(side="left", padx=(0, 8))
        ttk.Button(tombol, text="🖨 Ekspor PDF", style="Netral.TButton",
                   command=self.app.ekspor_pdf).pack(side="left")

        ttk.Label(bingkai,
                  text="Satu catatan per tanggal — menyimpan pada tanggal yang sama "
                       "akan memperbarui catatan hari itu. Kolom boleh dikosongkan.",
                  foreground=W["teks_muda"], font=("Segoe UI", 9)
                  ).grid(row=3, column=0, columnspan=4, sticky="w", pady=(8, 0))

    # ------------------------------------------------------------- tabel
    def _bangun_tabel(self):
        wadah = ttk.Frame(self)
        wadah.pack(fill="both", expand=True, pady=(14, 0))

        kolom = ("tanggal", "berat", "tensi", "gula", "tidur", "air", "catatan")
        judul = ("Tanggal", "Berat (kg)", "Tensi", "Gula (mg/dL)",
                 "Tidur (jam)", "Air (gelas)", "Catatan")
        lebar = (100, 80, 80, 100, 90, 90, 320)

        self.tabel = ttk.Treeview(wadah, columns=kolom, show="headings",
                                  selectmode="browse")
        for k, j, l in zip(kolom, judul, lebar):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, width=l, anchor="w" if k == "catatan" else "center")

        gulir = ttk.Scrollbar(wadah, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

        self.tabel.bind("<<TreeviewSelect>>", self._saat_dipilih)

    # ------------------------------------------------------------ perilaku
    def muat_ulang(self):
        self._isi_tabel()

    def _isi_tabel(self):
        self.tabel.delete(*self.tabel.get_children())
        for r in self.app.db.semua_catatan("DESC"):
            tensi = (f"{r['sistolik']}/{r['diastolik']}"
                     if r["sistolik"] is not None and r["diastolik"] is not None
                     else "-")

            def fmt(v):
                return "-" if v is None else f"{v:g}"

            self.tabel.insert("", "end", iid=str(r["id"]), values=(
                r["tanggal"], fmt(r["berat_kg"]), tensi, fmt(r["gula_darah"]),
                fmt(r["tidur_jam"]), fmt(r["air_gelas"]), r["catatan"] or "-",
            ))

    def _saat_dipilih(self, _peristiwa=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        r = self.app.db.ambil_catatan(int(pilihan[0]))
        if not r:
            return
        isi = {
            "tanggal": r["tanggal"],
            "berat": r["berat_kg"],
            "sistolik": r["sistolik"],
            "diastolik": r["diastolik"],
            "gula": r["gula_darah"],
            "tidur": r["tidur_jam"],
            "air": r["air_gelas"],
            "catatan": r["catatan"],
        }
        for kunci, entri in self.entri.items():
            entri.delete(0, "end")
            nilai = isi[kunci]
            if nilai is not None and nilai != "":
                entri.insert(0, f"{nilai:g}" if isinstance(nilai, float) else str(nilai))

    def _baca_form(self):
        return {
            "tanggal": validasi_tanggal(self.entri["tanggal"].get()),
            "berat_kg": ke_angka(self.entri["berat"].get(), "Berat"),
            "sistolik": ke_angka(self.entri["sistolik"].get(), "Sistolik", bulat=True),
            "diastolik": ke_angka(self.entri["diastolik"].get(), "Diastolik", bulat=True),
            "gula_darah": ke_angka(self.entri["gula"].get(), "Gula darah"),
            "tidur_jam": ke_angka(self.entri["tidur"].get(), "Tidur"),
            "air_gelas": ke_angka(self.entri["air"].get(), "Air", bulat=True),
            "catatan": self.entri["catatan"].get().strip(),
        }

    def _simpan(self):
        try:
            data = self._baca_form()
        except ValueError as galat:
            messagebox.showwarning("Isian tidak valid", str(galat), parent=self)
            return
        self.app.db.simpan_catatan(data)
        self._isi_tabel()
        self._bersihkan()
        messagebox.showinfo("Tersimpan",
                            f"Catatan tanggal {data['tanggal']} berhasil disimpan.",
                            parent=self)

    def _hapus(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Pilih catatan",
                                "Klik salah satu baris pada tabel terlebih dahulu.",
                                parent=self)
            return
        r = self.app.db.ambil_catatan(int(pilihan[0]))
        if r and messagebox.askyesno(
                "Hapus catatan",
                f"Hapus catatan tanggal {r['tanggal']}?", parent=self):
            self.app.db.hapus_catatan(r["id"])
            self._isi_tabel()
            self._bersihkan()

    def _bersihkan(self):
        for entri in self.entri.values():
            entri.delete(0, "end")
        self.entri["tanggal"].insert(0, str(date.today()))

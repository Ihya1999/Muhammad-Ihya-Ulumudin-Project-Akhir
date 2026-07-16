"""Tab Statistik: grafik matplotlib yang ditanam di Tkinter."""
from tkinter import ttk

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk,
)

from sehatku import config, grafik

W = config.WARNA


class TabStatistik(ttk.Frame):
    def __init__(self, induk, app):
        super().__init__(induk, padding=16)
        self.app = app
        self._bangun()

    def _bangun(self):
        atas = ttk.Frame(self)
        atas.pack(fill="x")

        ttk.Label(atas, text="Pilih grafik:",
                  font=("Segoe UI", 10, "bold")).pack(side="left")
        self.pilihan = ttk.Combobox(atas, values=list(grafik.PILIHAN_GRAFIK),
                                    state="readonly", width=24,
                                    font=("Segoe UI", 10))
        self.pilihan.current(0)
        self.pilihan.pack(side="left", padx=10)
        self.pilihan.bind("<<ComboboxSelected>>", lambda _p: self._tampilkan())

        ttk.Button(atas, text="⟳ Muat Ulang", style="Netral.TButton",
                   command=self._tampilkan).pack(side="left")

        self.wadah_grafik = ttk.Frame(self)
        self.wadah_grafik.pack(fill="both", expand=True, pady=(12, 0))

    def muat_ulang(self):
        self._tampilkan()

    def _tampilkan(self):
        for anak in self.wadah_grafik.winfo_children():
            anak.destroy()

        records = self.app.db.semua_catatan("ASC")
        profil = self.app.db.ambil_profil()
        figur = grafik.buat_figur(self.pilihan.get(), records, profil["tinggi_cm"])

        kanvas = FigureCanvasTkAgg(figur, master=self.wadah_grafik)
        self.kanvas = kanvas
        kanvas.draw()
        NavigationToolbar2Tk(kanvas, self.wadah_grafik)  # otomatis pack di bawah
        widget = kanvas.get_tk_widget()
        widget.pack(fill="both", expand=True)

        def _sesuaikan_ukuran():
            # Pada layar berskala DPI tinggi, matplotlib menaikkan DPI figur
            # saat kanvas tampil (<Map>) tanpa memicu <Configure> ulang bila
            # pack mempertahankan ukuran widget, sehingga figur dirender lebih
            # besar dari widget dan terpotong. Samakan kembali ukuran figur
            # dengan ukuran widget sebenarnya.
            if not widget.winfo_exists():
                return
            lebar, tinggi = widget.winfo_width(), widget.winfo_height()
            if lebar > 1 and tinggi > 1:
                figur.set_size_inches(lebar / figur.dpi, tinggi / figur.dpi,
                                      forward=False)
                kanvas.draw_idle()

        # add="+" agar berjalan SETELAH handler <Map> milik matplotlib
        # (yang menaikkan DPI); after_idle menunggu proses event selesai.
        widget.bind("<Map>", lambda _e: self.after_idle(_sesuaikan_ukuran),
                    add="+")

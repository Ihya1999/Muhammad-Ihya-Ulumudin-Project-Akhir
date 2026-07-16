"""Gaya ttk bersama untuk semua jendela aplikasi SehatKu."""
from tkinter import ttk

from sehatku import config

W = config.WARNA


def terapkan_gaya(root):
    """Menerapkan tema dan gaya widget ttk pada sebuah jendela (root)."""
    gaya = ttk.Style(root)
    gaya.theme_use("clam")

    gaya.configure(".", font=("Segoe UI", 10), background=W["latar"],
                   foreground=W["teks"])
    gaya.configure("TFrame", background=W["latar"])
    gaya.configure("TLabel", background=W["latar"])
    gaya.configure("Kartu.TFrame", background=W["kartu"])

    gaya.configure("TNotebook", background=W["latar"], borderwidth=0)
    gaya.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"),
                   padding=(16, 9), background="#ccebe7",
                   foreground=W["teks"])
    gaya.map("TNotebook.Tab",
             background=[("selected", W["primer"])],
             foreground=[("selected", "white")])

    gaya.configure("Primer.TButton", background=W["primer"], foreground="white",
                   font=("Segoe UI", 10, "bold"), padding=(14, 7), borderwidth=0)
    gaya.map("Primer.TButton",
             background=[("active", W["primer_gelap"]), ("disabled", "#9ca3af")])
    gaya.configure("Bahaya.TButton", background=W["bahaya"], foreground="white",
                   font=("Segoe UI", 10, "bold"), padding=(14, 7), borderwidth=0)
    gaya.map("Bahaya.TButton", background=[("active", "#991b1b")])
    gaya.configure("Netral.TButton", background="#e2e8f0", foreground=W["teks"],
                   font=("Segoe UI", 10), padding=(14, 7), borderwidth=0)
    gaya.map("Netral.TButton", background=[("active", "#cbd5e1")])

    gaya.configure("Treeview", rowheight=28, font=("Segoe UI", 10),
                   background="white", fieldbackground="white")
    gaya.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                   background=W["primer"], foreground="white", padding=6)
    gaya.map("Treeview.Heading", background=[("active", W["primer_gelap"])])
    gaya.map("Treeview", background=[("selected", W["primer"])],
             foreground=[("selected", "white")])

    gaya.configure("TLabelframe", background=W["latar"], bordercolor=W["garis"])
    gaya.configure("TLabelframe.Label", background=W["latar"],
                   foreground=W["primer_gelap"], font=("Segoe UI", 10, "bold"))
    gaya.configure("TCombobox", padding=4)

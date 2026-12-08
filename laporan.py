import tkinter as tk
from tkinter import filedialog, ttk, messagebox

from praktikum13.export import tulis_rekap_csv, teks_slip
from praktikum13.model import periode_valid, rupiah
from praktikum13.ui_common import aman, tabel


class LaporanView(ttk.Frame):
    def __init__(self, parent, repo_gaji):
        super().__init__(parent, padding=15)
        self.repo_gaji = repo_gaji
        self.rows = {}

        ttk.Label(
            self, text="Riwayat, Slip, dan Rekap Gaji",
            font=("Arial", 16, "bold"),
        ).pack(anchor="w")

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=8)

        ttk.Label(bar, text="Cari").pack(side="left")
        self.var_cari = tk.StringVar()
        ttk.Entry(bar, textvariable=self.var_cari, width=20).pack(
            side="left", padx=(4, 10)
        )

        ttk.Label(bar, text="Periode (kosong = semua)").pack(side="left")
        self.var_periode = tk.StringVar()
        ttk.Entry(bar, textvariable=self.var_periode, width=10).pack(
            side="left", padx=(4, 10)
        )

        for label, aksi in [
            ("Muat Ulang", self.muat),
            ("Lihat Slip", self.slip),
            ("Rekap Periode", self.rekap),
        ]:
            ttk.Button(bar, text=label, command=aksi).pack(
                side="left", padx=4
            )

        ekspor = ttk.Frame(self)
        ekspor.pack(fill="x")
        ttk.Button(
            ekspor, text="Ekspor Slip TXT", command=self.ekspor_slip
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            ekspor, text="Ekspor Rekap CSV", command=self.ekspor_rekap
        ).pack(side="left")

        self.tree = tabel(
            self,
            dict(
                periode="Periode",
                nik="NIK",
                nama="Nama",
                jabatan="Jabatan",
                bruto="Bruto",
                potongan="Potongan",
                netto="Netto",
                dibuat="Dibuat",
            ),
        )
        self.tree.bind("<Double-1>", lambda event: self.slip())
        self.muat()

    def muat(self):
        def proses():
            rows = self.repo_gaji.riwayat(
                self.var_cari.get().strip(),
                self.var_periode.get().strip(),
            )
            self.tree.delete(*self.tree.get_children())
            self.rows = {str(r["id"]): r for r in rows}
            for key, r in self.rows.items():
                self.tree.insert(
                    "",
                    "end",
                    iid=key,
                    values=(
                        r["periode"],
                        r["nik"],
                        r["nama"],
                        r["jabatan"],
                        rupiah(r["bruto"]),
                        rupiah(r["potongan"]),
                        rupiah(r["netto"]),
                        str(r["dibuat_pada"]),
                    ),
                )
        aman(self, proses)

    def dipilih(self):
        keys = self.tree.selection()
        if not keys:
            raise ValueError("Pilih satu baris riwayat terlebih dahulu.")
        return self.rows[keys[0]]

    def slip(self):
        aman(self, lambda: tampilkan_slip(self, self.dipilih()))

    def rekap(self):
        def proses():
            periode = periode_valid(self.var_periode.get().strip())
            data = self.repo_gaji.rekap(periode)
            tampilkan_rekap(self, periode, data)
        aman(self, proses)

    def ekspor_slip(self):
        def proses():
            row = self.dipilih()
            path = filedialog.asksaveasfilename(
                parent=self,
                title="Ekspor Slip Gaji",
                defaultextension=".txt",
                initialfile=f"slip_gaji_{row['periode']}_{row['nik']}.txt",
                filetypes=[("File teks", "*.txt"), ("Semua file", "*.*")],
            )
            if not path:
                return
            with open(path, "w", encoding="utf-8", newline="") as file:
                file.write(teks_slip(row))
            messagebox.showinfo(
                "Ekspor berhasil", f"Slip disimpan ke:\n{path}", parent=self
            )
        aman(self, proses)

    def ekspor_rekap(self):
        def proses():
            periode = periode_valid(self.var_periode.get().strip())
            data = self.repo_gaji.rekap(periode)
            path = filedialog.asksaveasfilename(
                parent=self,
                title="Ekspor Rekap Gaji",
                defaultextension=".csv",
                initialfile=f"rekap_gaji_{periode}.csv",
                filetypes=[("File CSV", "*.csv"), ("Semua file", "*.*")],
            )
            if not path:
                return
            with open(path, "w", encoding="utf-8-sig", newline="") as file:
                tulis_rekap_csv(file, periode, data)
            messagebox.showinfo(
                "Ekspor berhasil", f"Rekap disimpan ke:\n{path}", parent=self
            )
        aman(self, proses)


# ---------- Dialog ----------
def tampilkan_slip(parent, row):
    window = tk.Toplevel(parent)
    window.title(f"Slip Gaji - {row['nama']}")
    window.geometry("560x520")
    window.transient(parent.winfo_toplevel())
    window.grab_set()

    text = tk.Text(
        window, font=("Courier New", 10), wrap="none", padx=15, pady=15
    )
    text.pack(fill="both", expand=True)

    text.insert("1.0", teks_slip(row))
    text.config(state="disabled")

    ttk.Button(window, text="Tutup", command=window.destroy).pack(pady=8)


def tampilkan_rekap(parent, periode, data):
    window = tk.Toplevel(parent)
    window.title(f"Rekap Gaji - {periode}")
    window.transient(parent.winfo_toplevel())
    window.grab_set()

    frame = ttk.Frame(window, padding=20)
    frame.pack(fill="both", expand=True)

    info = []
    if data is None or not data.get("jumlah"):
        ttk.Label(
            frame,
            text=f"Belum ada penggajian untuk periode {periode}.",
        ).grid(row=0, column=0, columnspan=2, sticky="w")
    else:
        info = [
            ("Periode", periode),
            ("Jumlah Transaksi", str(data["jumlah"])),
            ("Total Bruto", rupiah(data["total_bruto"])),
            ("Total Potongan", rupiah(data["total_potongan"])),
            ("Total Netto", rupiah(data["total_netto"])),
        ]
        for i, (label, value) in enumerate(info):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", pady=4, padx=4
            )
            ttk.Label(
                frame, text=": " + value, font=("Arial", 10, "bold")
            ).grid(row=i, column=1, sticky="w", pady=4)

    ttk.Button(frame, text="Tutup", command=window.destroy).grid(
        row=len(info) + 2, column=0, columnspan=2, pady=12
    )
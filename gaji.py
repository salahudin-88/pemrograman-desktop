import re
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from praktikum13.model import Penggajian, rupiah
from praktikum13.ui_common import aman


class ProsesGajiView(ttk.Frame):
    def __init__(self, parent, repo_karyawan, repo_gaji):
        super().__init__(parent, padding=15)
        self.repo_karyawan = repo_karyawan
        self.repo_gaji = repo_gaji
        self.map_karyawan = {}

        ttk.Label(
            self, text="Proses Gaji", font=("Arial", 16, "bold")
        ).pack(anchor="w")
        ttk.Label(
            self,
            text="Pilih karyawan aktif yang belum digaji pada periode terpilih.",
            foreground="#555",
        ).pack(anchor="w", pady=(0, 10))

        form = ttk.Frame(self)
        form.pack(fill="x", pady=6)
        form.columnconfigure(1, weight=1)

        # Karyawan
        ttk.Label(form, text="Karyawan").grid(
            row=0, column=0, sticky="w", padx=5, pady=4
        )
        self.var_karyawan = tk.StringVar()
        self.cb_karyawan = ttk.Combobox(
            form, textvariable=self.var_karyawan, state="readonly", width=40
        )
        self.cb_karyawan.grid(row=0, column=1, sticky="ew", padx=5, pady=4)
        self.cb_karyawan.bind("<<ComboboxSelected>>", self._preview)

        # Periode
        ttk.Label(form, text="Periode (YYYY-MM)").grid(
            row=1, column=0, sticky="w", padx=5, pady=4
        )
        self.var_periode = tk.StringVar(
            value=datetime.now().strftime("%Y-%m")
        )
        ttk.Entry(form, textvariable=self.var_periode, width=15).grid(
            row=1, column=1, sticky="w", padx=5, pady=4
        )
        self.var_periode.trace_add("write", self._muat_karyawan)

        # Jam Lembur
        ttk.Label(form, text="Jam Lembur").grid(
            row=2, column=0, sticky="w", padx=5, pady=4
        )
        self.var_jam = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.var_jam, width=15).grid(
            row=2, column=1, sticky="w", padx=5, pady=4
        )
        self.var_jam.trace_add("write", self._preview)

        # Tarif Lembur
        ttk.Label(form, text="Tarif Lembur (Rp/jam)").grid(
            row=3, column=0, sticky="w", padx=5, pady=4
        )
        self.var_tarif = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.var_tarif, width=15).grid(
            row=3, column=1, sticky="w", padx=5, pady=4
        )
        self.var_tarif.trace_add("write", self._preview)

        # Potongan
        ttk.Label(form, text="Potongan (Rp)").grid(
            row=4, column=0, sticky="w", padx=5, pady=4
        )
        self.var_pot = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.var_pot, width=15).grid(
            row=4, column=1, sticky="w", padx=5, pady=4
        )
        self.var_pot.trace_add("write", self._preview)

        # Panel preview
        preview = ttk.LabelFrame(self, text="Preview Perhitungan", padding=10)
        preview.pack(fill="x", pady=12)
        self.lbl_gaji = ttk.Label(preview, text="Gaji Pokok: -")
        self.lbl_tunjangan = ttk.Label(preview, text="Tunjangan: -")
        self.lbl_lembur = ttk.Label(preview, text="Uang Lembur: -")
        self.lbl_bruto = ttk.Label(preview, text="Bruto: -")
        self.lbl_netto = ttk.Label(preview, text="Netto: -")
        for w in (
            self.lbl_gaji, self.lbl_tunjangan, self.lbl_lembur,
            self.lbl_bruto, self.lbl_netto,
        ):
            w.pack(anchor="w")

        # Tombol aksi
        aksi = ttk.Frame(self)
        aksi.pack(fill="x", pady=6)
        ttk.Button(aksi, text="Simpan Gaji", command=self.simpan).pack(
            side="left"
        )
        ttk.Button(
            aksi, text="Muat Ulang Karyawan", command=self._muat_karyawan
        ).pack(side="left", padx=6)

        self._muat_karyawan()

    # ---------- Logika ----------
    def _muat_karyawan(self, *_):
        periode = self.var_periode.get().strip()
        self.map_karyawan = {}
        self.cb_karyawan["values"] = ()
        self.var_karyawan.set("")

        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", periode):
            self._preview()
            return

        def proses():
            rows = self.repo_gaji.karyawan_belum_digaji(periode)
            self.map_karyawan = {
                f"{r['nik']} - {r['nama']}": r for r in rows
            }
            values = list(self.map_karyawan)
            self.cb_karyawan["values"] = values
            if values:
                self.var_karyawan.set(values[0])
            self._preview()

        aman(self, proses)

    def _preview(self, *_):
        row = self.map_karyawan.get(self.var_karyawan.get())
        if row is None:
            for lbl, txt in (
                (self.lbl_gaji, "Gaji Pokok: -"),
                (self.lbl_tunjangan, "Tunjangan: -"),
                (self.lbl_lembur, "Uang Lembur: -"),
                (self.lbl_bruto, "Bruto: -"),
                (self.lbl_netto, "Netto: -"),
            ):
                lbl.config(text=txt)
            return

        self.lbl_gaji.config(
            text=f"Gaji Pokok: {rupiah(row['gaji_pokok'])}"
        )
        self.lbl_tunjangan.config(
            text=f"Tunjangan: {rupiah(row['tunjangan'])}"
        )

        try:
            jam = int(self.var_jam.get() or 0)
            tarif = int(self.var_tarif.get() or 0)
            pot = int(self.var_pot.get() or 0)
        except ValueError:
            self.lbl_lembur.config(text="Uang Lembur: (input tidak valid)")
            self.lbl_bruto.config(text="Bruto: -")
            self.lbl_netto.config(text="Netto: -")
            return

        lembur = jam * tarif
        bruto = int(row["gaji_pokok"]) + int(row["tunjangan"]) + lembur
        netto = bruto - pot
        self.lbl_lembur.config(text=f"Uang Lembur: {rupiah(lembur)}")
        self.lbl_bruto.config(text=f"Bruto: {rupiah(bruto)}")
        self.lbl_netto.config(
            text=f"Netto: {rupiah(netto)}"
            + ("  (PERINGATAN: negatif)" if netto < 0 else "")
        )

    def simpan(self):
        def proses():
            row = self.map_karyawan.get(self.var_karyawan.get())
            if row is None:
                raise ValueError(
                    "Pilih karyawan terlebih dahulu. "
                    "Jika daftar kosong, semua karyawan aktif sudah digaji "
                    "untuk periode ini."
                )
            data = {
                "karyawan_id": row["id"],
                "periode": self.var_periode.get().strip(),
                "nik": row["nik"],
                "nama": row["nama"],
                "jabatan": row["jabatan"],
                "gaji_pokok": row["gaji_pokok"],
                "tunjangan": row["tunjangan"],
                "jam_lembur": self.var_jam.get(),
                "tarif_lembur": self.var_tarif.get(),
                "potongan": self.var_pot.get(),
            }
            m = Penggajian.dari_form(data)
            self.repo_gaji.proses(m)
            messagebox.showinfo(
                "Berhasil",
                f"Gaji {m.nama} periode {m.periode} disimpan.\n"
                f"Netto: {rupiah(m.netto)}",
                parent=self,
            )
            self.var_jam.set("0")
            self.var_tarif.set("0")
            self.var_pot.set("0")
            self._muat_karyawan()

        aman(self, proses)
import re
from dataclasses import dataclass
from datetime import datetime

BATAS_UANG = 1_000_000_000_000


def teks(value, label, batas):
    hasil = str(value).strip()
    if not hasil or len(hasil) > batas:
        raise ValueError(f"{label} wajib diisi, maksimal {batas} karakter.")
    return hasil


def angka(value, label, maksimum=BATAS_UANG):
    raw = str(value).strip()
    if not re.fullmatch(r"[0-9]+", raw):
        raise ValueError(f"{label} harus angka bulat tanpa titik/koma, minimal 0.")
    hasil = int(raw)
    if hasil > maksimum:
        raise ValueError(f"{label} maksimal {maksimum}.")
    return hasil


def periode_valid(value):
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", value):
        raise ValueError("Periode harus YYYY-MM, misalnya 2026-10.")
    try:
        datetime.strptime(value, "%Y-%m")
    except ValueError as exc:
        raise ValueError("Periode tidak valid.") from exc
    return value


def rupiah(value):
    return "Rp " + f"{int(value):,}".replace(",", ".")


@dataclass(frozen=True)
class Karyawan:
    nik: str
    nama: str
    jabatan: str
    gaji_pokok: int
    tunjangan: int
    aktif: int = 1

    @classmethod
    def dari_form(cls, data):
        nik = teks(data["nik"], "Nomor Induk Karyawan", 20)
        if not re.fullmatch(r"[A-Za-z0-9-]+", nik):
            raise ValueError("NIK internal hanya huruf, angka, atau tanda hubung.")
        aktif = angka(data["aktif"], "Status aktif", 1)
        return cls(
            nik,
            teks(data["nama"], "Nama", 100),
            teks(data["jabatan"], "Jabatan", 60),
            angka(data["gaji_pokok"], "Gaji pokok"),
            angka(data["tunjangan"], "Tunjangan"),
            aktif,
        )


@dataclass(frozen=True)
class Penggajian:
    karyawan_id: int
    periode: str
    nik: str
    nama: str
    jabatan: str
    gaji_pokok: int
    tunjangan: int
    jam_lembur: int
    tarif_lembur: int
    potongan: int

    @property
    def uang_lembur(self):
        return self.jam_lembur * self.tarif_lembur

    @property
    def bruto(self):
        return self.gaji_pokok + self.tunjangan + self.uang_lembur

    @property
    def netto(self):
        return self.bruto - self.potongan

    @classmethod
    def dari_form(cls, data):
        karyawan_id = angka(data["karyawan_id"], "Karyawan", 2_000_000_000)
        if karyawan_id == 0:
            raise ValueError("Pilih karyawan terlebih dahulu.")
        obj = cls(
            karyawan_id=int(karyawan_id),
            periode=periode_valid(str(data["periode"]).strip()),
            nik=teks(data["nik"], "NIK", 20),
            nama=teks(data["nama"], "Nama", 100),
            jabatan=teks(data["jabatan"], "Jabatan", 60),
            gaji_pokok=angka(data["gaji_pokok"], "Gaji pokok"),
            tunjangan=angka(data["tunjangan"], "Tunjangan"),
            jam_lembur=angka(data["jam_lembur"], "Jam lembur", 999),
            tarif_lembur=angka(data["tarif_lembur"], "Tarif lembur"),
            potongan=angka(data["potongan"], "Potongan"),
        )
        if obj.netto < 0:
            raise ValueError("Potongan melebihi bruto; netto tidak boleh negatif.")
        return obj
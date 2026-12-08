import csv
import io
import unittest

from praktikum13.export import teks_slip, tulis_rekap_csv
from praktikum13.model import Karyawan, Penggajian, periode_valid


class ModelTests(unittest.TestCase):
    def test_payroll_calculations_use_integer_rupiah(self):
        payroll = Penggajian.dari_form(
            {
                "karyawan_id": "1",
                "periode": "2026-11",
                "nik": "KRY-01",
                "nama": "Contoh",
                "jabatan": "Staf",
                "gaji_pokok": "5000000",
                "tunjangan": "500000",
                "jam_lembur": "2",
                "tarif_lembur": "100000",
                "potongan": "250000",
            }
        )

        self.assertEqual(payroll.uang_lembur, 200000)
        self.assertEqual(payroll.bruto, 5700000)
        self.assertEqual(payroll.netto, 5450000)

    def test_payroll_rejects_fractional_and_negative_values(self):
        data = {
            "karyawan_id": "1",
            "periode": "2026-11",
            "nik": "KRY-01",
            "nama": "Contoh",
            "jabatan": "Staf",
            "gaji_pokok": "5000000",
            "tunjangan": "0",
            "jam_lembur": "0",
            "tarif_lembur": "0",
            "potongan": "0",
        }
        for field, value in (("gaji_pokok", "5.000.000"), ("potongan", "-1")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                Penggajian.dari_form({**data, field: value})

        with self.assertRaisesRegex(ValueError, "netto tidak boleh negatif"):
            Penggajian.dari_form({**data, "potongan": "5000001"})

    def test_employee_nik_is_an_internal_code(self):
        employee = Karyawan.dari_form(
            {
                "nik": "KRY-01",
                "nama": "Contoh",
                "jabatan": "Staf",
                "gaji_pokok": "5000000",
                "tunjangan": "0",
                "aktif": "1",
            }
        )
        self.assertEqual(employee.nik, "KRY-01")
        with self.assertRaises(ValueError):
            Karyawan.dari_form(
                {
                    "nik": "KRY 01",
                    "nama": "Contoh",
                    "jabatan": "Staf",
                    "gaji_pokok": "5000000",
                    "tunjangan": "0",
                    "aktif": "1",
                }
            )

    def test_period_must_be_year_and_month(self):
        self.assertEqual(periode_valid("2026-11"), "2026-11")
        for invalid in ("2026-00", "2026-13", "26-11", "2026/11"):
            with self.subTest(period=invalid), self.assertRaises(ValueError):
                periode_valid(invalid)

    def test_slip_export_contains_snapshot_and_amounts(self):
        slip = teks_slip(
            {
                "periode": "2026-11",
                "dibuat_pada": "2026-11-13",
                "nik": "KRY-01",
                "nama": "Contoh",
                "jabatan": "Staf",
                "gaji_pokok": 5000000,
                "tunjangan": 500000,
                "jam_lembur": 2,
                "tarif_lembur": 100000,
                "uang_lembur": 200000,
                "bruto": 5700000,
                "potongan": 250000,
                "netto": 5450000,
            }
        )
        self.assertIn("Nama           : Contoh", slip)
        self.assertIn("Netto          : Rp 5.450.000", slip)

    def test_csv_export_protects_formula_prefixes(self):
        for prefix in ("=", "+", "-", "@"):
            with self.subTest(prefix=prefix):
                output = io.StringIO(newline="")
                tulis_rekap_csv(
                    output,
                    f"{prefix}1+1",
                    {
                        "jumlah": 1,
                        "total_bruto": 5700000,
                        "total_potongan": 250000,
                        "total_netto": 5450000,
                    },
                )
                rows = list(csv.reader(io.StringIO(output.getvalue())))
                self.assertEqual(rows[1][0], f"'{prefix}1+1")
                self.assertEqual(
                    rows[1][1:], ["1", "5700000", "250000", "5450000"]
                )

    def test_csv_export_protects_formula_after_leading_whitespace(self):
        output = io.StringIO(newline="")
        tulis_rekap_csv(
            output,
            "\t@SUM(A1:A2)",
            None,
        )
        rows = list(csv.reader(io.StringIO(output.getvalue())))
        self.assertEqual(rows[1][0], "'\t@SUM(A1:A2)")
        self.assertEqual(rows[1][1:], ["0", "0", "0", "0"])


if __name__ == "__main__":
    unittest.main()

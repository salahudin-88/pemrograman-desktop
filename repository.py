from mysql.connector import IntegrityError

from praktikum13.database import koneksi


class KaryawanRepository:
    def semua(self, cari="", hanya_aktif=False):
        with koneksi() as db, db.cursor(dictionary=True) as cur:
            sql = (
                "SELECT * FROM karyawan "
                "WHERE (LOCATE(%s,nik)>0 OR LOCATE(%s,nama)>0)"
            )
            if hanya_aktif:
                sql += " AND aktif=1"
            cur.execute(sql + " ORDER BY nama,id", (cari, cari))
            return cur.fetchall()

    def simpan(self, m, id_karyawan=None):
        data = (
            m.nik, m.nama, m.jabatan,
            m.gaji_pokok, m.tunjangan, m.aktif,
        )
        try:
            with koneksi() as db, db.cursor() as cur:
                if id_karyawan is None:
                    cur.execute(
                        "INSERT INTO karyawan(nik,nama,jabatan,gaji_pokok,tunjangan,aktif) "
                        "VALUES(%s,%s,%s,%s,%s,%s)",
                        data,
                    )
                else:
                    cur.execute(
                        "SELECT id FROM karyawan WHERE id=%s FOR UPDATE",
                        (id_karyawan,),
                    )
                    if cur.fetchone() is None:
                        raise ValueError("Karyawan tidak ditemukan. Muat ulang data.")
                    cur.execute(
                        "UPDATE karyawan SET nik=%s,nama=%s,jabatan=%s,"
                        "gaji_pokok=%s,tunjangan=%s,aktif=%s WHERE id=%s",
                        data + (id_karyawan,),
                    )
                db.commit()
        except IntegrityError as exc:
            if exc.errno == 1062:
                raise ValueError("NIK internal sudah digunakan.") from exc
            raise

    def hapus(self, id_karyawan):
        try:
            with koneksi() as db, db.cursor() as cur:
                cur.execute("DELETE FROM karyawan WHERE id=%s", (id_karyawan,))
                if cur.rowcount == 0:
                    raise ValueError("Karyawan tidak ditemukan.")
                db.commit()
        except IntegrityError as exc:
            if exc.errno == 1451:
                raise ValueError(
                    "Karyawan memiliki riwayat gaji. "
                    "Ubah status menjadi nonaktif, jangan dihapus."
                ) from exc
            raise


class PenggajianRepository:
    def karyawan_belum_digaji(self, periode):
        with koneksi() as db, db.cursor(dictionary=True) as cur:
            cur.execute(
                "SELECT k.* FROM karyawan k "
                "WHERE k.aktif=1 AND k.id NOT IN "
                "(SELECT karyawan_id FROM penggajian WHERE periode=%s) "
                "ORDER BY k.nama, k.id",
                (periode,),
            )
            return cur.fetchall()

    def proses(self, m):
        data = (
            m.karyawan_id, m.periode, m.nik, m.nama, m.jabatan,
            m.gaji_pokok, m.tunjangan,
            m.jam_lembur, m.tarif_lembur, m.uang_lembur,
            m.potongan, m.bruto, m.netto,
        )
        try:
            with koneksi() as db, db.cursor() as cur:
                cur.execute(
                    "INSERT INTO penggajian("
                    "karyawan_id,periode,nik,nama,jabatan,"
                    "gaji_pokok,tunjangan,jam_lembur,tarif_lembur,uang_lembur,"
                    "potongan,bruto,netto) "
                    "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    data,
                )
                db.commit()
                return cur.lastrowid
        except IntegrityError as exc:
            if exc.errno == 1062:
                raise ValueError(
                    "Karyawan ini sudah digaji pada periode tersebut."
                ) from exc
            if exc.errno == 1452:
                raise ValueError(
                    "Karyawan tidak ditemukan. Muat ulang data."
                ) from exc
            raise

    def riwayat(self, cari="", periode=""):
        with koneksi() as db, db.cursor(dictionary=True) as cur:
            sql = (
                "SELECT * FROM penggajian "
                "WHERE (LOCATE(%s,nik)>0 OR LOCATE(%s,nama)>0)"
            )
            params = [cari, cari]
            if periode:
                sql += " AND periode=%s"
                params.append(periode)
            cur.execute(sql + " ORDER BY periode DESC, nama", params)
            return cur.fetchall()

    def detail(self, id_penggajian):
        with koneksi() as db, db.cursor(dictionary=True) as cur:
            cur.execute(
                "SELECT * FROM penggajian WHERE id=%s", (id_penggajian,)
            )
            return cur.fetchone()

    def rekap(self, periode):
        with koneksi() as db, db.cursor(dictionary=True) as cur:
            cur.execute(
                "SELECT periode, COUNT(*) AS jumlah, "
                "SUM(bruto) AS total_bruto, "
                "SUM(potongan) AS total_potongan, "
                "SUM(netto) AS total_netto "
                "FROM penggajian WHERE periode=%s GROUP BY periode",
                (periode,),
            )
            return cur.fetchone()

    def hapus(self, id_penggajian):
        with koneksi() as db, db.cursor() as cur:
            cur.execute(
                "DELETE FROM penggajian WHERE id=%s", (id_penggajian,)
            )
            if cur.rowcount == 0:
                raise ValueError("Transaksi gaji tidak ditemukan.")
            db.commit()
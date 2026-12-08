import mysql.connector
from mysql.connector import Error


def test_mysql_connection():
    connection = None
    cursor = None
    try:
        # Sesuaikan host, user, dan password dengan konfigurasi lokal Anda
        connection = mysql.connector.connect(
            host='localhost',
            database='db_test',   # hapus baris ini jika hanya test server
            user='root',
            password=''
        )

        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"Berhasil terhubung ke server MySQL Versi: {db_info}")

            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            record = cursor.fetchone()
            print(f"Connected to database: {record}")

    except Error as e:
        print(f"Gagal terhubung ke MySQL: {e}")

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()
            print("Koneksi MySQL ditutup.")


if __name__ == '__main__':
    test_mysql_connection()
import os
from dotenv import load_dotenv
from utils.extract import scrape_fashion
from utils.transform import transform_data
from utils.load import load_csv, load_gsheets, load_postgres

load_dotenv()


def main():
    """Fungsi utama untuk menjalankan ETL Pipeline"""

    # URL dan Credential dari .env
    BASE_URL = os.getenv('BASE_URL')
    SPREADSHEET_ID = os.getenv('SPREADSHEET_ID')
    CRED_FILE = os.getenv('GOOGLE_SHEETS_CRED_FILE')
    DB_URL = os.getenv('DB_URL')

    try:
        print('Menjalankan proses Extract')
        data = scrape_fashion(BASE_URL)

        if not data:
            print('Proses dihentikan: Tidak ada data yang berhasil di ambil')
            return

        print('Menjalankan proses Transform')
        df = transform_data(data)
        if df is None or df.empty:
            print('Proses dihentikan: Data kosong setelah transformasi')
            return

        print('Menjalankan proses Load')
        # Simpan CSV
        load_csv(df, filename='products.csv')
        # Simpan Google Sheets
        load_gsheets(df, spreadsheet_id=SPREADSHEET_ID, cred_file=CRED_FILE)
        # Simpan PostgreSQL
        load_postgres(df, table_name='products', db_url=DB_URL)

        print('SEMUA PROSES ETL BERHASIL!!')

    except Exception as e:
        print(f'ETL gagal: {e}')


if __name__ == '__main__':
    main()

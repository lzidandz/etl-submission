import pandas as pd
from sqlalchemy import create_engine
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build


def load_csv(df, filename='products.csv'):
    """Menyimpan DataFrame ke CSV"""
    try:
        df.to_csv(filename, index=False)
        print(f'Berhasil Menyimpan CSV')
    except Exception as e:
        print(f'Error menyimpan ke CSV: {e}')


def load_gsheets(df, spreadsheet_id, cred_file, range_name='Sheet1!A1'):
    """Menyimpan DataFrame ke Google Sheets"""
    try:
        SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
        credential = Credentials.from_service_account_file(cred_file, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=credential)
        sheet = service.spreadsheets()

        # Mengubah jika ada nilai kosong menjadi string kosong
        df = df.fillna("")

        # Menggabungkan header dan isi ke dalam bentuk list of lists
        values = [df.columns.values.tolist()] + df.values.tolist()
        body = {
            'values': values
        }
        result = sheet.values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='USER_ENTERED',
            body=body,
        ).execute()
        updated_cells = result.get('updatedCells')
        print(f'Berhasil menambahkan data {updated_cells} sel terisi')

    except Exception as e:
        print(f'Error pada proses Google Sheets: {e}')


def load_postgres(df, table_name='products', db_url=None):
    """Menyimpan data ke PostgreSQL"""
    try:
        engine = create_engine(db_url)
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f'Data berhasil disimpan ke PostgreSQL tabel: {table_name}')
    except Exception as e:
        print(f'Error saat menyimpan data: {e}')

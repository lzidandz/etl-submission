import pandas as pd


def transform_data(data):
    """Membersihkan dan transform data hasil scraping
    Mengubah tipe data, menghapus null/duplikat/invalid, dan konversi kurs"""
    try:
        df = pd.DataFrame(data)

        df.dropna(inplace=True)
        df.drop_duplicates(inplace=True)

        # Filter Invalid Data
        invalid_words = ['Unknown Product', 'Invalid Rating', 'Price Unavailable', 'Not Rated']
        for col in ['Title', 'Price', 'Rating']:
            for word in invalid_words:
                df = df[~df[col].astype(str).str.contains(
                    word, case=False, na=False)]

        # Transform Kolom 'Price'
        # Hapus simbol $, ubah ke float, dan kalikan dengan kurs
        df['Price'] = df['Price'].str.replace('$', '', regex=False).str.strip()
        df['Price'] = df['Price'].astype(float) * 16000

        # Transform Rating
        df['Rating'] = df['Rating'].str.extract(r'(\d+\.\d+)').astype(float)

        # Drop baris rating yang tidak bisa di-extract (NaN)
        df.dropna(subset=['Rating'], inplace=True)

        # Transform Colors
        df['Colors'] = df['Colors'].str.extract(r'(\d+)').astype(int)

        # Transform Size
        df['Size'] = df['Size'].str.replace('Size: ', '', regex=False).str.strip()

        # Transform Gender
        df['Gender'] = df['Gender'].str.replace('Gender: ', '', regex=False).str.strip()

        print(f'Transform Selesai. Total data bersih: {len(df)} baris')
        return df

    except Exception as e:
        print(f'Terjadi kesalahan saat transform data : {e}')
        return None

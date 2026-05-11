import unittest
import pandas as pd
from utils.transform import transform_data


class TestTransform(unittest.TestCase):

    def _make_valid_row(self, **kwargs):
        """Helper membuat satu baris data valid"""
        row = {
            "Title": "T-shirt 1",
            "Price": "$10.5",
            "Rating": "⭐ 4.0 / 5",
            "Colors": "3 Colors",
            "Size": "Size: M",
            "Gender": "Gender: Men",
            "Timestamp": "2025-01-01"
        }
        row.update(kwargs)
        return row

    def test_transform_data_success(self):
        """Test transformasi berhasil: invalid dan null dibuang, tipe data benar"""
        raw_data = [
            self._make_valid_row(),
            self._make_valid_row(Title="Unknown Product", Price="$0.0", Rating="Invalid Rating"),  # Akan dihapus
            {
                "Title": None, "Price": None, "Rating": None,
                "Colors": None, "Size": None, "Gender": None, "Timestamp": None
            }  # Akan dihapus
        ]

        df = transform_data(raw_data)

        # Harus tersisa 1 baris karena invalid dan null dibuang
        self.assertEqual(len(df), 1)

        # Cek hasil pembersihan angka dan teks
        self.assertAlmostEqual(df.iloc[0]['Price'], 10.5 * 16000)
        self.assertAlmostEqual(df.iloc[0]['Rating'], 4.0)
        self.assertEqual(df.iloc[0]['Colors'], 3)
        self.assertEqual(df.iloc[0]['Size'], "M")
        self.assertEqual(df.iloc[0]['Gender'], "Men")

    def test_transform_data_error(self):
        """Test transformasi mengembalikan None saat input tidak valid"""
        df = transform_data("Data Salah")
        self.assertIsNone(df)

    def test_transform_removes_unknown_product(self):
        """Test bahwa 'Unknown Product' pada kolom Title dihapus"""
        raw_data = [
            self._make_valid_row(Title="Unknown Product"),
            self._make_valid_row(Title="Hoodie 2"),
        ]
        df = transform_data(raw_data)
        self.assertNotIn("Unknown Product", df['Title'].values)

    def test_transform_removes_invalid_rating(self):
        """Test bahwa 'Invalid Rating' pada kolom Rating dihapus"""
        raw_data = [
            self._make_valid_row(Rating="Invalid Rating"),
            self._make_valid_row(Title="Pants 3"),
        ]
        df = transform_data(raw_data)
        self.assertEqual(len(df), 1)

    def test_transform_removes_price_unavailable(self):
        """Test bahwa 'Price Unavailable' dihapus"""
        raw_data = [
            self._make_valid_row(Price="Price Unavailable"),
            self._make_valid_row(Title="Jacket 4"),
        ]
        df = transform_data(raw_data)
        self.assertEqual(len(df), 1)

    def test_transform_removes_duplicates(self):
        """Test bahwa duplikat dihapus"""
        row = self._make_valid_row()
        raw_data = [row, row, row]
        df = transform_data(raw_data)
        self.assertEqual(len(df), 1)

    def test_transform_price_converted_to_rupiah(self):
        """Test konversi harga dari USD ke Rupiah (× 16.000)"""
        raw_data = [self._make_valid_row(Price="$102.15")]
        df = transform_data(raw_data)
        self.assertAlmostEqual(df.iloc[0]['Price'], 102.15 * 16000, places=0)

    def test_transform_size_no_prefix(self):
        """Test kolom Size tidak mengandung prefix 'Size: '"""
        raw_data = [self._make_valid_row(Size="Size: XL")]
        df = transform_data(raw_data)
        self.assertEqual(df.iloc[0]['Size'], "XL")

    def test_transform_gender_no_prefix(self):
        """Test kolom Gender tidak mengandung prefix 'Gender: '"""
        raw_data = [self._make_valid_row(Gender="Gender: Unisex")]
        df = transform_data(raw_data)
        self.assertEqual(df.iloc[0]['Gender'], "Unisex")

    def test_transform_colors_is_integer(self):
        """Test kolom Colors berisi angka saja (integer)"""
        raw_data = [self._make_valid_row(Colors="5 Colors")]
        df = transform_data(raw_data)
        self.assertEqual(df.iloc[0]['Colors'], 5)

    def test_transform_rating_is_float(self):
        """Test kolom Rating bertipe float"""
        raw_data = [self._make_valid_row(Rating="4.8 / 5")]
        df = transform_data(raw_data)
        self.assertIsInstance(df.iloc[0]['Rating'], float)

    def test_transform_timestamp_preserved(self):
        """Test kolom Timestamp tetap ada setelah transformasi"""
        raw_data = [self._make_valid_row()]
        df = transform_data(raw_data)
        self.assertIn('Timestamp', df.columns)

    def test_transform_empty_list(self):
        """Test transformasi dengan list kosong"""
        df = transform_data([])
        # DataFrame kosong atau None sama-sama diterima
        self.assertTrue(df is None or (isinstance(df, __import__('pandas').DataFrame) and df.empty))


if __name__ == '__main__':
    unittest.main()

import unittest
import pandas as pd
from unittest.mock import patch, Mock, MagicMock
from utils.load import load_csv, load_gsheets, load_postgres


class TestLoad(unittest.TestCase):

    def setUp(self):
        """Membuat DataFrame bohongan untuk diuji"""
        self.df = pd.DataFrame({
            "Title": ["Baju Keren", "Hoodie Kece"],
            "Price": [168000.0, 320000.0],
            "Rating": [4.5, 4.0],
            "Colors": [3, 2],
            "Size": ["M", "L"],
            "Gender": ["Men", "Women"],
            "Timestamp": ["2025-01-01", "2025-01-01"]
        })

    @patch("utils.load.pd.DataFrame.to_csv")
    def test_load_csv(self, mock_to_csv):
        """Test load_csv memanggil to_csv dengan benar"""
        load_csv(self.df, "dummy.csv")
        # Memastikan fungsi to_csv milik pandas benar-benar dipanggil
        mock_to_csv.assert_called_once()

    @patch("utils.load.pd.DataFrame.to_csv", side_effect=Exception("Disk penuh"))
    def test_load_csv_error(self, mock_to_csv):
        """Test load_csv menangani error dengan benar"""
        # Tidak boleh raise exception, hanya print pesan error
        try:
            load_csv(self.df, "dummy.csv")
        except Exception:
            self.fail("load_csv seharusnya tidak raise exception")

    @patch("utils.load.build")
    @patch("utils.load.Credentials.from_service_account_file")
    def test_load_gsheets(self, mock_creds, mock_build):
        """Test load_gsheets memanggil Google API dengan benar"""
        # Memalsukan Google API Service
        mock_service = Mock()
        mock_build.return_value = mock_service

        load_gsheets(self.df, "dummy_id", cred_file="dummy.json")

        # Asersi bahwa autentikasi dan eksekusi dipanggil
        mock_creds.assert_called_once()
        mock_build.assert_called_once()
        mock_service.spreadsheets().values().update().execute.assert_called_once()

    @patch("utils.load.build", side_effect=Exception("API Error"))
    @patch("utils.load.Credentials.from_service_account_file")
    def test_load_gsheets_error(self, mock_creds, mock_build):
        """Test load_gsheets menangani error dengan benar"""
        try:
            load_gsheets(self.df, "dummy_id", cred_file="dummy.json")
        except Exception:
            self.fail("load_gsheets seharusnya tidak raise exception")

    @patch("utils.load.create_engine")
    @patch("utils.load.pd.DataFrame.to_sql")
    def test_load_postgres(self, mock_to_sql, mock_create_engine):
        """Test load_postgres memanggil create_engine dan to_sql"""
        load_postgres(self.df, "dummy_table", "postgresql://user:pass@localhost/db")

        # Asersi koneksi database terjadi
        mock_create_engine.assert_called_once()
        mock_to_sql.assert_called_once()

    @patch("utils.load.create_engine", side_effect=Exception("Koneksi gagal"))
    def test_load_postgres_error(self, mock_create_engine):
        """Test load_postgres menangani error koneksi dengan benar"""
        try:
            load_postgres(self.df, "dummy_table", "postgresql://invalid")
        except Exception:
            self.fail("load_postgres seharusnya tidak raise exception")

    @patch("utils.load.pd.DataFrame.to_csv")
    def test_load_csv_called_with_filename(self, mock_to_csv):
        """Test load_csv dipanggil dengan nama file yang benar"""
        load_csv(self.df, filename="products.csv")
        mock_to_csv.assert_called_once_with("products.csv", index=False)


if __name__ == '__main__':
    unittest.main()

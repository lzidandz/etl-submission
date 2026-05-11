import unittest
from unittest.mock import patch, Mock
from bs4 import BeautifulSoup
import requests
from utils.extract import fetching_content, extract_fashion_data, scrape_fashion


class TestExtract(unittest.TestCase):

    @patch("utils.extract.requests.Session")
    def test_fetching_content_success(self, mock_session):
        """Test fetching_content berhasil mengembalikan konten HTML"""
        # Menyimpan mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b"<html><body>Test</body></html>"

        # Mengatur agar session.get() mengembalikan mock response
        mock_session.return_value.get.return_value = mock_response

        # Menjalankan fungsi dan pengecekan
        result = fetching_content('https://example.com')
        self.assertEqual(result, b"<html><body>Test</body></html>")

    @patch('utils.extract.requests.Session')
    def test_fetching_content_error(self, mock_session):
        """Test fetching_content mengembalikan None saat terjadi error"""
        # Memalsukan terjadinya error saat session.get() dipanggil
        mock_session.return_value.get.side_effect = requests.exceptions.RequestException('Error')
        result = fetching_content('https://example.com')
        self.assertIsNone(result)

    def test_extract_fashion_data_success(self):
        """Test extract_fashion_data berhasil mengekstrak data dari HTML"""
        # Menyiapkan HTML Dummy
        html = """
        <div class="collection-card">
            <div class="product-details">
                <h3>Baju Keren</h3>
                <span class="price">$50.0</span>
                <p>4.5 / 5</p>
                <p>2 Colors</p>
                <p>Size: L</p>
                <p>Gender: Women</p>
            </div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        product_element = soup.find('div', class_='collection-card')
        result = extract_fashion_data(product_element)

        self.assertEqual(result['Title'], 'Baju Keren')
        self.assertEqual(result['Price'], '$50.0')
        self.assertEqual(result['Colors'], '2 Colors')
        self.assertEqual(result['Size'], 'Size: L')
        self.assertEqual(result['Gender'], 'Gender: Women')
        self.assertIn('Timestamp', result)  # Untuk memastikan timestamp ikut terekstrak

    def test_extract_fashion_data_error(self):
        """Test extract_fashion_data mengembalikan None saat input salah"""
        # Memberikan input yang salah
        result = extract_fashion_data("Bukan elemen HTML")
        self.assertIsNone(result)

    def test_extract_fashion_data_missing_details(self):
        """Test extract_fashion_data mengembalikan None saat product-details tidak ada"""
        html = """<div class="collection-card"><p>Tidak ada detail</p></div>"""
        soup = BeautifulSoup(html, 'html.parser')
        product_element = soup.find('div', class_='collection-card')
        result = extract_fashion_data(product_element)
        self.assertIsNone(result)

    @patch('utils.extract.fetching_content')
    @patch('utils.extract.time.sleep')
    def test_scrape_fashion_stops_on_no_next_page(self, mock_sleep, mock_fetch):
        """Test scrape_fashion berhenti saat tidak ada tombol next"""
        html = """
        <html><body>
            <div class="collection-card">
                <div class="product-details">
                    <h3>Produk A</h3>
                    <span class="price">$20.0</span>
                    <p>4.0 / 5</p>
                    <p>3 Colors</p>
                    <p>Size: M</p>
                    <p>Gender: Men</p>
                </div>
            </div>
        </body></html>
        """
        mock_fetch.return_value = html.encode()
        result = scrape_fashion('https://fashion-studio.dicoding.dev/', delay=0)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)

    @patch('utils.extract.fetching_content')
    def test_scrape_fashion_returns_empty_on_no_content(self, mock_fetch):
        """Test scrape_fashion mengembalikan list kosong saat konten tidak ditemukan"""
        mock_fetch.return_value = None
        result = scrape_fashion('https://fashion-studio.dicoding.dev/', delay=0)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)


if __name__ == '__main__':
    unittest.main()

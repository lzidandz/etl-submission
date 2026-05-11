# 🛍️ Fashion ETL Pipeline

Pipeline ETL (Extract, Transform, Load) untuk mengambil data produk fashion dari website [Fashion Studio Dicoding](https://fashion-studio.dicoding.dev/), membersihkan data, dan menyimpannya ke berbagai target: CSV, Google Sheets, dan PostgreSQL.

## 📁 Struktur Proyek

```
etl-submission-main/
├── main.py                  # Entry point utama ETL pipeline
├── utils/
│   ├── extract.py           # Modul scraping data dari website
│   ├── transform.py         # Modul pembersihan & transformasi data
│   └── load.py              # Modul penyimpanan data (CSV, GSheets, PostgreSQL)
├── tests/
│   ├── test_extract.py      # Unit test untuk modul extract
│   ├── test_transform.py    # Unit test untuk modul transform
│   └── test_load.py         # Unit test untuk modul load
├── google-sheets-api.json   # Credential Google Sheets API (tidak di-commit)
├── requirements.txt         # Daftar dependensi Python
├── .env                     # Environment variables (tidak di-commit)
├── .env.example             # Template environment variables
└── .gitignore               # File yang diabaikan Git
```

## 🚀 Cara Menjalankan

### 1. Clone & Install Dependencies

```bash
# Clone repository
git clone <repository-url>
cd etl-submission-main

# Buat virtual environment (opsional tapi direkomendasikan)
python -m venv venv
source venv/bin/activate      # Linux/MacOS
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Konfigurasi Environment

Salin file `.env.example` ke `.env` lalu isi dengan nilai yang sesuai:

```bash
cp .env.example .env
```

Isi variabel berikut di file `.env`:

| Variabel | Deskripsi | Contoh |
|---|---|---|
| `BASE_URL` | URL target scraping | `https://fashion-studio.dicoding.dev/` |
| `SPREADSHEET_ID` | ID Google Spreadsheet tujuan | `your_spreadsheet_id` |
| `GOOGLE_SHEETS_CRED_FILE` | Path ke file credential Google API | `./google-sheets-api.json` |
| `DB_URL` | Connection string PostgreSQL | `postgresql://user:pass@localhost:5432/fashiondb` |

### 3. Setup Google Sheets API

Letakkan file credential Google Service Account (`google-sheets-api.json`) di root folder proyek. Pastikan service account memiliki akses ke spreadsheet yang dituju.

### 4. Setup PostgreSQL

Pastikan PostgreSQL berjalan dan database sudah dibuat:

```sql
CREATE DATABASE fashiondb;
```

### 5. Jalankan Pipeline

```bash
# Linux/MacOS
python3 main.py

# Windows
py main.py
```

## 🧪 Testing

```bash
# Jalankan unit test
python3 -m pytest tests/

# Jalankan dengan coverage
coverage run -m pytest tests/
coverage report
```

## 🔄 Alur ETL

```
┌──────────┐    ┌─────────────┐    ┌──────────────────────┐
│ EXTRACT  │───▶│  TRANSFORM  │───▶│        LOAD          │
│          │    │             │    │                      │
│ Scraping │    │ Bersihkan   │    │ ✅ CSV               │
│ website  │    │ data:       │    │ ✅ Google Sheets     │
│ Fashion  │    │ - Hapus NA  │    │ ✅ PostgreSQL        │
│ Studio   │    │ - Hapus dup │    │                      │
│          │    │ - Konversi  │    │                      │
│          │    │   harga ($→ │    │                      │
│          │    │   Rp)       │    │                      │
└──────────┘    └─────────────┘    └──────────────────────┘
```

### Extract
- Mengambil data produk fashion dari website secara pagination otomatis (deteksi tombol Next)
- Mengekstrak: Title, Price, Rating, Colors, Size, Gender, Timestamp

### Transform
- Menghapus data null dan duplikat
- Menghapus data invalid (Unknown Product, Invalid Rating, Price Unavailable, Not Rated)
- Konversi harga dari USD ke IDR (× 16.000)
- Parsing rating, jumlah warna, ukuran, dan gender

### Load
- **CSV**: Menyimpan ke file `products.csv`
- **Google Sheets**: Menulis ke spreadsheet via Google Sheets API v4
- **PostgreSQL**: Menyimpan ke tabel `products` di database via SQLAlchemy

## 📦 Dependencies

| Package | Versi | Kegunaan |
|---|---|---|
| `pandas` | ~2.2 | Manipulasi data |
| `requests` | ~2.32 | HTTP requests |
| `beautifulsoup4` | ~4.12 | Parsing HTML |
| `sqlalchemy` | ~2.0 | ORM PostgreSQL |
| `psycopg2-binary` | ~2.9 | Driver PostgreSQL |
| `google-auth` | ~2.36 | Autentikasi Google API |
| `google-api-python-client` | ~2.152 | Google Sheets API |
| `python-dotenv` | ~1.0 | Load environment variables |
| `pytest-cov` | ~6.0 | Test coverage |

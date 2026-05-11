import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.3"
}


def fetching_content(url):
    """Mengambil konten HTML dari URL yang diberikan"""
    session = requests.Session()
    try:
        response = session.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f'Terjadi kesalahan ketika melakukan requests terhadap {url}: {e}')
        return None


def extract_fashion_data(article):
    """Mengambil data fashion berupa title, price, rating, colors, size, dan gender dari html"""
    try:
        product_details = article.find('div', class_='product-details')
        if not product_details:
            return None

        title_tag = product_details.find('h3')
        price_tag = product_details.find('span', class_='price')
        tag_p = product_details.find_all('p')

        title = title_tag.text.strip() if title_tag else None
        price = price_tag.text.strip() if price_tag else None
        rating = tag_p[0].text.strip() if len(tag_p) > 0 else None
        colors = tag_p[1].text.strip() if len(tag_p) > 1 else None
        size   = tag_p[2].text.strip() if len(tag_p) > 2 else None
        gender = tag_p[3].text.strip() if len(tag_p) > 3 else None
        timestamp = datetime.now().isoformat()

        fashions = {
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Colors": colors,
            "Size": size,
            "Gender": gender,
            "Timestamp": timestamp
        }
        return fashions
    except Exception as e:
        print(f'Terjadi kesalahan ketika mengambil data: {e}')
        return None


def scrape_fashion(base_url, start_page=1, delay=2):
    """Fungsi utama untuk mengambil keseluruhan data, mulai dari requests hingga menyimpan dalam variabel data"""
    data = []
    page_number = start_page

    try:
        while True:
            if page_number == 1:
                url = base_url
            else:
                url = f'{base_url}page{page_number}'

            print(f'Scraping halaman : {url}')

            try:
                content = fetching_content(url)
                if content:
                    soup = BeautifulSoup(content, 'html.parser')
                    product_element = soup.find_all(
                        'div', class_='collection-card')
                    for product in product_element:
                        fashion = extract_fashion_data(product)
                        if fashion is not None:
                            data.append(fashion)

                    next_btn = soup.find('li', class_='page-item next')
                    if next_btn:
                        page_number += 1
                        time.sleep(delay)
                    else:
                        print('Halaman Terakhir. Scraping selesai')
                        break
                else:
                    print(f'Konten tidak ditemukan di halaman {page_number}. Berhenti')
                    break
            except Exception as page_error:
                print(f'Error saat proses halaman {page_number}: {page_error}')
                break

    except Exception as e:
        print(f'Terjadi error pada proses : {e}')

    return data

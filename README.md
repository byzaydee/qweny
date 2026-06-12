# Local Business Scraper Tool

Tool untuk scraping informasi bisnis lokal dari berbagai sumber seperti Google Maps, Yelp, dan direktori bisnis lainnya.

## Fitur

- Scraping nama bisnis, alamat, nomor telepon, rating, dan review
- Support multiple sources (Google Maps, Yelp, dll)
- Export data ke CSV, JSON, atau Excel
- Headless browser support untuk JavaScript-heavy sites
- Rate limiting untuk menghindari blocking

## Instalasi

```bash
pip install -r requirements.txt
```

## Penggunaan

```bash
# Scraping dari Google Maps
python main.py --source google --query "restoran Jakarta" --limit 50

# Scraping dari Yelp
python main.py --source yelp --query "cafe Bandung" --limit 30

# Export ke Excel
python main.py --source google --query "toko Surabaya" --output data.xlsx
```

## Struktur Project

```
├── main.py              # Entry point
├── scrapers/            # Module scraper untuk setiap source
│   ├── __init__.py
│   ├── base.py          # Base scraper class
│   ├── google_maps.py   # Google Maps scraper
│   └── yelp.py          # Yelp scraper
├── utils/               # Utility functions
│   ├── __init__.py
│   ├── exporter.py      # Data export functions
│   └── helpers.py       # Helper functions
├── config.py            # Configuration settings
└── requirements.txt     # Dependencies
```

## Contoh Output

Data yang di-scrape meliputi:
- Nama Bisnis
- Alamat Lengkap
- Nomor Telepon
- Rating
- Jumlah Review
- Kategori Bisnis
- Jam Operasional
- Website
- Koordinat GPS

## Catatan Penting

⚠️ **Disclaimer**: Pastikan untuk mematuhi:
- Terms of Service dari website yang di-scrape
- Robots.txt rules
- Rate limiting yang wajar
- Peraturan privasi data setempat

Gunakan tool ini secara bertanggung jawab.
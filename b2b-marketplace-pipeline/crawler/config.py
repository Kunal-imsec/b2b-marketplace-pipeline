"""
Configuration file for B2B marketplace scrapers.
Contains all scraping parameters, target categories, and settings.
"""

import os

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')

# Scraping settings
SCRAPING_CONFIG = {
    'request_delay': (2, 5),  # Random delay between requests (min, max) in seconds
    'timeout': 10,  # Request timeout in seconds
    'max_retries': 3,  # Maximum number of retry attempts
    'retry_delay': 5,  # Delay between retries in seconds
    'max_products_per_category': 50,  # Limit products per category for demo
}

# IndiaMART configuration
INDIAMART_CONFIG = {
    'base_url': 'https://www.indiamart.com',
    'categories': {
        'industrial_machinery': {
            'name': 'Industrial Machinery',
            'search_terms': ['industrial machinery', 'manufacturing equipment', 'cnc machine'],
            'url_pattern': '/impcat/industrial-machinery.html'
        },
        'electronics_components': {
            'name': 'Electronics Components',
            'search_terms': ['electronic components', 'semiconductors', 'circuit boards'],
            'url_pattern': '/impcat/electronic-components.html'
        },
        'textiles': {
            'name': 'Textiles & Garments',
            'search_terms': ['textile fabric', 'cotton fabric', 'garments'],
            'url_pattern': '/impcat/textile-fabric.html'
        }
    }
}

# Data schema - expected fields for scraped products
PRODUCT_SCHEMA = [
    'product_name',
    'category',
    'price',
    'price_unit',
    'supplier_name',
    'supplier_location',
    'city',
    'state',
    'country',
    'moq',
    'moq_unit',
    'rating',
    'review_count',
    'product_url',
    'scraped_at'
]

# Output settings
OUTPUT_CONFIG = {
    'csv_filename': 'indiamart_products.csv',
    'json_filename': 'indiamart_products.json',
    'encoding': 'utf-8'
}

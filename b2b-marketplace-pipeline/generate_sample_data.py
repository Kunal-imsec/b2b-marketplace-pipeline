"""
Sample data generator for testing the EDA pipeline.
Generates realistic sample data when live scraping is not available.
"""

import os
import json
import csv
import random
from datetime import datetime

from crawler.config import PRODUCT_SCHEMA, RAW_DATA_DIR


# Sample data templates
CATEGORIES = {
    'Industrial Machinery': {
        'products': ['CNC Machine', 'Lathe Machine', 'Milling Machine', 'Drilling Machine', 'Grinding Machine'],
        'price_range': (50000, 500000),
        'moq_range': (1, 10)
    },
    'Electronics Components': {
        'products': ['PCB Board', 'Semiconductor', 'Resistor', 'Capacitor', 'Microcontroller'],
        'price_range': (100, 10000),
        'moq_range': (100, 10000)
    },
    'Textiles & Garments': {
        'products': ['Cotton Fabric', 'Silk Fabric', 'T-Shirt', 'Jeans', 'Dress Material'],
        'price_range': (200, 5000),
        'moq_range': (50, 1000)
    }
}

CITIES = [
    ('Mumbai', 'Maharashtra'),
    ('Delhi', 'Delhi'),
    ('Bangalore', 'Karnataka'),
    ('Chennai', 'Tamil Nadu'),
    ('Kolkata', 'West Bengal'),
    ('Pune', 'Maharashtra'),
    ('Ahmedabad', 'Gujarat'),
    ('Hyderabad', 'Telangana'),
    ('Surat', 'Gujarat'),
    ('Jaipur', 'Rajasthan')
]

COMPANY_PREFIXES = ['ABC', 'XYZ', 'Global', 'Prime', 'Elite', 'Supreme', 'Royal', 'Metro']
COMPANY_SUFFIXES = ['Industries', 'Enterprises', 'Corporation', 'Traders', 'Manufacturers', 'Exports']


def generate_sample_data(num_products=150):
    """
    Generate sample product data for testing.
    
    Args:
        num_products (int): Number of products to generate
        
    Returns:
        list: List of product dictionaries
    """
    products = []
    
    for i in range(num_products):
        # Select random category
        category = random.choice(list(CATEGORIES.keys()))
        cat_config = CATEGORIES[category]
        
        # Generate product name
        base_product = random.choice(cat_config['products'])
        adjectives = ['High Quality', 'Premium', 'Industrial', 'Commercial', 'Heavy Duty', 'Professional']
        product_name = f"{random.choice(adjectives)} {base_product}"
        
        # Generate price
        price = round(random.uniform(*cat_config['price_range']), 2)
        price_units = ['Piece', 'Unit', 'Set', 'Kg', 'Meter']
        price_unit = random.choice(price_units)
        
        # Generate supplier info
        company_name = f"{random.choice(COMPANY_PREFIXES)} {random.choice(COMPANY_SUFFIXES)}"
        city, state = random.choice(CITIES)
        
        # Generate MOQ
        moq = random.randint(*cat_config['moq_range'])
        moq_units = ['Pieces', 'Units', 'Sets', 'Kg', 'Meters']
        moq_unit = random.choice(moq_units)
        
        # Generate rating and reviews (with some missing values)
        rating = round(random.uniform(3.5, 5.0), 1) if random.random() > 0.2 else None
        review_count = random.randint(10, 500) if rating else None
        
        # Create product dictionary
        product = {
            'product_name': product_name,
            'category': category,
            'price': price if random.random() > 0.1 else None,  # 10% missing
            'price_unit': price_unit if price else None,
            'supplier_name': company_name,
            'supplier_location': f"{city}, {state}",
            'city': city,
            'state': state,
            'country': 'India',
            'moq': moq if random.random() > 0.15 else None,  # 15% missing
            'moq_unit': moq_unit if moq else None,
            'rating': rating,
            'review_count': review_count,
            'product_url': f"https://www.indiamart.com/proddetail/sample-{i+1}.html",
            'scraped_at': datetime.now().isoformat()
        }
        
        products.append(product)
    
    return products


def save_sample_data():
    """Generate and save sample data to CSV and JSON."""
    print("Generating sample data...")
    
    # Generate data
    products = generate_sample_data(150)
    
    # Ensure output directory exists
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    
    # Generate filenames with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_filename = os.path.join(RAW_DATA_DIR, f"indiamart_products_{timestamp}.csv")
    json_filename = os.path.join(RAW_DATA_DIR, f"indiamart_products_{timestamp}.json")
    
    # Save to CSV
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=PRODUCT_SCHEMA)
        writer.writeheader()
        writer.writerows(products)
    
    print(f"✓ CSV saved to: {csv_filename}")
    
    # Save to JSON
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
    
    print(f"✓ JSON saved to: {json_filename}")
    print(f"\nGenerated {len(products)} sample products")
    
    return csv_filename, json_filename


if __name__ == '__main__':
    save_sample_data()

"""
Utility functions for web scraping.
Includes user-agent rotation, rate limiting, data validation, and file I/O.
"""

import time
import random
import logging
import json
import csv
import re
from functools import wraps
from datetime import datetime
from fake_useragent import UserAgent

# Initialize user agent generator
ua = UserAgent()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)

def get_logger(name):
    """Get a logger instance with the specified name."""
    return logging.getLogger(name)

def get_random_user_agent():
    """
    Get a random user agent string.
    
    Returns:
        str: Random user agent string
    """
    try:
        return ua.random
    except:
        # Fallback user agents if fake_useragent fails
        fallback_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        return random.choice(fallback_agents)

def rate_limit(min_delay=2, max_delay=5):
    """
    Decorator to add rate limiting to functions.
    
    Args:
        min_delay (int): Minimum delay in seconds
        max_delay (int): Maximum delay in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = random.uniform(min_delay, max_delay)
            time.sleep(delay)
            return func(*args, **kwargs)
        return wrapper
    return decorator

def retry_on_failure(max_retries=3, delay=5):
    """
    Decorator to retry a function on failure.
    
    Args:
        max_retries (int): Maximum number of retry attempts
        delay (int): Delay between retries in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_logger(func.__name__)
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(delay)
                    else:
                        logger.error(f"All {max_retries} attempts failed")
                        raise
        return wrapper
    return decorator

def clean_text(text):
    """
    Clean and normalize text data.
    
    Args:
        text (str): Input text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ''
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Strip leading/trailing whitespace
    text = text.strip()
    # Remove special characters that might cause CSV issues
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    
    return text

def extract_price(price_text):
    """
    Extract numeric price from text.
    
    Args:
        price_text (str): Price text (e.g., "₹ 1,50,000 / Piece")
        
    Returns:
        tuple: (price, unit) or (None, None)
    """
    if not price_text:
        return None, None
    
    # Remove currency symbols and commas
    cleaned = re.sub(r'[₹$,]', '', price_text)
    
    # Extract number
    price_match = re.search(r'(\d+(?:\.\d+)?)', cleaned)
    price = float(price_match.group(1)) if price_match else None
    
    # Extract unit (per piece, per kg, etc.)
    unit_match = re.search(r'/\s*(\w+)', price_text)
    unit = unit_match.group(1) if unit_match else None
    
    return price, unit

def extract_moq(moq_text):
    """
    Extract minimum order quantity from text.
    
    Args:
        moq_text (str): MOQ text (e.g., "100 Pieces")
        
    Returns:
        tuple: (quantity, unit) or (None, None)
    """
    if not moq_text:
        return None, None
    
    # Extract number
    qty_match = re.search(r'(\d+)', moq_text)
    quantity = int(qty_match.group(1)) if qty_match else None
    
    # Extract unit
    unit_match = re.search(r'(\w+)$', moq_text.strip())
    unit = unit_match.group(1) if unit_match else None
    
    return quantity, unit

def save_to_csv(data, filename, fieldnames):
    """
    Save data to CSV file.
    
    Args:
        data (list): List of dictionaries
        filename (str): Output filename
        fieldnames (list): List of field names
    """
    logger = get_logger('save_to_csv')
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"Saved {len(data)} records to {filename}")
    except Exception as e:
        logger.error(f"Error saving to CSV: {str(e)}")
        raise

def save_to_json(data, filename):
    """
    Save data to JSON file.
    
    Args:
        data (list): List of dictionaries
        filename (str): Output filename
    """
    logger = get_logger('save_to_json')
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(data)} records to {filename}")
    except Exception as e:
        logger.error(f"Error saving to JSON: {str(e)}")
        raise

def get_timestamp():
    """
    Get current timestamp in ISO format.
    
    Returns:
        str: Current timestamp
    """
    return datetime.now().isoformat()

def validate_product_data(product):
    """
    Validate product data before saving.
    
    Args:
        product (dict): Product data
        
    Returns:
        bool: True if valid, False otherwise
    """
    # At minimum, product should have a name and URL
    required_fields = ['product_name', 'product_url']
    return all(product.get(field) for field in required_fields)

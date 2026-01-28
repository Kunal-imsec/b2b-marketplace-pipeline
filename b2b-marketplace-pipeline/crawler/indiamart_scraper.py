"""
IndiaMART-specific web scraper implementation.
Scrapes product data from IndiaMART B2B marketplace.
"""

import os
from datetime import datetime
from urllib.parse import urljoin

from .base_scraper import BaseScraper
from .config import (
    INDIAMART_CONFIG,
    PRODUCT_SCHEMA,
    OUTPUT_CONFIG,
    RAW_DATA_DIR,
    SCRAPING_CONFIG
)
from .utils import (
    clean_text,
    extract_price,
    extract_moq,
    save_to_csv,
    save_to_json,
    get_timestamp,
    validate_product_data
)


class IndiaMARTScraper(BaseScraper):
    """
    Scraper for IndiaMART B2B marketplace.
    Extracts product information including name, price, supplier details, etc.
    """
    
    def __init__(self):
        """Initialize the IndiaMART scraper."""
        super().__init__(name='IndiaMARTScraper')
        self.base_url = INDIAMART_CONFIG['base_url']
        self.categories = INDIAMART_CONFIG['categories']
        self.max_products = SCRAPING_CONFIG['max_products_per_category']
    
    def scrape_category(self, category_name, category_config):
        """
        Scrape products from a specific category.
        
        Args:
            category_name (str): Category identifier
            category_config (dict): Category configuration
            
        Returns:
            list: List of product dictionaries
        """
        products = []
        category_display_name = category_config['name']
        search_terms = category_config['search_terms']
        
        self.logger.info(f"Scraping category: {category_display_name}")
        
        # For demo purposes, we'll scrape search results for each search term
        for search_term in search_terms[:1]:  # Limit to first search term for demo
            try:
                # Construct search URL
                search_url = f"{self.base_url}/search.mp?ss={search_term.replace(' ', '+')}"
                
                # Fetch search results page
                soup = self.fetch_page(search_url)
                
                # Find product listings
                product_elements = self.safe_find_all(soup, 'div.lst')
                
                if not product_elements:
                    # Try alternative selectors
                    product_elements = self.safe_find_all(soup, 'div[class*="product"]')
                
                self.logger.info(f"Found {len(product_elements)} product elements for '{search_term}'")
                
                # Parse each product
                for idx, product_elem in enumerate(product_elements[:self.max_products]):
                    try:
                        product_data = self.parse_product(product_elem, category_display_name)
                        
                        if product_data and validate_product_data(product_data):
                            products.append(product_data)
                            self.logger.debug(f"Parsed product {idx + 1}: {product_data.get('product_name', 'Unknown')}")
                        
                    except Exception as e:
                        self.logger.warning(f"Error parsing product {idx + 1}: {str(e)}")
                        continue
                
            except Exception as e:
                self.logger.error(f"Error scraping search term '{search_term}': {str(e)}")
                continue
        
        return products
    
    def parse_product(self, product_element, category):
        """
        Parse a single product element from IndiaMART.
        
        Args:
            product_element: BeautifulSoup element containing product data
            category (str): Product category
            
        Returns:
            dict: Product data dictionary
        """
        product = {field: None for field in PRODUCT_SCHEMA}
        
        try:
            # Product name
            name_elem = product_element.select_one('a.tit, h2.tit, span.tit, div.tit')
            if name_elem:
                product['product_name'] = clean_text(name_elem.get_text())
            
            # Product URL
            link_elem = product_element.select_one('a[href]')
            if link_elem:
                href = link_elem.get('href', '')
                if href.startswith('http'):
                    product['product_url'] = href
                else:
                    product['product_url'] = urljoin(self.base_url, href)
            
            # Category
            product['category'] = category
            
            # Price
            price_elem = product_element.select_one('span.prc, div.prc, span[class*="price"]')
            if price_elem:
                price_text = clean_text(price_elem.get_text())
                price, price_unit = extract_price(price_text)
                product['price'] = price
                product['price_unit'] = price_unit
            
            # Supplier name
            supplier_elem = product_element.select_one('span.cN, div.cN, a.cN, span[class*="company"]')
            if supplier_elem:
                product['supplier_name'] = clean_text(supplier_elem.get_text())
            
            # Location
            location_elem = product_element.select_one('span.ct, div.ct, span[class*="location"], span[class*="city"]')
            if location_elem:
                location_text = clean_text(location_elem.get_text())
                product['supplier_location'] = location_text
                
                # Try to parse city, state
                location_parts = [part.strip() for part in location_text.split(',')]
                if len(location_parts) >= 1:
                    product['city'] = location_parts[0]
                if len(location_parts) >= 2:
                    product['state'] = location_parts[1]
                
                # Default country for IndiaMART
                product['country'] = 'India'
            
            # MOQ (Minimum Order Quantity)
            moq_elem = product_element.select_one('span.moq, div.moq, span[class*="minimum"]')
            if moq_elem:
                moq_text = clean_text(moq_elem.get_text())
                moq, moq_unit = extract_moq(moq_text)
                product['moq'] = moq
                product['moq_unit'] = moq_unit
            
            # Rating
            rating_elem = product_element.select_one('span.rating, div.rating, span[class*="star"]')
            if rating_elem:
                rating_text = clean_text(rating_elem.get_text())
                # Extract numeric rating
                import re
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    product['rating'] = float(rating_match.group(1))
            
            # Review count
            review_elem = product_element.select_one('span.reviews, span[class*="review"]')
            if review_elem:
                review_text = clean_text(review_elem.get_text())
                import re
                review_match = re.search(r'(\d+)', review_text)
                if review_match:
                    product['review_count'] = int(review_match.group(1))
            
            # Timestamp
            product['scraped_at'] = get_timestamp()
            
        except Exception as e:
            self.logger.error(f"Error parsing product details: {str(e)}")
            raise
        
        return product
    
    def save_data(self, output_dir=None):
        """
        Save scraped data to CSV and JSON files.
        
        Args:
            output_dir (str, optional): Output directory path
        """
        if output_dir is None:
            output_dir = RAW_DATA_DIR
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        if not self.products:
            self.logger.warning("No products to save")
            return
        
        # Generate filenames with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_filename = os.path.join(output_dir, f"indiamart_products_{timestamp}.csv")
        json_filename = os.path.join(output_dir, f"indiamart_products_{timestamp}.json")
        
        # Save to CSV
        save_to_csv(self.products, csv_filename, PRODUCT_SCHEMA)
        
        # Save to JSON
        save_to_json(self.products, json_filename)
        
        self.logger.info(f"Data saved successfully. Total products: {len(self.products)}")
        
        return csv_filename, json_filename


def main():
    """
    Main function to run the IndiaMART scraper.
    """
    print("=" * 80)
    print("IndiaMART B2B Marketplace Scraper")
    print("=" * 80)
    print()
    
    # Initialize scraper
    scraper = IndiaMARTScraper()
    
    try:
        # Scrape all categories
        print(f"Starting to scrape {len(scraper.categories)} categories...")
        print()
        
        products = scraper.scrape_all_categories(scraper.categories)
        
        print()
        print(f"Scraping completed! Total products collected: {len(products)}")
        print()
        
        # Save data
        if products:
            print("Saving data to CSV and JSON...")
            csv_file, json_file = scraper.save_data()
            print(f"✓ CSV saved to: {csv_file}")
            print(f"✓ JSON saved to: {json_file}")
        else:
            print("⚠ No products were scraped. Please check the logs for errors.")
        
    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user.")
    except Exception as e:
        print(f"\n✗ Error during scraping: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        scraper.close()
        print("\nScraper closed.")
    
    print()
    print("=" * 80)


if __name__ == '__main__':
    main()

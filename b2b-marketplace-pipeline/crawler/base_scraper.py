"""
Base scraper class with common functionality for all scrapers.
Implements rate limiting, retry logic, session management, and error handling.
"""

import requests
from abc import ABC, abstractmethod
from bs4 import BeautifulSoup
import time
import random

from .utils import (
    get_random_user_agent,
    get_logger,
    retry_on_failure,
    rate_limit,
    get_timestamp
)
from .config import SCRAPING_CONFIG


class BaseScraper(ABC):
    """
    Abstract base class for all web scrapers.
    Provides common functionality and enforces implementation of key methods.
    """
    
    def __init__(self, name='BaseScraper'):
        """
        Initialize the base scraper.
        
        Args:
            name (str): Name of the scraper for logging
        """
        self.name = name
        self.logger = get_logger(name)
        self.session = self._create_session()
        self.products = []
        
        # Load configuration
        self.config = SCRAPING_CONFIG
        self.request_delay = self.config['request_delay']
        self.timeout = self.config['timeout']
        self.max_retries = self.config['max_retries']
        
        self.logger.info(f"{self.name} initialized")
    
    def _create_session(self):
        """
        Create and configure a requests session.
        
        Returns:
            requests.Session: Configured session object
        """
        session = requests.Session()
        session.headers.update({
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        return session
    
    def _rotate_user_agent(self):
        """Rotate the user agent for the session."""
        self.session.headers['User-Agent'] = get_random_user_agent()
    
    @retry_on_failure(max_retries=3, delay=5)
    def fetch_page(self, url):
        """
        Fetch a web page with retry logic and rate limiting.
        
        Args:
            url (str): URL to fetch
            
        Returns:
            BeautifulSoup: Parsed HTML content
            
        Raises:
            requests.RequestException: If request fails after all retries
        """
        # Apply rate limiting
        delay = random.uniform(*self.request_delay)
        time.sleep(delay)
        
        # Rotate user agent periodically
        if random.random() < 0.3:  # 30% chance to rotate
            self._rotate_user_agent()
        
        self.logger.info(f"Fetching: {url}")
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(response.content, 'lxml')
            return soup
            
        except requests.Timeout:
            self.logger.error(f"Timeout while fetching {url}")
            raise
        except requests.RequestException as e:
            self.logger.error(f"Request failed for {url}: {str(e)}")
            raise
    
    def safe_find(self, element, selector, attribute=None, default=''):
        """
        Safely find an element and extract text or attribute.
        
        Args:
            element: BeautifulSoup element to search within
            selector (str): CSS selector
            attribute (str, optional): Attribute to extract
            default: Default value if element not found
            
        Returns:
            str: Extracted text or attribute value
        """
        try:
            found = element.select_one(selector)
            if found:
                if attribute:
                    return found.get(attribute, default)
                return found.get_text(strip=True)
            return default
        except Exception as e:
            self.logger.debug(f"Error in safe_find: {str(e)}")
            return default
    
    def safe_find_all(self, element, selector):
        """
        Safely find all elements matching a selector.
        
        Args:
            element: BeautifulSoup element to search within
            selector (str): CSS selector
            
        Returns:
            list: List of found elements (empty list if none found)
        """
        try:
            return element.select(selector)
        except Exception as e:
            self.logger.debug(f"Error in safe_find_all: {str(e)}")
            return []
    
    @abstractmethod
    def scrape_category(self, category_name, category_config):
        """
        Scrape products from a specific category.
        Must be implemented by subclasses.
        
        Args:
            category_name (str): Name of the category
            category_config (dict): Category configuration
            
        Returns:
            list: List of product dictionaries
        """
        pass
    
    @abstractmethod
    def parse_product(self, product_element, category):
        """
        Parse a single product element.
        Must be implemented by subclasses.
        
        Args:
            product_element: BeautifulSoup element containing product data
            category (str): Product category
            
        Returns:
            dict: Product data dictionary
        """
        pass
    
    def scrape_all_categories(self, categories):
        """
        Scrape all configured categories.
        
        Args:
            categories (dict): Dictionary of category configurations
            
        Returns:
            list: List of all scraped products
        """
        all_products = []
        
        for category_key, category_config in categories.items():
            self.logger.info(f"Starting to scrape category: {category_config['name']}")
            
            try:
                products = self.scrape_category(category_key, category_config)
                all_products.extend(products)
                self.logger.info(f"Scraped {len(products)} products from {category_config['name']}")
            except Exception as e:
                self.logger.error(f"Error scraping category {category_config['name']}: {str(e)}")
                continue
        
        self.products = all_products
        return all_products
    
    def get_products(self):
        """
        Get all scraped products.
        
        Returns:
            list: List of product dictionaries
        """
        return self.products
    
    def close(self):
        """Close the session and cleanup resources."""
        self.session.close()
        self.logger.info(f"{self.name} closed")

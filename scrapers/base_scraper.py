"""Base scraper class for all e-commerce scrapers."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import requests
import time
from bs4 import BeautifulSoup
from config import Config


class BaseScraper(ABC):
    """Abstract base class for all scrapers."""
    
    def __init__(self):
        """Initialize the scraper."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': Config.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        self.timeout = Config.REQUEST_TIMEOUT
        self.delay = Config.DELAY_BETWEEN_REQUESTS
    
    def _get_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch and parse a web page.
        
        Args:
            url: The URL to fetch
            
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            time.sleep(self.delay)  # Rate limiting
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except Exception as e:
            print(f"Error fetching {url}: {str(e)}")
            return None
    
    def _clean_price(self, price_text: str) -> Optional[float]:
        """
        Clean and convert price text to float.
        
        Args:
            price_text: Raw price text
            
        Returns:
            Price as float or None if conversion failed
        """
        if not price_text:
            return None
        
        try:
            # Remove currency symbols and commas
            cleaned = price_text.replace('₹', '').replace(',', '').replace('Rs', '').strip()
            # Extract first number found
            import re
            match = re.search(r'\d+\.?\d*', cleaned)
            if match:
                return float(match.group())
            return None
        except Exception:
            return None
    
    def _create_product_dict(
        self,
        name: str,
        price: Optional[float],
        original_price: Optional[float],
        image_url: str,
        product_url: str,
        rating: Optional[float] = None,
        reviews_count: Optional[int] = None,
        availability: str = "Unknown",
        specifications: Optional[Dict[str, str]] = None,
        site_name: str = ""
    ) -> Dict:
        """
        Create standardized product dictionary.
        
        Args:
            name: Product name
            price: Current price
            original_price: Original price (if discounted)
            image_url: Product image URL
            product_url: Product page URL
            rating: Product rating
            reviews_count: Number of reviews
            availability: Availability status
            specifications: Key specifications
            site_name: Name of the e-commerce site
            
        Returns:
            Standardized product dictionary
        """
        discount_percent = None
        if price and original_price and original_price > price:
            discount_percent = int(((original_price - price) / original_price) * 100)
        
        return {
            'name': name,
            'price': price,
            'original_price': original_price,
            'discount_percent': discount_percent,
            'image_url': image_url,
            'product_url': product_url,
            'rating': rating,
            'reviews_count': reviews_count,
            'availability': availability,
            'specifications': specifications or {},
            'site_name': site_name
        }
    
    @abstractmethod
    def extract_product_info(self, url: str) -> Optional[Dict]:
        """
        Extract product information from a product page URL.
        
        Args:
            url: Product page URL
            
        Returns:
            Product information dictionary or None if failed
        """
        pass
    
    @abstractmethod
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search for products by query.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of product dictionaries
        """
        pass
    
    @abstractmethod
    def get_site_name(self) -> str:
        """
        Get the name of the e-commerce site.
        
        Returns:
            Site name
        """
        pass

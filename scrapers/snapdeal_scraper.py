"""Snapdeal scraper implementation."""

from typing import Dict, List, Optional
from scrapers.base_scraper import BaseScraper
import re


class SnapdealScraper(BaseScraper):
    """Scraper for Snapdeal."""
    
    def __init__(self):
        """Initialize Snapdeal scraper."""
        super().__init__()
        self.base_url = "https://www.snapdeal.com"
        self.search_url = "https://www.snapdeal.com/search"
    
    def get_site_name(self) -> str:
        """Get site name."""
        return "Snapdeal"
    
    def extract_product_info(self, url: str) -> Optional[Dict]:
        """
        Extract product information from Snapdeal product page.
        
        Args:
            url: Snapdeal product URL
            
        Returns:
            Product information dictionary or None if failed
        """
        soup = self._get_page(url)
        if not soup:
            return None
        
        try:
            # Product name
            name_elem = soup.find('h1', {'class': 'pdp-e-i-head'})
            if not name_elem:
                name_elem = soup.find('h1', {'itemprop': 'name'})
            name = name_elem.get_text(strip=True) if name_elem else "Unknown Product"
            
            # Price
            price = None
            price_elem = soup.find('span', {'class': 'payBlkBig'})
            if not price_elem:
                price_elem = soup.find('span', {'itemprop': 'price'})
            if price_elem:
                price = self._clean_price(price_elem.get_text())
            
            # Original price
            original_price = None
            original_elem = soup.find('span', {'class': 'lfloat prodPrice'})
            if not original_elem:
                original_elem = soup.find('span', {'class': 'strikee'})
            if original_elem:
                original_price = self._clean_price(original_elem.get_text())
            
            # Image
            image_url = ""
            img_elem = soup.find('img', {'itemprop': 'image'})
            if not img_elem:
                img_elem = soup.find('img', {'class': 'cloudzoom'})
            if img_elem and img_elem.get('src'):
                image_url = img_elem['src']
            
            # Rating
            rating = None
            rating_elem = soup.find('span', {'itemprop': 'ratingValue'})
            if rating_elem:
                rating_text = rating_elem.get_text()
                match = re.search(r'(\d+\.?\d*)', rating_text)
                if match:
                    rating = float(match.group(1))
            
            # Reviews count
            reviews_count = None
            reviews_elem = soup.find('span', {'itemprop': 'reviewCount'})
            if reviews_elem:
                reviews_text = reviews_elem.get_text()
                match = re.search(r'(\d+(?:,\d+)*)', reviews_text)
                if match:
                    reviews_count = int(match.group(1).replace(',', ''))
            
            # Availability
            availability = "In Stock"
            avail_elem = soup.find('span', {'class': 'availStatus'})
            if avail_elem:
                availability = avail_elem.get_text(strip=True)
            
            # Specifications
            specifications = {}
            spec_section = soup.find('div', {'class': 'spec-list'})
            if spec_section:
                spec_items = spec_section.find_all('div', {'class': 'spec-item'})
                for item in spec_items[:5]:
                    key_elem = item.find('div', {'class': 'spec-key'})
                    value_elem = item.find('div', {'class': 'spec-value'})
                    if key_elem and value_elem:
                        specifications[key_elem.get_text(strip=True)] = value_elem.get_text(strip=True)
            
            return self._create_product_dict(
                name=name,
                price=price,
                original_price=original_price,
                image_url=image_url,
                product_url=url,
                rating=rating,
                reviews_count=reviews_count,
                availability=availability,
                specifications=specifications,
                site_name=self.get_site_name()
            )
        
        except Exception as e:
            print(f"Error extracting Snapdeal product info: {str(e)}")
            return None
    
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search for products on Snapdeal.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of product dictionaries
        """
        try:
            params = {'keyword': query}
            soup = self._get_page(self.search_url + '?' + '&'.join([f"{k}={v}" for k, v in params.items()]))
            if not soup:
                return []
            
            products = []
            # Find product cards
            items = soup.find_all('div', {'class': 'product-tuple-listing'}, limit=max_results)
            if not items:
                items = soup.find_all('div', {'class': 'col-xs-6'}, limit=max_results)
            
            for item in items:
                try:
                    # Product name
                    name_elem = item.find('p', {'class': 'product-title'})
                    if not name_elem:
                        name_elem = item.find('a', {'class': 'dp-widget-link'})
                    if not name_elem:
                        continue
                    name = name_elem.get_text(strip=True)
                    
                    # Product URL
                    link_elem = item.find('a', {'class': 'dp-widget-link'})
                    if not link_elem:
                        link_elem = item.find('a')
                    if not link_elem or not link_elem.get('href'):
                        continue
                    product_url = link_elem['href']
                    if not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    # Price
                    price = None
                    price_elem = item.find('span', {'class': 'product-price'})
                    if not price_elem:
                        price_elem = item.find('span', {'class': 'lfloat product-price'})
                    if price_elem:
                        price = self._clean_price(price_elem.get_text())
                    
                    # Image
                    image_url = ""
                    img_elem = item.find('img', {'class': 'product-image'})
                    if not img_elem:
                        img_elem = item.find('img')
                    if img_elem and img_elem.get('src'):
                        image_url = img_elem['src']
                    
                    # Rating
                    rating = None
                    rating_elem = item.find('div', {'class': 'filled-stars'})
                    if rating_elem and rating_elem.get('style'):
                        style = rating_elem['style']
                        match = re.search(r'width:\s*(\d+)%', style)
                        if match:
                            rating = float(match.group(1)) / 20  # Convert percentage to 5-star scale
                    
                    products.append(self._create_product_dict(
                        name=name,
                        price=price,
                        original_price=None,
                        image_url=image_url,
                        product_url=product_url,
                        rating=rating,
                        site_name=self.get_site_name()
                    ))
                
                except Exception as e:
                    print(f"Error parsing Snapdeal search result: {str(e)}")
                    continue
            
            return products
        
        except Exception as e:
            print(f"Error searching Snapdeal: {str(e)}")
            return []

"""Flipkart scraper implementation."""

from typing import Dict, List, Optional
from scrapers.base_scraper import BaseScraper
import re


class FlipkartScraper(BaseScraper):
    """Scraper for Flipkart."""
    
    def __init__(self):
        """Initialize Flipkart scraper."""
        super().__init__()
        self.base_url = "https://www.flipkart.com"
        self.search_url = "https://www.flipkart.com/search"
    
    def get_site_name(self) -> str:
        """Get site name."""
        return "Flipkart"
    
    def extract_product_info(self, url: str) -> Optional[Dict]:
        """
        Extract product information from Flipkart product page.
        
        Args:
            url: Flipkart product URL
            
        Returns:
            Product information dictionary or None if failed
        """
        soup = self._get_page(url)
        if not soup:
            return None
        
        try:
            # Product name
            name_elem = soup.find('span', {'class': 'B_NuCI'})
            if not name_elem:
                name_elem = soup.find('h1', {'class': 'yhB1nd'})
            name = name_elem.get_text(strip=True) if name_elem else "Unknown Product"
            
            # Price
            price = None
            price_elem = soup.find('div', {'class': '_30jeq3 _16Jk6d'})
            if not price_elem:
                price_elem = soup.find('div', {'class': '_30jeq3'})
            if price_elem:
                price = self._clean_price(price_elem.get_text())
            
            # Original price
            original_price = None
            original_elem = soup.find('div', {'class': '_3I9_wc _2p6lqe'})
            if not original_elem:
                original_elem = soup.find('div', {'class': '_3I9_wc'})
            if original_elem:
                original_price = self._clean_price(original_elem.get_text())
            
            # Image
            image_url = ""
            img_elem = soup.find('img', {'class': '_396cs4 _2amPTt _3qGmMb'})
            if not img_elem:
                img_elem = soup.find('img', {'class': '_396cs4'})
            if img_elem and img_elem.get('src'):
                image_url = img_elem['src']
            
            # Rating
            rating = None
            rating_elem = soup.find('div', {'class': '_3LWZlK'})
            if rating_elem:
                rating_text = rating_elem.get_text()
                match = re.search(r'(\d+\.?\d*)', rating_text)
                if match:
                    rating = float(match.group(1))
            
            # Reviews count
            reviews_count = None
            reviews_elem = soup.find('span', {'class': '_2_R_DZ'})
            if reviews_elem:
                reviews_text = reviews_elem.get_text()
                match = re.search(r'(\d+(?:,\d+)*)', reviews_text)
                if match:
                    reviews_count = int(match.group(1).replace(',', ''))
            
            # Availability
            availability = "In Stock"
            
            # Specifications
            specifications = {}
            spec_table = soup.find('table', {'class': '_14cfVK'})
            if spec_table:
                rows = spec_table.find_all('tr')
                for row in rows[:5]:
                    cols = row.find_all(['th', 'td'])
                    if len(cols) >= 2:
                        key = cols[0].get_text(strip=True)
                        value = cols[1].get_text(strip=True)
                        specifications[key] = value
            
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
            print(f"Error extracting Flipkart product info: {str(e)}")
            return None
    
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search for products on Flipkart.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of product dictionaries
        """
        try:
            params = {'q': query}
            soup = self._get_page(self.search_url + '?' + '&'.join([f"{k}={v}" for k, v in params.items()]))
            if not soup:
                return []
            
            products = []
            # Find product cards
            items = soup.find_all('div', {'class': '_1AtVbE'}, limit=max_results)
            if not items:
                items = soup.find_all('div', {'class': '_2kHMtA'}, limit=max_results)
            
            for item in items:
                try:
                    # Product name
                    name_elem = item.find('div', {'class': '_4rR01T'})
                    if not name_elem:
                        name_elem = item.find('a', {'class': 's1Q9rs'})
                    if not name_elem:
                        continue
                    name = name_elem.get_text(strip=True)
                    
                    # Product URL
                    link_elem = item.find('a', {'class': '_1fQZEK'})
                    if not link_elem:
                        link_elem = item.find('a', {'class': 's1Q9rs'})
                    if not link_elem or not link_elem.get('href'):
                        continue
                    product_url = self.base_url + link_elem['href']
                    
                    # Price
                    price = None
                    price_elem = item.find('div', {'class': '_30jeq3'})
                    if price_elem:
                        price = self._clean_price(price_elem.get_text())
                    
                    # Image
                    image_url = ""
                    img_elem = item.find('img', {'class': '_396cs4'})
                    if img_elem and img_elem.get('src'):
                        image_url = img_elem['src']
                    
                    # Rating
                    rating = None
                    rating_elem = item.find('div', {'class': '_3LWZlK'})
                    if rating_elem:
                        rating_text = rating_elem.get_text()
                        match = re.search(r'(\d+\.?\d*)', rating_text)
                        if match:
                            rating = float(match.group(1))
                    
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
                    print(f"Error parsing Flipkart search result: {str(e)}")
                    continue
            
            return products
        
        except Exception as e:
            print(f"Error searching Flipkart: {str(e)}")
            return []

"""Amazon India scraper implementation."""

from typing import Dict, List, Optional
from scrapers.base_scraper import BaseScraper
import re


class AmazonScraper(BaseScraper):
    """Scraper for Amazon India."""
    
    def __init__(self):
        """Initialize Amazon scraper."""
        super().__init__()
        self.base_url = "https://www.amazon.in"
        self.search_url = "https://www.amazon.in/s"
    
    def get_site_name(self) -> str:
        """Get site name."""
        return "Amazon India"
    
    def extract_product_info(self, url: str) -> Optional[Dict]:
        """
        Extract product information from Amazon product page.
        
        Args:
            url: Amazon product URL
            
        Returns:
            Product information dictionary or None if failed
        """
        soup = self._get_page(url)
        if not soup:
            return None
        
        try:
            # Product name
            name_elem = soup.find('span', {'id': 'productTitle'})
            name = name_elem.get_text(strip=True) if name_elem else "Unknown Product"
            
            # Price - try multiple selectors
            price = None
            price_selectors = [
                {'class_': 'a-price-whole'},
                {'class_': 'a-price'},
                {'id': 'priceblock_ourprice'},
                {'id': 'priceblock_dealprice'}
            ]
            
            for selector in price_selectors:
                price_elem = soup.find('span', selector)
                if price_elem:
                    price = self._clean_price(price_elem.get_text())
                    if price:
                        break
            
            # Original price (if discounted)
            original_price = None
            original_elem = soup.find('span', {'class': 'a-price a-text-price'})
            if original_elem:
                original_price = self._clean_price(original_elem.get_text())
            
            # Image
            image_url = ""
            img_elem = soup.find('img', {'id': 'landingImage'})
            if not img_elem:
                img_elem = soup.find('img', {'class': 's-image'})
            if img_elem and img_elem.get('src'):
                image_url = img_elem['src']
            
            # Rating
            rating = None
            rating_elem = soup.find('span', {'class': 'a-icon-alt'})
            if rating_elem:
                rating_text = rating_elem.get_text()
                match = re.search(r'(\d+\.?\d*)', rating_text)
                if match:
                    rating = float(match.group(1))
            
            # Reviews count
            reviews_count = None
            reviews_elem = soup.find('span', {'id': 'acrCustomerReviewText'})
            if reviews_elem:
                reviews_text = reviews_elem.get_text()
                match = re.search(r'(\d+(?:,\d+)*)', reviews_text)
                if match:
                    reviews_count = int(match.group(1).replace(',', ''))
            
            # Availability
            availability = "In Stock"
            avail_elem = soup.find('div', {'id': 'availability'})
            if avail_elem:
                availability = avail_elem.get_text(strip=True)
            
            # Specifications
            specifications = {}
            spec_table = soup.find('table', {'id': 'productDetails_techSpec_section_1'})
            if spec_table:
                rows = spec_table.find_all('tr')
                for row in rows[:5]:  # Limit to 5 specs
                    cols = row.find_all('th') + row.find_all('td')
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
            print(f"Error extracting Amazon product info: {str(e)}")
            return None
    
    def search_product(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search for products on Amazon.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of product dictionaries
        """
        try:
            params = {'k': query}
            soup = self._get_page(self.search_url + '?' + '&'.join([f"{k}={v}" for k, v in params.items()]))
            if not soup:
                return []
            
            products = []
            # Find product cards
            items = soup.find_all('div', {'data-component-type': 's-search-result'}, limit=max_results)
            
            for item in items:
                try:
                    # Product name
                    name_elem = item.find('h2')
                    if not name_elem:
                        continue
                    name = name_elem.get_text(strip=True)
                    
                    # Product URL
                    link_elem = item.find('a', {'class': 'a-link-normal s-no-outline'})
                    if not link_elem or not link_elem.get('href'):
                        continue
                    product_url = self.base_url + link_elem['href']
                    
                    # Price
                    price = None
                    price_elem = item.find('span', {'class': 'a-price-whole'})
                    if price_elem:
                        price = self._clean_price(price_elem.get_text())
                    
                    # Image
                    image_url = ""
                    img_elem = item.find('img', {'class': 's-image'})
                    if img_elem and img_elem.get('src'):
                        image_url = img_elem['src']
                    
                    # Rating
                    rating = None
                    rating_elem = item.find('span', {'class': 'a-icon-alt'})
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
                    print(f"Error parsing Amazon search result: {str(e)}")
                    continue
            
            return products
        
        except Exception as e:
            print(f"Error searching Amazon: {str(e)}")
            return []

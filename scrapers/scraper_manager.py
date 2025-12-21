"""Scraper manager to coordinate all scrapers."""

from typing import Dict, List, Optional
from scrapers.amazon_scraper import AmazonScraper
from scrapers.flipkart_scraper import FlipkartScraper
from scrapers.snapdeal_scraper import SnapdealScraper
from scrapers.croma_scraper import CromaScraper
from utils.url_parser import URLParser
from utils.product_matcher import ProductMatcher
from config import Config


class ScraperManager:
    """Manages all scrapers and coordinates product searches."""
    
    def __init__(self):
        """Initialize scraper manager."""
        self.scrapers = {
            'amazon': AmazonScraper(),
            'flipkart': FlipkartScraper(),
            'snapdeal': SnapdealScraper(),
            'croma': CromaScraper()
        }
        self.url_parser = URLParser()
        self.product_matcher = ProductMatcher()
    
    def scrape_product_from_url(self, url: str) -> Optional[Dict]:
        """
        Scrape product information from a URL.
        
        Args:
            url: Product URL
            
        Returns:
            Product information dictionary or None if failed
        """
        # Detect which site the URL belongs to
        site = self.url_parser.detect_site(url)
        if not site or site not in self.scrapers:
            return {
                'error': 'Unsupported site or invalid URL',
                'supported_sites': list(self.scrapers.keys())
            }
        
        # Get the appropriate scraper
        scraper = self.scrapers[site]
        
        # Extract product information
        product_info = scraper.extract_product_info(url)
        if not product_info:
            return {
                'error': f'Failed to extract product information from {site}',
                'url': url
            }
        
        return product_info
    
    def search_across_sites(
        self,
        query: str,
        exclude_site: Optional[str] = None,
        max_results_per_site: int = 5
    ) -> Dict[str, List[Dict]]:
        """
        Search for products across all supported sites.
        
        Args:
            query: Search query
            exclude_site: Site to exclude from search (e.g., the source site)
            max_results_per_site: Maximum results per site
            
        Returns:
            Dictionary mapping site names to lists of products
        """
        results = {}
        
        for site_name, scraper in self.scrapers.items():
            # Skip excluded site
            if exclude_site and site_name == exclude_site:
                continue
            
            try:
                products = scraper.search_product(query, max_results=max_results_per_site)
                if products:
                    results[site_name] = products
            except Exception as e:
                print(f"Error searching {site_name}: {str(e)}")
                results[site_name] = []
        
        return results
    
    def compare_products(self, source_url: str, max_results_per_site: int = 5) -> Dict:
        """
        Extract product from source URL and search for similar products on other sites.
        
        Args:
            source_url: Source product URL
            max_results_per_site: Maximum results per site
            
        Returns:
            Comparison results dictionary
        """
        # Extract source product information
        source_product = self.scrape_product_from_url(source_url)
        if not source_product or 'error' in source_product:
            return {
                'error': source_product.get('error', 'Failed to extract source product'),
                'source_url': source_url
            }
        
        # Detect source site
        source_site = self.url_parser.detect_site(source_url)
        
        # Create search query from product name
        search_query = self.product_matcher.create_search_query(source_product['name'])
        
        # Search across other sites
        search_results = self.search_across_sites(
            query=search_query,
            exclude_site=source_site,
            max_results_per_site=max_results_per_site
        )
        
        # Filter results to find similar products
        filtered_results = {}
        for site_name, products in search_results.items():
            similar_products = []
            for product in products:
                if self.product_matcher.is_similar_product(
                    source_product['name'],
                    product['name'],
                    threshold=Config.SIMILARITY_THRESHOLD
                ):
                    similar_products.append(product)
            
            if similar_products:
                filtered_results[site_name] = similar_products
        
        # Compile comparison results
        comparison = {
            'source_product': source_product,
            'source_site': source_site,
            'search_query': search_query,
            'results': filtered_results,
            'total_results': sum(len(products) for products in filtered_results.values())
        }
        
        # Find best deal
        all_products = [source_product]
        for products in filtered_results.values():
            all_products.extend(products)
        
        # Filter products with valid prices
        products_with_price = [p for p in all_products if p.get('price') is not None]
        if products_with_price:
            best_deal = min(products_with_price, key=lambda p: p['price'])
            comparison['best_deal'] = best_deal
        
        return comparison
    
    def search_by_name(self, product_name: str, max_results_per_site: int = 5) -> Dict[str, List[Dict]]:
        """
        Search for products by name across all sites.
        
        Args:
            product_name: Product name to search
            max_results_per_site: Maximum results per site
            
        Returns:
            Dictionary mapping site names to lists of products
        """
        search_query = self.product_matcher.create_search_query(product_name)
        return self.search_across_sites(query=search_query, max_results_per_site=max_results_per_site)

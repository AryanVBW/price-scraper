"""URL parsing and site detection utilities."""

from urllib.parse import urlparse
from typing import Optional, Dict


class URLParser:
    """Parse and detect e-commerce site URLs."""
    
    SITE_DOMAINS = {
        'amazon.in': 'amazon',
        'flipkart.com': 'flipkart',
        'snapdeal.com': 'snapdeal',
        'croma.com': 'croma'
    }
    
    @staticmethod
    def detect_site(url: str) -> Optional[str]:
        """
        Detect which e-commerce site a URL belongs to.
        
        Args:
            url: The product URL
            
        Returns:
            Site identifier (e.g., 'amazon', 'flipkart') or None if not recognized
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Remove 'www.' prefix if present
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Use exact match or endswith to prevent false positives
            for site_domain, site_name in URLParser.SITE_DOMAINS.items():
                if domain == site_domain or domain.endswith('.' + site_domain):
                    return site_name
                    
            return None
        except Exception:
            return None
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Check if a URL is valid.
        
        Args:
            url: The URL to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    @staticmethod
    def get_product_id(url: str, site: str) -> Optional[str]:
        """
        Extract product ID from URL.
        
        Args:
            url: The product URL
            site: The site identifier
            
        Returns:
            Product ID or None if not found
        """
        try:
            if site == 'amazon':
                # Amazon product ID is typically in format /dp/PRODUCTID or /gp/product/PRODUCTID
                parts = url.split('/')
                for i, part in enumerate(parts):
                    if part in ['dp', 'product'] and i + 1 < len(parts):
                        return parts[i + 1].split('?')[0]
            elif site == 'flipkart':
                # Flipkart uses /p/ for products with ID in URL
                if '/p/' in url:
                    parts = url.split('/p/')
                    if len(parts) > 1:
                        return parts[1].split('?')[0]
            elif site == 'snapdeal':
                # Snapdeal has product ID in URL path
                parts = url.split('/')
                if len(parts) > 0:
                    return parts[-1].split('?')[0]
            elif site == 'croma':
                # Croma product ID in URL
                parts = url.split('/')
                if len(parts) > 0:
                    return parts[-1].split('?')[0]
                    
            return None
        except Exception:
            return None

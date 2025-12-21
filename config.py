"""Configuration settings for the price scraper application."""

import os
import secrets

class Config:
    """Base configuration."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Scraping settings
    REQUEST_TIMEOUT = 15  # seconds
    MAX_RETRIES = 3
    DELAY_BETWEEN_REQUESTS = 2  # seconds
    
    # User agent to avoid blocking
    USER_AGENT = (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    
    # Supported e-commerce sites
    SUPPORTED_SITES = {
        'amazon.in': 'Amazon India',
        'flipkart.com': 'Flipkart',
        'snapdeal.com': 'Snapdeal',
        'croma.com': 'Croma'
    }
    
    # Rate limiting
    RATE_LIMIT_ENABLED = True
    RATE_LIMIT_REQUESTS = 10  # requests per minute
    
    # Product matching
    SIMILARITY_THRESHOLD = 0.3  # Threshold for product similarity matching (0-1)

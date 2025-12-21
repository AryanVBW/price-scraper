"""Main Flask application for price comparison scraper."""

from flask import Flask, render_template, request, jsonify
from config import Config
from scrapers.scraper_manager import ScraperManager
from utils.url_parser import URLParser
import time

app = Flask(__name__)
app.config.from_object(Config)

# Initialize scraper manager
scraper_manager = ScraperManager()
url_parser = URLParser()

# Simple rate limiting
last_request_time = {}
RATE_LIMIT_WINDOW = 60  # seconds


def check_rate_limit(client_ip: str) -> bool:
    """Check if client has exceeded rate limit."""
    if not Config.RATE_LIMIT_ENABLED:
        return True
    
    current_time = time.time()
    if client_ip not in last_request_time:
        last_request_time[client_ip] = []
    
    # Remove old requests outside the time window
    last_request_time[client_ip] = [
        t for t in last_request_time[client_ip]
        if current_time - t < RATE_LIMIT_WINDOW
    ]
    
    # Check if limit exceeded
    if len(last_request_time[client_ip]) >= Config.RATE_LIMIT_REQUESTS:
        return False
    
    # Add current request
    last_request_time[client_ip].append(current_time)
    return True


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/api/scrape', methods=['POST'])
def scrape_product():
    """
    Scrape product information from a URL.
    
    Request JSON:
        {
            "url": "product_url"
        }
    
    Returns:
        Product information dictionary
    """
    # Rate limiting
    client_ip = request.remote_addr
    if not check_rate_limit(client_ip):
        return jsonify({
            'error': 'Rate limit exceeded. Please try again later.',
            'rate_limit': f'{Config.RATE_LIMIT_REQUESTS} requests per minute'
        }), 429
    
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({'error': 'URL is required'}), 400
        
        url = data['url'].strip()
        
        # Validate URL
        if not url_parser.is_valid_url(url):
            return jsonify({'error': 'Invalid URL format'}), 400
        
        # Scrape product
        result = scraper_manager.scrape_product_from_url(url)
        
        if result and 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@app.route('/api/compare', methods=['POST'])
def compare_products():
    """
    Compare products across multiple sites.
    
    Request JSON:
        {
            "url": "source_product_url",
            "max_results": 5 (optional)
        }
    
    Returns:
        Comparison results with products from multiple sites
    """
    # Rate limiting
    client_ip = request.remote_addr
    if not check_rate_limit(client_ip):
        return jsonify({
            'error': 'Rate limit exceeded. Please try again later.',
            'rate_limit': f'{Config.RATE_LIMIT_REQUESTS} requests per minute'
        }), 429
    
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({'error': 'URL is required'}), 400
        
        url = data['url'].strip()
        max_results = data.get('max_results', 5)
        
        # Validate URL
        if not url_parser.is_valid_url(url):
            return jsonify({'error': 'Invalid URL format'}), 400
        
        # Compare products
        result = scraper_manager.compare_products(url, max_results_per_site=max_results)
        
        if result and 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@app.route('/api/search', methods=['GET'])
def search_products():
    """
    Search for products by name across all sites.
    
    Query parameters:
        q: Search query (required)
        max_results: Maximum results per site (optional, default: 5)
    
    Returns:
        Search results from all sites
    """
    # Rate limiting
    client_ip = request.remote_addr
    if not check_rate_limit(client_ip):
        return jsonify({
            'error': 'Rate limit exceeded. Please try again later.',
            'rate_limit': f'{Config.RATE_LIMIT_REQUESTS} requests per minute'
        }), 429
    
    try:
        query = request.args.get('q', '').strip()
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Validate max_results parameter
        try:
            max_results = int(request.args.get('max_results', 5))
            if max_results < 1 or max_results > 20:
                return jsonify({'error': 'max_results must be between 1 and 20'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'max_results must be a valid integer'}), 400
        
        # Search products
        results = scraper_manager.search_by_name(query, max_results_per_site=max_results)
        
        return jsonify({
            'query': query,
            'results': results,
            'total_results': sum(len(products) for products in results.values())
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@app.route('/results')
def results():
    """Serve the results page."""
    return render_template('results.html')


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)

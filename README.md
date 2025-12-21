# Price Comparison Scraper

A web-based application that allows users to compare product prices across multiple Indian e-commerce platforms. Simply paste a product URL from one site, and the application automatically finds and compares similar products on other platforms.

## Features

- 🔗 **Multi-Site Support**: Amazon India, Flipkart, Snapdeal, and Croma
- 🔍 **Automatic Product Detection**: Paste any product URL and the app identifies the source site
- 💰 **Price Comparison**: View products side-by-side with prices, ratings, and discounts
- 🏆 **Best Deal Highlighting**: Automatically highlights the lowest price
- ⭐ **Ratings & Reviews**: Shows product ratings and review counts
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- 🎨 **Modern UI**: Clean, intuitive interface with smooth animations

## Tech Stack

- **Backend**: Python with Flask
- **Scraping**: BeautifulSoup + Requests
- **Frontend**: HTML, CSS, JavaScript
- **Styling**: Custom CSS with CSS Grid and Flexbox

## Project Structure

```
price-scraper/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py       # Abstract base scraper class
│   ├── amazon_scraper.py     # Amazon India scraper
│   ├── flipkart_scraper.py   # Flipkart scraper
│   ├── snapdeal_scraper.py   # Snapdeal scraper
│   ├── croma_scraper.py      # Croma scraper
│   └── scraper_manager.py    # Coordinates all scrapers
├── utils/
│   ├── __init__.py
│   ├── url_parser.py         # URL detection and parsing
│   └── product_matcher.py    # Product matching logic
├── templates/
│   ├── base.html             # Base template
│   ├── index.html            # Main page
│   └── results.html          # Results page
└── static/
    ├── css/
    │   └── style.css         # Stylesheet
    └── js/
        └── main.js           # Frontend JavaScript

```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/AryanVBW/price-scraper.git
   cd price-scraper
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## Usage

1. **Find a product**: Go to any supported e-commerce site and copy a product URL
2. **Paste the URL**: On the home page, paste the URL into the search box
3. **Compare prices**: Click "Compare Prices" and wait for results
4. **View comparisons**: See similar products from all supported sites with prices and ratings
5. **Find best deal**: The best deal is automatically highlighted with a badge

### Supported URLs

- Amazon India: `https://www.amazon.in/product/...`
- Flipkart: `https://www.flipkart.com/product/...`
- Snapdeal: `https://www.snapdeal.com/product/...`
- Croma: `https://www.croma.com/product/...`

## API Endpoints

### POST /api/scrape
Extract product information from a URL.

**Request:**
```json
{
  "url": "https://www.amazon.in/product/..."
}
```

**Response:**
```json
{
  "name": "Product Name",
  "price": 9999,
  "original_price": 12999,
  "discount_percent": 23,
  "image_url": "https://...",
  "product_url": "https://...",
  "rating": 4.5,
  "reviews_count": 1234,
  "availability": "In Stock",
  "site_name": "Amazon India"
}
```

### POST /api/compare
Compare products across all sites.

**Request:**
```json
{
  "url": "https://www.amazon.in/product/...",
  "max_results": 5
}
```

**Response:**
```json
{
  "source_product": { ... },
  "source_site": "amazon",
  "search_query": "product keywords",
  "results": {
    "flipkart": [ ... ],
    "snapdeal": [ ... ],
    "croma": [ ... ]
  },
  "best_deal": { ... }
}
```

### GET /api/search
Search for products by name.

**Query Parameters:**
- `q`: Search query (required)
- `max_results`: Maximum results per site (optional, default: 5)

**Response:**
```json
{
  "query": "laptop",
  "results": {
    "amazon": [ ... ],
    "flipkart": [ ... ],
    "snapdeal": [ ... ],
    "croma": [ ... ]
  },
  "total_results": 20
}
```

## Configuration

Edit `config.py` to customize settings:

```python
# Request timeout
REQUEST_TIMEOUT = 15  # seconds

# Delay between requests (to be respectful)
DELAY_BETWEEN_REQUESTS = 2  # seconds

# Rate limiting
RATE_LIMIT_ENABLED = True
RATE_LIMIT_REQUESTS = 10  # requests per minute
```

## Important Notes

### Legal Disclaimer

⚠️ **This tool is for educational purposes only.**

- Web scraping may violate the Terms of Service of some websites
- Always respect robots.txt and website policies
- Use responsibly and don't overload servers with requests
- The application includes rate limiting to prevent abuse
- Consider using official APIs when available

### Limitations

- Scraping depends on website structure, which can change
- Some sites may block automated requests
- Anti-scraping measures may prevent data extraction
- Product matching is based on text similarity and may not be perfect
- Images and product details may not always be available

## Development

### Adding a New Scraper

1. Create a new file in `scrapers/` (e.g., `myntra_scraper.py`)
2. Inherit from `BaseScraper`
3. Implement required methods:
   - `extract_product_info(url)`
   - `search_product(query, max_results)`
   - `get_site_name()`
4. Add the scraper to `ScraperManager` in `scraper_manager.py`
5. Update `URLParser` in `utils/url_parser.py` to detect the new site

### Customizing the UI

- **Styles**: Edit `static/css/style.css`
- **Templates**: Modify files in `templates/`
- **JavaScript**: Update `static/js/main.js`

## Troubleshooting

### Common Issues

1. **"Failed to extract product information"**
   - The website structure may have changed
   - The site may be blocking requests
   - Check internet connection

2. **No results found**
   - Product may not exist on other sites
   - Try adjusting the similarity threshold in `config.py`

3. **Rate limit exceeded**
   - Wait before making more requests
   - Adjust `RATE_LIMIT_REQUESTS` in `config.py`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with Flask, BeautifulSoup, and modern web technologies
- Designed for educational purposes to demonstrate web scraping techniques

---

**Note**: Always ensure you comply with the Terms of Service of the websites you're scraping. This tool should be used responsibly and ethically.

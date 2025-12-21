// Main JavaScript for Price Comparison Scraper

document.addEventListener('DOMContentLoaded', () => {
    const searchForm = document.getElementById('search-form');
    const searchBtn = document.getElementById('search-btn');
    const productUrlInput = document.getElementById('product-url');
    const resultsSection = document.getElementById('results-section');
    const errorSection = document.getElementById('error-section');
    const errorText = document.getElementById('error-text');
    const sourceProductDiv = document.getElementById('source-product');
    const comparisonGrid = document.getElementById('comparison-grid');

    if (searchForm) {
        searchForm.addEventListener('submit', handleSearch);
    }

    const sortSelect = document.getElementById('sort-by');
    if (sortSelect) {
        sortSelect.addEventListener('change', handleSort);
    }

    async function handleSearch(e) {
        e.preventDefault();
        
        const url = productUrlInput.value.trim();
        if (!url) {
            showError('Please enter a product URL');
            return;
        }

        // Show loading state
        setLoading(true);
        hideError();
        hideResults();

        try {
            // First, scrape the source product
            const scrapeResponse = await fetch('/api/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url })
            });

            if (!scrapeResponse.ok) {
                const errorData = await scrapeResponse.json();
                throw new Error(errorData.error || 'Failed to scrape product');
            }

            const sourceProduct = await scrapeResponse.json();

            // Then, compare across sites
            const compareResponse = await fetch('/api/compare', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url, max_results: 5 })
            });

            if (!compareResponse.ok) {
                const errorData = await compareResponse.json();
                throw new Error(errorData.error || 'Failed to compare products');
            }

            const comparisonData = await compareResponse.json();

            // Display results
            displayResults(comparisonData);
            
        } catch (error) {
            showError(error.message);
        } finally {
            setLoading(false);
        }
    }

    function displayResults(data) {
        if (!data.source_product) {
            showError('No product data found');
            return;
        }

        // Display source product
        displaySourceProduct(data.source_product);

        // Display comparison results
        if (data.results && Object.keys(data.results).length > 0) {
            displayComparisonResults(data.results, data.best_deal);
        } else {
            comparisonGrid.innerHTML = '<p class="no-results">No similar products found on other sites.</p>';
        }

        showResults();
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function displaySourceProduct(product) {
        sourceProductDiv.innerHTML = `
            <h3>Source Product</h3>
            <div class="product-details">
                <div>
                    ${product.image_url ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}" class="product-image">` : '<div class="product-image">No image</div>'}
                </div>
                <div class="product-info">
                    <h4>${escapeHtml(product.name)}</h4>
                    <div class="site-name">${escapeHtml(product.site_name)}</div>
                    <div class="price-info">
                        ${product.price ? `<span class="current-price">₹${formatPrice(product.price)}</span>` : '<span class="current-price">Price not available</span>'}
                        ${product.original_price && product.original_price > product.price ? `<span class="original-price">₹${formatPrice(product.original_price)}</span>` : ''}
                        ${product.discount_percent ? `<span class="discount-badge">${product.discount_percent}% OFF</span>` : ''}
                    </div>
                    ${product.rating ? `
                        <div class="rating">
                            <span class="stars">${getStars(product.rating)}</span>
                            <span>${product.rating}/5</span>
                            ${product.reviews_count ? `<span>(${formatNumber(product.reviews_count)} reviews)</span>` : ''}
                        </div>
                    ` : ''}
                    ${product.availability ? `<div class="availability">${escapeHtml(product.availability)}</div>` : ''}
                    ${displaySpecifications(product.specifications)}
                    <a href="${escapeHtml(product.product_url)}" target="_blank" rel="noopener noreferrer" class="product-link">View on ${escapeHtml(product.site_name)}</a>
                </div>
            </div>
        `;
    }

    function displayComparisonResults(results, bestDeal) {
        comparisonGrid.innerHTML = '';
        
        // Flatten all products
        const allProducts = [];
        for (const [siteName, products] of Object.entries(results)) {
            allProducts.push(...products);
        }

        if (allProducts.length === 0) {
            comparisonGrid.innerHTML = '<p class="no-results">No similar products found.</p>';
            return;
        }

        // Create product cards
        allProducts.forEach(product => {
            const isBestDeal = bestDeal && 
                               bestDeal.product_url === product.product_url && 
                               bestDeal.price === product.price;
            
            const card = createProductCard(product, isBestDeal);
            comparisonGrid.appendChild(card);
        });
    }

    function createProductCard(product, isBestDeal = false) {
        const card = document.createElement('div');
        card.className = `product-card ${isBestDeal ? 'best-deal' : ''}`;
        card.dataset.price = product.price || 0;
        card.dataset.rating = product.rating || 0;
        card.dataset.discount = product.discount_percent || 0;
        
        card.innerHTML = `
            ${isBestDeal ? '<span class="best-deal-badge">🏆 Best Deal</span>' : ''}
            <div class="site-name">${escapeHtml(product.site_name)}</div>
            ${product.image_url ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}" class="product-image">` : '<div class="product-image">No image</div>'}
            <h4>${escapeHtml(product.name)}</h4>
            <div class="price-info">
                ${product.price ? `<span class="current-price">₹${formatPrice(product.price)}</span>` : '<span class="current-price">Price not available</span>'}
                ${product.original_price && product.original_price > product.price ? `<span class="original-price">₹${formatPrice(product.original_price)}</span>` : ''}
                ${product.discount_percent ? `<span class="discount-badge">${product.discount_percent}% OFF</span>` : ''}
            </div>
            ${product.rating ? `
                <div class="rating">
                    <span class="stars">${getStars(product.rating)}</span>
                    <span>${product.rating}/5</span>
                </div>
            ` : ''}
            <a href="${escapeHtml(product.product_url)}" target="_blank" rel="noopener noreferrer" class="product-link">View Product</a>
        `;
        
        return card;
    }

    function displaySpecifications(specs) {
        if (!specs || Object.keys(specs).length === 0) {
            return '';
        }

        const specList = Object.entries(specs)
            .slice(0, 5)
            .map(([key, value]) => `<li><strong>${escapeHtml(key)}:</strong> ${escapeHtml(value)}</li>`)
            .join('');

        return `
            <div class="specifications">
                <h5>Key Specifications:</h5>
                <ul>${specList}</ul>
            </div>
        `;
    }

    function handleSort(e) {
        const sortBy = e.target.value;
        const cards = Array.from(comparisonGrid.querySelectorAll('.product-card'));
        
        cards.sort((a, b) => {
            switch (sortBy) {
                case 'price-low':
                    return parseFloat(a.dataset.price) - parseFloat(b.dataset.price);
                case 'price-high':
                    return parseFloat(b.dataset.price) - parseFloat(a.dataset.price);
                case 'rating':
                    return parseFloat(b.dataset.rating) - parseFloat(a.dataset.rating);
                case 'discount':
                    return parseFloat(b.dataset.discount) - parseFloat(a.dataset.discount);
                default:
                    return 0;
            }
        });

        // Re-append sorted cards
        comparisonGrid.innerHTML = '';
        cards.forEach(card => comparisonGrid.appendChild(card));
    }

    function setLoading(isLoading) {
        if (searchBtn) {
            searchBtn.disabled = isLoading;
            const btnText = searchBtn.querySelector('.btn-text');
            const spinner = searchBtn.querySelector('.spinner');
            
            if (btnText && spinner) {
                if (isLoading) {
                    btnText.style.display = 'none';
                    spinner.style.display = 'inline';
                } else {
                    btnText.style.display = 'inline';
                    spinner.style.display = 'none';
                }
            }
        }
    }

    function showResults() {
        if (resultsSection) {
            resultsSection.style.display = 'block';
        }
    }

    function hideResults() {
        if (resultsSection) {
            resultsSection.style.display = 'none';
        }
    }

    function showError(message) {
        if (errorSection && errorText) {
            errorText.textContent = message;
            errorSection.style.display = 'block';
            errorSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    }

    function hideError() {
        if (errorSection) {
            errorSection.style.display = 'none';
        }
    }

    // Utility functions
    function formatPrice(price) {
        return price.toLocaleString('en-IN', { 
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        });
    }

    function formatNumber(num) {
        return num.toLocaleString('en-IN');
    }

    function getStars(rating) {
        const fullStars = Math.floor(rating);
        const hasHalfStar = rating % 1 >= 0.5;
        let stars = '⭐'.repeat(fullStars);
        if (hasHalfStar) {
            stars += '½';
        }
        return stars;
    }

    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});

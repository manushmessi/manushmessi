/**
 * Deal Scout - Main JavaScript
 * Handles carousel, countdown timers, and interactions
 */

// DOM Ready
document.addEventListener('DOMContentLoaded', function () {
    initCarousel();
    initCountdown();
    initSearchAutocomplete();
});

/**
 * Hero Carousel
 */
function initCarousel() {
    const slides = document.getElementById('carouselSlides');
    const dots = document.querySelectorAll('.carousel-dot');

    if (!slides || dots.length === 0) return;

    let currentSlide = 0;
    const totalSlides = dots.length;

    function goToSlide(index) {
        currentSlide = index;
        slides.style.transform = `translateX(-${index * 100}%)`;

        dots.forEach((dot, i) => {
            dot.classList.toggle('active', i === index);
        });
    }

    // Click handlers for dots
    dots.forEach((dot, index) => {
        dot.addEventListener('click', () => goToSlide(index));
    });

    // Auto-advance carousel
    setInterval(() => {
        currentSlide = (currentSlide + 1) % totalSlides;
        goToSlide(currentSlide);
    }, 5000);
}

/**
 * Flash Sale Countdown Timer
 */
function initCountdown() {
    const hoursEl = document.getElementById('countdownHours');
    const minutesEl = document.getElementById('countdownMinutes');
    const secondsEl = document.getElementById('countdownSeconds');

    if (!hoursEl || !minutesEl || !secondsEl) return;

    // Set end time to end of day
    let endTime = new Date();
    endTime.setHours(23, 59, 59, 999);

    function updateCountdown() {
        const now = new Date();
        let diff = endTime - now;

        if (diff <= 0) {
            // Reset for next day
            endTime = new Date();
            endTime.setDate(endTime.getDate() + 1);
            endTime.setHours(23, 59, 59, 999);
            diff = endTime - now;
        }

        const hours = Math.floor(diff / (1000 * 60 * 60));
        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((diff % (1000 * 60)) / 1000);

        hoursEl.textContent = String(hours).padStart(2, '0');
        minutesEl.textContent = String(minutes).padStart(2, '0');
        secondsEl.textContent = String(seconds).padStart(2, '0');
    }

    updateCountdown();
    setInterval(updateCountdown, 1000);
}

/**
 * Search Autocomplete
 */
function initSearchAutocomplete() {
    const searchInput = document.getElementById('searchInput');
    if (!searchInput) return;

    let debounceTimer;
    let autocompleteContainer;

    // Create autocomplete container
    autocompleteContainer = document.createElement('div');
    autocompleteContainer.className = 'search-autocomplete';
    autocompleteContainer.style.cssText = `
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: white;
        border: 1px solid #ddd;
        border-top: none;
        border-radius: 0 0 4px 4px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 1000;
        display: none;
        max-height: 400px;
        overflow-y: auto;
    `;
    searchInput.parentElement.appendChild(autocompleteContainer);

    searchInput.addEventListener('input', function () {
        const query = this.value.trim();

        clearTimeout(debounceTimer);

        if (query.length < 2) {
            autocompleteContainer.style.display = 'none';
            return;
        }

        debounceTimer = setTimeout(async () => {
            try {
                const response = await fetch(`/api/search/?q=${encodeURIComponent(query)}`);
                const data = await response.json();

                if (data.products && data.products.length > 0) {
                    renderAutocomplete(data.products);
                } else {
                    autocompleteContainer.innerHTML = `
                        <div style="padding: 16px; text-align: center; color: #666;">
                            No products found. Press Enter to search.
                        </div>
                    `;
                    autocompleteContainer.style.display = 'block';
                }
            } catch (error) {
                console.error('Autocomplete error:', error);
            }
        }, 300);
    });

    function renderAutocomplete(products) {
        autocompleteContainer.innerHTML = products.map(product => `
            <a href="/product/${product.id}/" style="
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 12px;
                border-bottom: 1px solid #eee;
                transition: background 0.15s;
            " onmouseover="this.style.background='#f5f5f5'" onmouseout="this.style.background='white'">
                <img src="${product.image}" alt="" style="width: 40px; height: 40px; object-fit: contain; border-radius: 4px; background: #f5f5f5;">
                <div style="flex: 1; min-width: 0;">
                    <div style="font-size: 13px; color: #333; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                        ${product.name}
                    </div>
                    <div style="font-size: 12px;">
                        ${product.price ? `<span style="color: #E62E2E; font-weight: 600;">₹${product.price.toLocaleString()}</span>` : ''}
                        ${product.retailer ? `<span style="color: #999; margin-left: 8px;">via ${product.retailer}</span>` : ''}
                    </div>
                </div>
            </a>
        `).join('');

        autocompleteContainer.style.display = 'block';
    }

    // Hide autocomplete on click outside
    document.addEventListener('click', function (e) {
        if (!searchInput.contains(e.target) && !autocompleteContainer.contains(e.target)) {
            autocompleteContainer.style.display = 'none';
        }
    });

    // Hide on escape
    searchInput.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            autocompleteContainer.style.display = 'none';
        }
    });
}

/**
 * Utility: Format currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

/**
 * Utility: Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        bottom: 24px;
        right: 24px;
        padding: 16px 24px;
        border-radius: 4px;
        color: white;
        font-size: 14px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    `;

    const colors = {
        info: '#1A1A2E',
        success: '#4CAF50',
        error: '#E62E2E',
        warning: '#FF6B00'
    };

    toast.style.background = colors[type] || colors.info;
    toast.textContent = message;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add animation keyframes
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

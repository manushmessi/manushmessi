from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
import asyncio

from .models import Category, Retailer, Product, PriceListing, PriceHistory, Alert


def get_categories_context():
    """Get categories for sidebar"""
    return Category.objects.filter(parent__isnull=True).prefetch_related('children')


def home_view(request):
    """Homepage - simple landing with search"""
    categories = get_categories_context()
    return render(request, 'home.html', {'categories': categories})


def search_view(request):
    """
    LIVE PRICE COMPARISON - Scrapes Amazon & Flipkart in REAL-TIME
    No database caching - pure live comparison every time!
    """
    query = request.GET.get('q', '').strip()
    categories = get_categories_context()
    
    if not query:
        return render(request, 'search_results.html', {
            'categories': categories,
            'query': '',
            'results': None,
            'error': None
        })
    
    # Import and run the scraper for LIVE prices
    try:
        from .services.scraper import run_search
        
        # This actually scrapes Amazon & Flipkart RIGHT NOW
        scraped_results = run_search(query)
        
        # Process results for display
        amazon_products = scraped_results.get('Amazon', [])
        flipkart_products = scraped_results.get('Flipkart', [])
        
        # Find best prices
        all_products = []
        
        for item in amazon_products:
            if item.get('name') and item.get('price'):
                try:
                    all_products.append({
                        'name': item['name'],
                        'price': float(item['price']),
                        'original_price': float(item['original_price']) if item.get('original_price') else None,
                        'retailer': 'Amazon',
                        'retailer_color': '#FF9900',
                        'url': item.get('url', 'https://www.amazon.in'),
                        'image': item.get('image'),
                        'rating': item.get('rating'),
                        'review_count': item.get('review_count', 0),
                    })
                except:
                    pass
        
        for item in flipkart_products:
            if item.get('name') and item.get('price'):
                try:
                    all_products.append({
                        'name': item['name'],
                        'price': float(item['price']),
                        'original_price': float(item['original_price']) if item.get('original_price') else None,
                        'retailer': 'Flipkart',
                        'retailer_color': '#2874F0',
                        'url': item.get('url', 'https://www.flipkart.com'),
                        'image': item.get('image'),
                        'rating': item.get('rating'),
                        'review_count': item.get('review_count', 0),
                    })
                except:
                    pass
        
        # Sort by price (lowest first)
        all_products.sort(key=lambda x: x['price'])
        
        # Calculate discount percentages
        for product in all_products:
            if product['original_price'] and product['original_price'] > product['price']:
                product['discount'] = int(((product['original_price'] - product['price']) / product['original_price']) * 100)
            else:
                product['discount'] = 0
        
        context = {
            'categories': categories,
            'query': query,
            'amazon_products': [p for p in all_products if p['retailer'] == 'Amazon'],
            'flipkart_products': [p for p in all_products if p['retailer'] == 'Flipkart'],
            'total_products': len(all_products),
            'best_deal': all_products[0] if all_products else None,
            'results': {
                'all_products': all_products,
                'amazon_count': len(amazon_products),
                'flipkart_count': len(flipkart_products),
                'total_count': len(all_products),
                'best_price': all_products[0] if all_products else None,
            },
            'error': None
        }
        
    except Exception as e:
        import traceback
        context = {
            'categories': categories,
            'query': query,
            'results': None,
            'error': f"Scraping error: {str(e)}",
            'traceback': traceback.format_exc()
        }
    
    return render(request, 'search_results.html', context)


def api_live_search(request):
    """API endpoint for AJAX live search"""
    query = request.GET.get('q', '').strip()
    
    if not query or len(query) < 2:
        return JsonResponse({'success': False, 'message': 'Query too short'})
    
    try:
        from .services.scraper import run_search
        
        results = run_search(query)
        
        all_products = []
        for retailer, products in results.items():
            for item in products:
                if item.get('name') and item.get('price'):
                    all_products.append({
                        'name': item['name'],
                        'price': float(item['price']),
                        'retailer': retailer,
                        'url': item.get('url'),
                        'image': item.get('image'),
                    })
        
        all_products.sort(key=lambda x: x['price'])
        
        return JsonResponse({
            'success': True,
            'products': all_products,
            'amazon_count': len(results.get('Amazon', [])),
            'flipkart_count': len(results.get('Flipkart', []))
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def set_alert_view(request):
    """Create a price alert"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body) if request.content_type == 'application/json' else request.POST
            email = data.get('email')
            product_name = data.get('product_name')
            target_price = data.get('target_price')
            
            # For alerts, we store in database
            Alert.objects.create(
                email=email,
                target_price=target_price,
                status='active'
            )
            return JsonResponse({'success': True, 'message': 'Alert created!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'message': 'POST required'}, status=400)


def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('core:home')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'auth/login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'core:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'auth/login.html')


def register_view(request):
    """Handle user registration"""
    if request.user.is_authenticated:
        return redirect('core:home')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not username:
            errors.append('Username is required.')
        elif len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        elif User.objects.filter(username=username).exists():
            errors.append('Username already taken.')
        
        if not email:
            errors.append('Email is required.')
        elif User.objects.filter(email=email).exists():
            errors.append('Email already registered.')
        
        if not password:
            errors.append('Password is required.')
        elif len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        elif password != confirm_password:
            errors.append('Passwords do not match.')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'auth/register.html', {
                'username': username,
                'email': email
            })
        
        # Create user
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            login(request, user)
            messages.success(request, f'Welcome to DealScout, {user.username}!')
            return redirect('core:home')
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
    
    return render(request, 'auth/register.html')


def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('core:home')


def image_proxy(request):
    """
    Proxy view to fetch images from external URLs.
    This bypasses CDN hotlink protection by fetching server-side.
    Uses urllib (standard library) to avoid external dependencies.
    """
    from django.http import HttpResponse
    from urllib.parse import unquote
    from urllib.request import Request, urlopen
    from urllib.error import URLError, HTTPError
    import ssl
    
    image_url = request.GET.get('url', '')
    
    if not image_url:
        # Return a simple placeholder SVG
        placeholder_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
            <rect width="200" height="200" fill="#f0f0f0"/>
            <text x="100" y="100" text-anchor="middle" fill="#888" font-size="14">No Image</text>
        </svg>'''
        return HttpResponse(placeholder_svg, content_type='image/svg+xml')
    
    try:
        # Decode URL if encoded
        image_url = unquote(image_url)
        
        # Create request with browser-like headers to bypass hotlink protection
        req = Request(image_url)
        req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        req.add_header('Accept', 'image/webp,image/apng,image/*,*/*;q=0.8')
        req.add_header('Accept-Language', 'en-US,en;q=0.9')
        req.add_header('Referer', 'https://www.google.com/')
        
        # Create SSL context that ignores certificate errors (for some CDNs)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        # Fetch the image
        response = urlopen(req, timeout=10, context=ctx)
        content = response.read()
        content_type = response.headers.get('Content-Type', 'image/jpeg')
        
        return HttpResponse(content, content_type=content_type)
        
    except (URLError, HTTPError) as e:
        # Return product placeholder on HTTP error
        placeholder_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
            <rect width="200" height="200" fill="#e3f2fd"/>
            <rect x="60" y="40" width="80" height="100" rx="5" fill="#2874f0"/>
            <rect x="75" y="50" width="50" height="70" rx="3" fill="#fff"/>
            <circle cx="100" cy="130" r="6" fill="#fff"/>
            <text x="100" y="170" text-anchor="middle" fill="#2874f0" font-size="12">Product</text>
        </svg>'''
        return HttpResponse(placeholder_svg, content_type='image/svg+xml')
            
    except Exception as e:
        # Return generic placeholder on any exception
        placeholder_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
            <rect width="200" height="200" fill="#f5f5f5"/>
            <rect x="60" y="50" width="80" height="80" rx="5" fill="#ddd"/>
            <path d="M85 75 L100 95 L115 75" stroke="#999" stroke-width="3" fill="none"/>
            <circle cx="100" cy="105" r="3" fill="#999"/>
        </svg>'''
        return HttpResponse(placeholder_svg, content_type='image/svg+xml')


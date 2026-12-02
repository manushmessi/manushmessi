"""
Management command to seed the database with demo data
Run: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import random

from core.models import Retailer, Category, Product, PriceListing, PriceHistory, FlashDeal


class Command(BaseCommand):
    help = 'Seeds the database with demo data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')
        
        # Create Retailers
        retailers_data = [
            {'name': 'Amazon', 'base_url': 'https://www.amazon.in', 'trust_score': 9},
            {'name': 'Flipkart', 'base_url': 'https://www.flipkart.com', 'trust_score': 9},
            {'name': 'Myntra', 'base_url': 'https://www.myntra.com', 'trust_score': 8},
            {'name': 'Croma', 'base_url': 'https://www.croma.com', 'trust_score': 8},
            {'name': 'Reliance Digital', 'base_url': 'https://www.reliancedigital.in', 'trust_score': 7},
        ]
        
        retailers = {}
        for data in retailers_data:
            retailer, created = Retailer.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            retailers[data['name']] = retailer
            if created:
                self.stdout.write(f'  Created retailer: {retailer.name}')
        
        # Create Categories
        categories_data = [
            {'name': 'Electronics', 'slug': 'electronics', 'icon': '📱'},
            {'name': 'Fashion', 'slug': 'fashion', 'icon': '👕'},
            {'name': 'Home & Living', 'slug': 'home-living', 'icon': '🏠'},
            {'name': 'Gaming', 'slug': 'gaming', 'icon': '🎮'},
            {'name': 'Beauty', 'slug': 'beauty', 'icon': '💄'},
            {'name': 'Sports', 'slug': 'sports', 'icon': '🏃'},
            {'name': 'Books', 'slug': 'books', 'icon': '📚'},
        ]
        
        categories = {}
        for i, data in enumerate(categories_data):
            category, created = Category.objects.get_or_create(
                slug=data['slug'],
                defaults={**data, 'order': i}
            )
            categories[data['name']] = category
            if created:
                self.stdout.write(f'  Created category: {category.name}')
        
        # Create Products with Listings and History
        products_data = [
            {
                'name': 'iPhone 15 Pro 128GB - Natural Titanium',
                'category': 'Electronics',
                'prices': {'Amazon': 129900, 'Flipkart': 131999, 'Croma': 134900},
                'original_prices': {'Amazon': 134900, 'Flipkart': 134900, 'Croma': 134900},
                'image_url': None,
                'views': 2456,
                'sold': 5200,
            },
            {
                'name': 'MacBook Air M3 8GB/256GB Space Gray',
                'category': 'Electronics',
                'prices': {'Amazon': 104900, 'Flipkart': 99999, 'Croma': 109900},
                'original_prices': {'Amazon': 114900, 'Flipkart': 114900, 'Croma': 114900},
                'image_url': None,
                'views': 1234,
                'sold': 890,
            },
            {
                'name': 'Samsung Galaxy S24 Ultra 256GB',
                'category': 'Electronics',
                'prices': {'Amazon': 129999, 'Flipkart': 127999},
                'original_prices': {'Amazon': 144999, 'Flipkart': 144999},
                'image_url': None,
                'views': 1876,
                'sold': 1240,
            },
            {
                'name': 'Sony WH-1000XM5 Wireless Headphones',
                'category': 'Electronics',
                'prices': {'Amazon': 26990, 'Flipkart': 27499, 'Croma': 29990},
                'original_prices': {'Amazon': 34990, 'Flipkart': 34990, 'Croma': 34990},
                'image_url': None,
                'views': 3456,
                'sold': 1200,
            },
            {
                'name': 'Samsung 55" Neo QLED 4K Smart TV QN85B',
                'category': 'Electronics',
                'prices': {'Amazon': 89990, 'Flipkart': 94999, 'Reliance Digital': 92990},
                'original_prices': {'Amazon': 124900, 'Flipkart': 124900, 'Reliance Digital': 124900},
                'image_url': None,
                'views': 567,
                'sold': 234,
            },
            {
                'name': 'PlayStation 5 Console (Disc Edition)',
                'category': 'Gaming',
                'prices': {'Amazon': 49990, 'Flipkart': 49990, 'Croma': 52990},
                'original_prices': {'Amazon': 54990, 'Flipkart': 54990, 'Croma': 54990},
                'image_url': None,
                'views': 4567,
                'sold': 3400,
            },
            {
                'name': 'Apple iPad Pro 11" M2 256GB WiFi',
                'category': 'Electronics',
                'prices': {'Amazon': 81900, 'Flipkart': 79999},
                'original_prices': {'Amazon': 89900, 'Flipkart': 89900},
                'image_url': None,
                'views': 890,
                'sold': 456,
            },
            {
                'name': 'Dyson V12 Detect Slim Vacuum Cleaner',
                'category': 'Home & Living',
                'prices': {'Amazon': 52900, 'Flipkart': 54999, 'Croma': 56900},
                'original_prices': {'Amazon': 62900, 'Flipkart': 62900, 'Croma': 62900},
                'image_url': None,
                'views': 345,
                'sold': 120,
            },
        ]
        
        for pdata in products_data:
            normalized_key = pdata['name'].lower().replace(' ', '-')[:255]
            
            product, created = Product.objects.get_or_create(
                normalized_search_key=normalized_key,
                defaults={
                    'name': pdata['name'],
                    'category': categories.get(pdata['category']),
                    'image_url': pdata.get('image_url'),
                    'total_views': pdata.get('views', 0),
                    'units_sold_estimate': pdata.get('sold', 0),
                }
            )
            
            if created:
                self.stdout.write(f'  Created product: {product.name[:50]}...')
                
                # Create price listings
                for retailer_name, price in pdata['prices'].items():
                    retailer = retailers.get(retailer_name)
                    if retailer:
                        original = pdata['original_prices'].get(retailer_name, price)
                        listing = PriceListing.objects.create(
                            product=product,
                            retailer=retailer,
                            current_price=Decimal(str(price)),
                            original_price=Decimal(str(original)),
                            product_url=f'{retailer.base_url}/product/{product.pk}',
                            rating=Decimal(str(round(random.uniform(4.0, 5.0), 1))),
                            review_count=random.randint(100, 5000),
                        )
                        
                        # Create price history (last 30 days)
                        now = timezone.now()
                        base_price = float(price)
                        for i in range(30):
                            variation = random.uniform(-0.05, 0.05)  # ±5% variation
                            historical_price = base_price * (1 + variation)
                            PriceHistory.objects.create(
                                listing=listing,
                                price=Decimal(str(round(historical_price, 2))),
                                timestamp=now - timedelta(days=30-i)
                            )
        
        # Create Flash Deals
        now = timezone.now()
        flash_products = Product.objects.all()[:3]
        for product in flash_products:
            best_price = product.best_price
            if best_price:
                FlashDeal.objects.get_or_create(
                    product=product,
                    defaults={
                        'deal_price': best_price * Decimal('0.85'),  # 15% off
                        'start_time': now,
                        'end_time': now + timedelta(hours=24),
                        'priority': 1,
                    }
                )
        
        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
        self.stdout.write(f'  - {Retailer.objects.count()} retailers')
        self.stdout.write(f'  - {Category.objects.count()} categories')
        self.stdout.write(f'  - {Product.objects.count()} products')
        self.stdout.write(f'  - {PriceListing.objects.count()} price listings')
        self.stdout.write(f'  - {PriceHistory.objects.count()} price history records')
        self.stdout.write(f'  - {FlashDeal.objects.count()} flash deals')

from django.db import models
from django.contrib.auth.models import User
import json


class Retailer(models.Model):
    """Represents a retailer/e-commerce platform (Amazon, Flipkart, etc.)"""
    name = models.CharField(max_length=100, unique=True)
    base_url = models.URLField()
    trust_score = models.IntegerField(
        default=5,
        help_text="Trust score from 1-10"
    )
    logo_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-trust_score']
    
    def __str__(self):
        return f"{self.name} (Trust: {self.trust_score}/10)"


class Category(models.Model):
    """Product categories for sidebar navigation"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class name")
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='children'
    )
    order = models.IntegerField(default=0)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """Core product model - normalized across retailers"""
    name = models.CharField(max_length=500)
    normalized_search_key = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="Lowercase, normalized key for matching across sites"
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='products'
    )
    specifications = models.JSONField(default=dict, blank=True)
    image_url = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True)
    
    # Metadata for lazy loading logic
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Stats for display
    total_views = models.IntegerField(default=0)
    units_sold_estimate = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['normalized_search_key']),
            models.Index(fields=['last_updated']),
        ]
    
    def __str__(self):
        return self.name[:100]
    
    @property
    def best_price(self):
        """Get the lowest current price across all retailers"""
        listing = self.listings.order_by('current_price').first()
        return listing.current_price if listing else None
    
    @property
    def best_retailer(self):
        """Get the retailer with the lowest price"""
        listing = self.listings.order_by('current_price').first()
        return listing.retailer if listing else None


class PriceListing(models.Model):
    """Links a product to a specific retailer with pricing info"""
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        related_name='listings'
    )
    retailer = models.ForeignKey(
        Retailer, 
        on_delete=models.CASCADE,
        related_name='listings'
    )
    current_price = models.DecimalField(max_digits=12, decimal_places=2)
    original_price = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="MRP/Original price before discount"
    )
    product_url = models.URLField(max_length=2000)
    in_stock = models.BooleanField(default=True)
    
    # Additional metadata
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    review_count = models.IntegerField(default=0)
    seller_name = models.CharField(max_length=200, blank=True)
    
    last_checked = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('product', 'retailer')
        ordering = ['current_price']
    
    def __str__(self):
        return f"{self.product.name[:50]} @ {self.retailer.name}: ₹{self.current_price}"
    
    @property
    def discount_percentage(self):
        if self.original_price and self.original_price > self.current_price:
            return int(((self.original_price - self.current_price) / self.original_price) * 100)
        return 0


class PriceHistory(models.Model):
    """Historical price tracking for predictions"""
    listing = models.ForeignKey(
        PriceListing, 
        on_delete=models.CASCADE,
        related_name='history'
    )
    price = models.DecimalField(max_digits=12, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Price histories"
        indexes = [
            models.Index(fields=['listing', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.listing.product.name[:30]} - ₹{self.price} @ {self.timestamp}"


class Alert(models.Model):
    """User price alerts"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('triggered', 'Triggered'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='alerts',
        null=True,
        blank=True
    )
    email = models.EmailField(help_text="Email for notification")
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    target_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Alert: {self.product.name[:30]} @ ₹{self.target_price}"


class FlashDeal(models.Model):
    """Special time-limited deals for homepage"""
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE,
        related_name='flash_deals'
    )
    deal_price = models.DecimalField(max_digits=12, decimal_places=2)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0, help_text="Higher = shown first")
    
    class Meta:
        ordering = ['-priority', 'end_time']
    
    def __str__(self):
        return f"Flash: {self.product.name[:30]} - ₹{self.deal_price}"

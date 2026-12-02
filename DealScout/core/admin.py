from django.contrib import admin
from .models import Retailer, Category, Product, PriceListing, PriceHistory, Alert, FlashDeal


@admin.register(Retailer)
class RetailerAdmin(admin.ModelAdmin):
    list_display = ['name', 'trust_score', 'is_active', 'created_at']
    list_filter = ['is_active', 'trust_score']
    search_fields = ['name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'order']
    list_filter = ['parent']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'best_price', 'total_views', 'last_updated']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'normalized_search_key']
    readonly_fields = ['last_updated', 'created_at']


@admin.register(PriceListing)
class PriceListingAdmin(admin.ModelAdmin):
    list_display = ['product', 'retailer', 'current_price', 'original_price', 'in_stock', 'last_checked']
    list_filter = ['retailer', 'in_stock']
    search_fields = ['product__name']


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ['listing', 'price', 'timestamp']
    list_filter = ['timestamp']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['product', 'email', 'target_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['email', 'product__name']


@admin.register(FlashDeal)
class FlashDealAdmin(admin.ModelAdmin):
    list_display = ['product', 'deal_price', 'start_time', 'end_time', 'is_active', 'priority']
    list_filter = ['is_active', 'start_time']
    search_fields = ['product__name']

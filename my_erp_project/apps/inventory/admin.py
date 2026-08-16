from django.contrib import admin
from .models import Product, Warehouse, StockLevel, StockBatch, StockMovement, ProductCategory


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent']
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'category', 'unit_price', 'cost_price', 'reorder_threshold', 'is_active']
    list_filter = ['category', 'is_active', 'unit_of_measure']
    search_fields = ['sku', 'name', 'barcode']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'is_active']
    search_fields = ['code', 'name']


@admin.register(StockLevel)
class StockLevelAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'quantity']
    list_filter = ['warehouse']


@admin.register(StockBatch)
class StockBatchAdmin(admin.ModelAdmin):
    list_display = ['batch_number', 'product', 'warehouse', 'quantity', 'unit_cost', 'expiry_date']
    list_filter = ['warehouse']


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'movement_type', 'quantity', 'created_at']
    list_filter = ['movement_type', 'warehouse']

from django.db.models import Sum, Count, Q, F
from decimal import Decimal
from .models import Product, Warehouse, StockLevel, StockBatch, StockMovement, ProductCategory


def get_active_products(search=None, category_id=None):
    """Get active products with optional search and category filter."""
    qs = Product.objects.filter(is_active=True).select_related('category')
    if search:
        qs = qs.filter(
            Q(name__icontains=search) | Q(sku__icontains=search) | Q(barcode__icontains=search)
        )
    if category_id:
        qs = qs.filter(category_id=category_id)
    return qs.order_by('name')


def get_low_stock_products(warehouse_id=None):
    """Get products at or below reorder threshold."""
    qs = Product.objects.filter(is_active=True).annotate(
        stock_qty=Sum('stock_levels__quantity', filter=Q(stock_levels__is_deleted=False))
    ).filter(
        stock_qty__lte=F('reorder_threshold')
    )
    if warehouse_id:
        qs = qs.filter(stock_levels__warehouse_id=warehouse_id)
    return qs.distinct()


def get_stock_summary(warehouse_id=None):
    """Get stock summary for dashboard."""
    qs = StockLevel.objects.filter(is_deleted=False).select_related('product', 'warehouse')
    if warehouse_id:
        qs = qs.filter(warehouse_id=warehouse_id)
    
    return qs.values(
        'product__sku', 'product__name', 'warehouse__code', 'warehouse__name'
    ).annotate(
        total_quantity=Sum('quantity')
    ).order_by('product__name')


def get_stock_movements(product_id=None, warehouse_id=None, movement_type=None,
                         date_from=None, date_to=None):
    """Get filtered stock movements."""
    qs = StockMovement.objects.select_related('product', 'warehouse', 'batch')
    if product_id:
        qs = qs.filter(product_id=product_id)
    if warehouse_id:
        qs = qs.filter(warehouse_id=warehouse_id)
    if movement_type:
        qs = qs.filter(movement_type=movement_type)
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)
    return qs.order_by('-created_at')


def get_inventory_valuation(warehouse_id=None):
    """Calculate total inventory value by product."""
    qs = StockLevel.objects.filter(is_deleted=False).select_related('product')
    if warehouse_id:
        qs = qs.filter(warehouse_id=warehouse_id)
    
    results = []
    for stock in qs:
        value = stock.quantity * stock.product.cost_price
        results.append({
            'product_sku': stock.product.sku,
            'product_name': stock.product.name,
            'product_id': str(stock.product.pk),
            'warehouse_code': stock.warehouse.code,
            'warehouse_name': stock.warehouse.name,
            'warehouse_id': str(stock.warehouse.pk),
            'quantity': float(stock.quantity),
            'cost_price': float(stock.product.cost_price),
            'value': float(value),
        })
    
    return results


def get_expiry_report(warehouse_id=None, days_until_expiry=30):
    """Get products approaching expiry."""
    from django.utils import timezone
    cutoff = timezone.now().date() + timezone.timedelta(days=days_until_expiry)
    
    qs = StockBatch.objects.filter(
        expiry_date__isnull=False,
        expiry_date__lte=cutoff,
        quantity__gt=0,
        is_deleted=False,
    ).select_related('product', 'warehouse')
    
    if warehouse_id:
        qs = qs.filter(warehouse_id=warehouse_id)
    
    return qs.order_by('expiry_date')

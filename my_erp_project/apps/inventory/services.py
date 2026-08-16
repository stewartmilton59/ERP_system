from django.db import transaction
from django.db.models import F
from decimal import Decimal
from django.core.exceptions import ValidationError
from .models import Product, Warehouse, StockLevel, StockBatch, StockMovement
from apps.core.models import AuditLog


@transaction.atomic
def receive_stock(product_id, warehouse_id, quantity, unit_cost,
                  batch_number=None, manufacture_date=None, expiry_date=None,
                  actor=None, notes=''):
    """Receive stock into inventory with batch tracking."""
    product = Product.objects.select_for_update().get(pk=product_id)
    warehouse = Warehouse.objects.get(pk=warehouse_id)
    
    if quantity <= 0:
        raise ValidationError('Quantity must be positive.')
    
    stock_level, created = StockLevel.objects.select_for_update().get_or_create(
        product=product, warehouse=warehouse,
        defaults={'quantity': Decimal('0.00')}
    )
    
    stock_level.quantity = F('quantity') + Decimal(str(quantity))
    stock_level.save(update_fields=['quantity'])
    stock_level.refresh_from_db()
    
    batch = None
    if batch_number:
        batch, _ = StockBatch.objects.get_or_create(
            product=product, warehouse=warehouse, batch_number=batch_number,
            defaults={
                'quantity': Decimal(str(quantity)),
                'unit_cost': Decimal(str(unit_cost)),
                'manufacture_date': manufacture_date,
                'expiry_date': expiry_date,
            }
        )
        if not _:
            batch.quantity = F('quantity') + Decimal(str(quantity))
            batch.save(update_fields=['quantity'])
    
    StockMovement.objects.create(
        product=product, warehouse=warehouse,
        movement_type='RECEIPT',
        quantity=Decimal(str(quantity)),
        unit_cost=Decimal(str(unit_cost)),
        batch=batch,
        reference=f"Receipt by {actor}" if actor else '',
        notes=notes,
    )
    
    AuditLog.objects.create(
        actor=actor, action='RECEIVE_STOCK', model_name='StockLevel',
        object_id=str(stock_level.pk),
        new_state={'quantity': str(stock_level.quantity), 'product': product.sku},
    )
    
    return stock_level


@transaction.atomic
def adjust_stock(product_id, warehouse_id, new_quantity, reason, actor=None):
    """Manually adjust stock level (requires business reason)."""
    product = Product.objects.get(pk=product_id)
    warehouse = Warehouse.objects.get(pk=warehouse_id)
    
    stock_level = StockLevel.objects.select_for_update().get(
        product=product, warehouse=warehouse
    )
    
    old_quantity = stock_level.quantity
    adjustment = Decimal(str(new_quantity)) - old_quantity
    
    stock_level.quantity = Decimal(str(new_quantity))
    stock_level.save(update_fields=['quantity'])
    
    if adjustment != 0:
        StockMovement.objects.create(
            product=product, warehouse=warehouse,
            movement_type='ADJUSTMENT',
            quantity=adjustment,
            reference=f"Adjustment by {actor}",
            notes=reason,
        )
    
    AuditLog.objects.create(
        actor=actor, action='ADJUST_STOCK', model_name='StockLevel',
        object_id=str(stock_level.pk),
        previous_state={'quantity': str(old_quantity)},
        new_state={'quantity': str(new_quantity)},
        business_reason=reason,
    )
    
    return stock_level


@transaction.atomic
def deduct_stock_for_sale(product_id, warehouse_id, quantity, unit_cost,
                          invoice_reference='', actor=None):
    """Atomically deduct stock for a sale with row-level locking."""
    product = Product.objects.select_for_update().get(pk=product_id)
    
    stock_level = StockLevel.objects.select_for_update().get(
        product=product, warehouse_id=warehouse_id
    )
    
    if stock_level.quantity < Decimal(str(quantity)):
        raise ValidationError(
            f'Insufficient stock for {product.sku}. Available: {stock_level.quantity}, Requested: {quantity}'
        )
    
    stock_level.quantity = F('quantity') - Decimal(str(quantity))
    stock_level.save(update_fields=['quantity'])
    stock_level.refresh_from_db()
    
    # FIFO batch deduction
    batches = StockBatch.objects.filter(
        product=product, warehouse_id=warehouse_id, quantity__gt=0
    ).order_by('expiry_date', 'created_at')
    
    remaining = Decimal(str(quantity))
    for batch in batches:
        if remaining <= 0:
            break
        deduct = min(batch.quantity, remaining)
        batch.quantity = F('quantity') - deduct
        batch.save(update_fields=['quantity'])
        remaining -= deduct
    
    StockMovement.objects.create(
        product=product, warehouse_id=warehouse_id,
        movement_type='SALE',
        quantity=Decimal(str(quantity)),
        unit_cost=Decimal(str(unit_cost)),
        reference=invoice_reference,
    )
    
    return stock_level


@transaction.atomic
def transfer_stock(product_id, from_warehouse_id, to_warehouse_id, quantity,
                   reason='', actor=None):
    """Transfer stock between warehouses."""
    product = Product.objects.get(pk=product_id)
    
    source_stock = StockLevel.objects.select_for_update().get(
        product=product, warehouse_id=from_warehouse_id
    )
    
    if source_stock.quantity < Decimal(str(quantity)):
        raise ValidationError(
            f'Insufficient stock at source warehouse. Available: {source_stock.quantity}'
        )
    
    source_stock.quantity = F('quantity') - Decimal(str(quantity))
    source_stock.save(update_fields=['quantity'])
    
    dest_stock, _ = StockLevel.objects.select_for_update().get_or_create(
        product=product, warehouse_id=to_warehouse_id,
        defaults={'quantity': Decimal('0.00')}
    )
    dest_stock.quantity = F('quantity') + Decimal(str(quantity))
    dest_stock.save(update_fields=['quantity'])
    
    StockMovement.objects.create(
        product=product, warehouse_id=from_warehouse_id,
        movement_type='TRANSFER', quantity=-Decimal(str(quantity)),
        reference=f"Transfer to {to_warehouse_id}", notes=reason,
    )
    StockMovement.objects.create(
        product=product, warehouse_id=to_warehouse_id,
        movement_type='TRANSFER', quantity=Decimal(str(quantity)),
        reference=f"Transfer from {from_warehouse_id}", notes=reason,
    )
    
    return source_stock, dest_stock


def get_product_stock(product_id, warehouse_id=None):
    """Get current stock for a product, optionally filtered by warehouse."""
    from django.db.models import Sum
    qs = StockLevel.objects.filter(product_id=product_id, is_deleted=False)
    if warehouse_id:
        qs = qs.filter(warehouse_id=warehouse_id)
    result = qs.aggregate(total=Sum('quantity'))
    return result['total'] or Decimal('0.00')

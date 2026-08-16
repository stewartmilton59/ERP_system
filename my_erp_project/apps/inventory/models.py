from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.core.models import BaseModel
from apps.core.managers import SoftDeleteManager


class ProductCategory(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default='')
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='children'
    )
    
    class Meta:
        verbose_name_plural = 'Product Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(BaseModel):
    sku = models.CharField(max_length=50, unique=True, db_index=True)
    barcode = models.CharField(max_length=100, blank=True, default='', db_index=True)
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, default='')
    category = models.ForeignKey(
        ProductCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='products'
    )
    unit_of_measure = models.CharField(
        max_length=20, default='PCS',
        choices=[
            ('PCS', 'Pieces'), ('KG', 'Kilograms'), ('L', 'Liters'),
            ('M', 'Meters'), ('BOX', 'Boxes'), ('PACK', 'Packs'),
        ]
    )
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))]
    )
    cost_price = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    reorder_threshold = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True, db_index=True)
    tax_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('0.00'),
        help_text='Tax rate as percentage (e.g., 15.00 for 15%)'
    )
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    
    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['sku', 'is_active']),
            models.Index(fields=['barcode']),
        ]
    
    def __str__(self):
        return f"{self.sku} - {self.name}"
    
    @property
    def total_stock(self):
        from django.db.models import Sum
        result = StockLevel.objects.filter(
            product=self, is_deleted=False
        ).aggregate(total=Sum('quantity'))
        return result['total'] or 0
    
    @property
    def needs_reorder(self):
        return self.total_stock <= self.reorder_threshold


class Warehouse(BaseModel):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    address = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    manager = models.ForeignKey(
        'authentication.User', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='managed_warehouses'
    )
    
    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class StockLevel(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_levels')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='stock_levels')
    quantity = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    
    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        unique_together = ['product', 'warehouse']
        ordering = ['warehouse', 'product__sku']
    
    def __str__(self):
        return f"{self.product.sku} @ {self.warehouse.code}: {self.quantity}"


class StockBatch(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='batches')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='batches')
    batch_number = models.CharField(max_length=50, db_index=True)
    quantity = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0.00')
    )
    unit_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0.00')
    )
    manufacture_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    
    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ['batch_number']
        indexes = [
            models.Index(fields=['product', 'warehouse']),
        ]
    
    def __str__(self):
        return f"Batch {self.batch_number}: {self.product.sku} ({self.quantity})"


class StockMovement(BaseModel):
    MOVEMENT_TYPES = [
        ('RECEIPT', 'Receipt'),
        ('SALE', 'Sale'),
        ('ADJUSTMENT', 'Adjustment'),
        ('TRANSFER', 'Transfer'),
        ('RETURN', 'Return'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='movements')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=15, choices=MOVEMENT_TYPES, db_index=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    batch = models.ForeignKey(
        StockBatch, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='movements'
    )
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    reference = models.CharField(max_length=200, blank=True, default='')
    notes = models.TextField(blank=True, default='')
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product', 'movement_type', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_movement_type_display()}: {self.product.sku} ({self.quantity}) @ {self.warehouse.code}"

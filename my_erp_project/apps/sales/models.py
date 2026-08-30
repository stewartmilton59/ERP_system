from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.core.models import BaseModel


class Customer(BaseModel):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, default='')
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class PaymentMode(BaseModel):
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class POSTerminalSession(BaseModel):
    terminal_id = models.CharField(max_length=50, db_index=True)
    cashier = models.ForeignKey(
        'authentication.User', on_delete=models.PROTECT, related_name='terminal_sessions'
    )
    warehouse = models.ForeignKey(
        'inventory.Warehouse', on_delete=models.PROTECT, related_name='terminal_sessions'
    )
    opening_balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    expected_balance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    discrepancy = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(
        max_length=10, choices=[('OPEN', 'Open'), ('CLOSED', 'Closed')],
        default='OPEN', db_index=True
    )
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-opened_at']
        indexes = [
            models.Index(fields=['cashier', 'status']),
        ]
    
    def __str__(self):
        return f"Terminal {self.terminal_id} - {self.cashier} ({self.get_status_display()})"
    
    @property
    def total_sales(self):
        from django.db.models import Sum
        return Invoice.objects.filter(
            terminal_session=self, status='PAID'
        ).aggregate(total=Sum('grand_total'))['total'] or Decimal('0.00')


class Invoice(BaseModel):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent'),
        ('PAID', 'Paid'),
        ('PARTIAL', 'Partially Paid'),
        ('OVERDUE', 'Overdue'),
        ('VOIDED', 'Voided'),
    ]
    PAYMENT_TYPES = [
        ('CASH', 'Cash'),
        ('CREDIT', 'Credit'),
        ('CARD', 'Card'),
        ('MOBILE', 'Mobile Payment'),
        ('MIXED', 'Mixed'),
    ]
    
    invoice_number = models.CharField(max_length=50, unique=True, db_index=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, null=True, blank=True,
        related_name='invoices'
    )
    warehouse = models.ForeignKey(
        'inventory.Warehouse', on_delete=models.PROTECT, related_name='invoices'
    )
    terminal_session = models.ForeignKey(
        POSTerminalSession, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='invoices'
    )
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPES, default='CASH')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='DRAFT', db_index=True)
    
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default='')
    
    created_by = models.ForeignKey(
        'authentication.User', on_delete=models.PROTECT, related_name='created_invoices'
    )
    posted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['customer', 'status']),
        ]
    
    def __str__(self):
        return f"INV-{self.invoice_number} ({self.get_status_display()})"
    
    @property
    def balance_due(self):
        return self.grand_total - self.amount_paid
    
    @property
    def is_fully_paid(self):
        return self.amount_paid >= self.grand_total
    
    def recalculate_totals(self):
        items = self.items.all()
        self.subtotal = sum(item.total_price for item in items)
        self.tax_amount = sum(item.tax_amount for item in items)
        self.grand_total = self.subtotal - self.discount_amount + self.tax_amount
        self.save(update_fields=['subtotal', 'tax_amount', 'grand_total'])


class InvoiceItem(BaseModel):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(
        'inventory.Product', on_delete=models.PROTECT, related_name='invoice_items'
    )
    product_name = models.CharField(max_length=255, blank=True, default='')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'))
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    total_price = models.DecimalField(max_digits=14, decimal_places=2)
    cost_price_at_sale = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0.00'),
        help_text='Historical cost at time of sale for COGS calculation'
    )
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.product_name or self.product}: {self.quantity} @ {self.unit_price}"
    
    def save(self, *args, **kwargs):
        if not self.product_name:
            self.product_name = self.product.name
        self.total_price = (self.quantity * self.unit_price) - self.discount
        self.tax_amount = self.total_price * (self.tax_rate / Decimal('100'))
        super().save(*args, **kwargs)


class InvoicePayment(BaseModel):
    """A single payment received against an invoice (cash or credit collection)."""
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name='payments'
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    payment_date = models.DateField(db_index=True)
    payment_mode = models.ForeignKey(
        PaymentMode, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='invoice_payments'
    )
    payment_type = models.CharField(max_length=10, choices=Invoice.PAYMENT_TYPES, default='CASH')
    reference = models.CharField(max_length=200, blank=True, default='')
    notes = models.TextField(blank=True, default='')
    recorded_by = models.ForeignKey(
        'authentication.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='recorded_payments'
    )

    class Meta:
        ordering = ['-payment_date', '-created_at']
        indexes = [
            models.Index(fields=['payment_date']),
            models.Index(fields=['invoice', 'payment_date']),
        ]

    def __str__(self):
        return f"Payment {self.amount} for {self.invoice} on {self.payment_date}"


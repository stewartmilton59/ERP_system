from django.contrib import admin
from .models import Customer, PaymentMode, POSTerminalSession, Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'unit_price', 'discount', 'tax_amount', 'total_price', 'cost_price_at_sale']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'phone', 'is_active']
    search_fields = ['first_name', 'last_name', 'email']


@admin.register(PaymentMode)
class PaymentModeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active']


@admin.register(POSTerminalSession)
class POSTerminalSessionAdmin(admin.ModelAdmin):
    list_display = ['terminal_id', 'cashier', 'warehouse', 'opening_balance', 'status', 'opened_at']
    list_filter = ['status']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'customer', 'warehouse', 'payment_type', 'grand_total', 'status', 'created_at']
    list_filter = ['status', 'payment_type']
    search_fields = ['invoice_number']
    inlines = [InvoiceItemInline]

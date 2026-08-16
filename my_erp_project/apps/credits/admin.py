from django.contrib import admin
from .models import CustomerCreditAccount, CreditTransaction


@admin.register(CustomerCreditAccount)
class CustomerCreditAccountAdmin(admin.ModelAdmin):
    list_display = ['customer', 'credit_limit', 'outstanding_balance', 'payment_terms_days', 'is_locked']
    list_filter = ['is_active', 'is_locked']
    search_fields = ['customer__first_name', 'customer__last_name']


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    list_display = ['credit_account', 'transaction_type', 'amount', 'balance_after', 'reference', 'created_at']
    list_filter = ['transaction_type']
    readonly_fields = ['credit_account', 'transaction_type', 'amount', 'balance_after', 'reference', 'posted_by']

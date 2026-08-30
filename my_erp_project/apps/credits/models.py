from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from apps.core.models import BaseModel


class CustomerCreditAccount(BaseModel):
    customer = models.OneToOneField(
        'sales.Customer', on_delete=models.PROTECT, related_name='credit_account'
    )
    credit_limit = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    outstanding_balance = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0.00')
    )
    payment_terms_days = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)
    is_locked = models.BooleanField(default=False)
    locked_reason = models.TextField(blank=True, default='')
    approved_by = models.ForeignKey(
        'authentication.User', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='approved_credits'
    )

    class Meta:
        ordering = ['-outstanding_balance']

    def __str__(self):
        return f"{self.customer} - Credit: {self.outstanding_balance}/{self.credit_limit}"

    @property
    def available_credit(self):
        return self.credit_limit - self.outstanding_balance

    @property
    def credit_utilization_pct(self):
        if self.credit_limit == 0:
            return Decimal('0')
        return (self.outstanding_balance / self.credit_limit) * Decimal('100')

    @property
    def is_over_limit(self):
        return self.outstanding_balance > self.credit_limit


class CreditTransaction(BaseModel):
    TRANSACTION_TYPES = [
        ('DEBIT', 'Debit (Sale on Credit)'),
        ('CREDIT', 'Credit (Payment Received)'),
        ('ADJUSTMENT', 'Adjustment'),
        ('WRITEOFF', 'Write-Off'),
    ]

    credit_account = models.ForeignKey(
        CustomerCreditAccount, on_delete=models.CASCADE, related_name='transactions'
    )
    transaction_type = models.CharField(max_length=12, choices=TRANSACTION_TYPES, db_index=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    balance_after = models.DecimalField(max_digits=14, decimal_places=2)
    reference = models.CharField(max_length=200, blank=True, default='')
    description = models.TextField(blank=True, default='')
    related_invoice = models.ForeignKey(
        'sales.Invoice', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='credit_transactions'
    )
    posted_by = models.ForeignKey(
        'authentication.User', on_delete=models.SET_NULL,
        null=True, blank=True
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['credit_account', '-created_at']),
            models.Index(fields=['transaction_type']),
        ]

    def __str__(self):
        return f"{self.get_transaction_type_display()}: {self.amount} for {self.credit_account.customer}"

    @property
    def is_debit(self):
        return self.transaction_type in ('DEBIT', 'ADJUSTMENT')

    def save(self, *args, **kwargs):
        if self._state.adding:
            account = self.credit_account
            if self.transaction_type == 'DEBIT':
                account.outstanding_balance += self.amount
            elif self.transaction_type == 'CREDIT':
                account.outstanding_balance -= self.amount
            elif self.transaction_type == 'ADJUSTMENT':
                account.outstanding_balance += self.amount
            elif self.transaction_type == 'WRITEOFF':
                account.outstanding_balance -= self.amount
            account.save(update_fields=['outstanding_balance'])
        self.balance_after = self.credit_account.outstanding_balance
        super().save(*args, **kwargs)

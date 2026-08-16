from django.db import models
from django.core.exceptions import ValidationError
from apps.core.models import BaseModel


class Account(BaseModel):
    """Chart of Accounts - hierarchical account structure."""

    ACCOUNT_TYPES = [
        ('ASSET', 'Asset'),
        ('LIABILITY', 'Liability'),
        ('EQUITY', 'Equity'),
        ('REVENUE', 'Revenue'),
        ('EXPENSE', 'Expense'),
    ]

    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES, db_index=True)
    description = models.TextField(blank=True, default='')
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='children'
    )
    is_active = models.BooleanField(default=True)
    is_system_account = models.BooleanField(default=False)

    objects = models.Manager()

    class Meta:
        ordering = ['code']
        indexes = [
            models.Index(fields=['account_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def full_code(self):
        if self.parent:
            return f"{self.parent.full_code}.{self.code}"
        return self.code


class JournalEntry(BaseModel):
    """Financial transaction container - must always balance (debits == credits)."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('POSTED', 'Posted'),
        ('VOIDED', 'Voided'),
    ]

    entry_number = models.CharField(max_length=50, unique=True, db_index=True)
    date = models.DateField(db_index=True)
    description = models.CharField(max_length=500)
    reference = models.CharField(max_length=200, blank=True, default='')
    source_app = models.CharField(max_length=50, blank=True, default='')
    source_object_id = models.CharField(max_length=100, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='DRAFT', db_index=True)
    posted_by = models.ForeignKey(
        'authentication.User', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='posted_journals'
    )
    posted_at = models.DateTimeField(null=True, blank=True)
    is_reversal = models.BooleanField(default=False)
    reversed_by = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reversals'
    )

    objects = models.Manager()

    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['status', 'date']),
            models.Index(fields=['source_app', 'source_object_id']),
        ]

    def __str__(self):
        return f"JE-{self.entry_number} ({self.get_status_display()})"

    def clean(self):
        total_debit = sum(item.debit for item in self.items.all())
        total_credit = sum(item.credit for item in self.items.all())
        if total_debit != total_credit:
            raise ValidationError(
                f'Journal entry does not balance. Debits: {total_debit}, Credits: {total_credit}'
            )
        if total_debit == 0 and total_credit == 0:
            raise ValidationError('Journal entry must have at least one debit and one credit.')

    @property
    def total_debit(self):
        return sum(item.debit for item in self.items.all())

    @property
    def total_credit(self):
        return sum(item.credit for item in self.items.all())

    @property
    def is_balanced(self):
        return self.total_debit == self.total_credit and self.total_debit > 0


class JournalItem(BaseModel):
    """Individual debit or credit line in a journal entry."""

    entry = models.ForeignKey(JournalEntry, on_delete=models.CASCADE, related_name='items')
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='journal_items')
    debit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    credit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    description = models.CharField(max_length=500, blank=True, default='')

    objects = models.Manager()

    class Meta:
        ordering = ['entry', 'account__code']
        indexes = [
            models.Index(fields=['account', 'entry']),
        ]

    def __str__(self):
        side = 'Dr' if self.debit > 0 else 'Cr'
        amount = self.debit if self.debit > 0 else self.credit
        return f"{side} {self.account}: {amount}"

    def clean(self):
        if self.debit > 0 and self.credit > 0:
            raise ValidationError('A journal item cannot have both debit and credit amounts.')
        if self.debit < 0 or self.credit < 0:
            raise ValidationError('Debit and credit amounts must be non-negative.')
        if self.debit == 0 and self.credit == 0:
            raise ValidationError('Either debit or credit must be greater than zero.')

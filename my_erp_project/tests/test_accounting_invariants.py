from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from apps.accounting.models import Account, JournalEntry, JournalItem
from apps.accounting.services import post_journal_entry
from django.utils import timezone

User = get_user_model()


class FinancialInvariantTest(TestCase):
    """Test mandatory financial invariants from the architecture document."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='accountant', password='testpass123', role='ACCOUNTANT'
        )
        self.cash = Account.objects.create(code='1000', name='Cash', account_type='ASSET', is_active=True)
        self.bank = Account.objects.create(code='1100', name='Bank', account_type='ASSET', is_active=True)
        self.revenue = Account.objects.create(code='4000', name='Revenue', account_type='REVENUE', is_active=True)
        self.expense = Account.objects.create(code='5000', name='COGS', account_type='EXPENSE', is_active=True)
        self.inventory = Account.objects.create(code='1200', name='Inventory', account_type='ASSET', is_active=True)

    def test_debits_equals_credits_for_every_posted_entry(self):
        entries_data = [
            [
                {'account_id': self.cash.pk, 'debit': 150.50, 'credit': 0},
                {'account_id': self.revenue.pk, 'debit': 0, 'credit': 150.50},
            ],
            [
                {'account_id': self.expense.pk, 'debit': 80.00, 'credit': 0},
                {'account_id': self.inventory.pk, 'debit': 0, 'credit': 80.00},
            ],
            [
                {'account_id': self.bank.pk, 'debit': 1000, 'credit': 0},
                {'account_id': self.cash.pk, 'debit': 0, 'credit': 500},
                {'account_id': self.revenue.pk, 'debit': 0, 'credit': 500},
            ],
        ]

        for items in entries_data:
            entry = post_journal_entry(
                items_data=items,
                description='Invariant test',
                date=timezone.now().date(),
                actor=self.user,
            )
            self.assertEqual(
                entry.total_debit, entry.total_credit,
                f"Entry {entry.entry_number}: Debits {entry.total_debit} != Credits {entry.total_credit}"
            )
            self.assertTrue(
                JournalItem.objects.filter(entry=entry).exclude(debit=0).exists() or
                JournalItem.objects.filter(entry=entry).exclude(credit=0).exists()
            )

    def test_journal_items_must_have_amount(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            item = JournalItem(
                entry_id=1, account_id=self.cash.pk, debit=0, credit=0
            )
            item.full_clean()

    def test_journal_items_cannot_be_negative(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            item = JournalItem(
                entry_id=1, account_id=self.cash.pk, debit=-100, credit=0
            )
            item.full_clean()

    def test_journal_item_cannot_have_both_debit_and_credit(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            item = JournalItem(
                entry_id=1, account_id=self.cash.pk, debit=100, credit=100
            )
            item.full_clean()
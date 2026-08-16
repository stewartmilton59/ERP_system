from django.test import TestCase, TransactionTestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from apps.accounting.models import Account, JournalEntry, JournalItem
from apps.accounting.services import post_journal_entry, reverse_journal_entry, get_account_balance
from django.utils import timezone

User = get_user_model()


class AccountModelTest(TestCase):
    def setUp(self):
        self.asset = Account.objects.create(
            code='1000', name='Cash', account_type='ASSET', is_active=True
        )
        self.revenue = Account.objects.create(
            code='4000', name='Sales Revenue', account_type='REVENUE', is_active=True
        )

    def test_account_str(self):
        self.assertEqual(str(self.asset), '1000 - Cash')

    def test_account_type_choices(self):
        self.assertEqual(self.asset.account_type, 'ASSET')
        self.assertEqual(self.revenue.account_type, 'REVENUE')


class JournalEntryTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123', role='ACCOUNTANT'
        )
        self.cash = Account.objects.create(
            code='1000', name='Cash', account_type='ASSET', is_active=True
        )
        self.revenue = Account.objects.create(
            code='4000', name='Sales Revenue', account_type='REVENUE', is_active=True
        )

    def test_post_balanced_journal(self):
        entry = post_journal_entry(
            items_data=[
                {'account_id': self.cash.pk, 'debit': 100, 'credit': 0, 'description': 'Cash received'},
                {'account_id': self.revenue.pk, 'debit': 0, 'credit': 100, 'description': 'Revenue'},
            ],
            description='Test sale',
            date=timezone.now().date(),
            actor=self.user,
        )
        self.assertEqual(entry.status, 'POSTED')
        self.assertEqual(entry.total_debit, Decimal('100.00'))
        self.assertEqual(entry.total_credit, Decimal('100.00'))
        self.assertTrue(entry.is_balanced)

    def test_unbalanced_journal_fails(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            post_journal_entry(
                items_data=[
                    {'account_id': self.cash.pk, 'debit': 100, 'credit': 0},
                    {'account_id': self.revenue.pk, 'debit': 0, 'credit': 50},
                ],
                description='Unbalanced test',
                date=timezone.now().date(),
                actor=self.user,
            )

    def test_account_balance(self):
        post_journal_entry(
            items_data=[
                {'account_id': self.cash.pk, 'debit': 200, 'credit': 0},
                {'account_id': self.revenue.pk, 'debit': 0, 'credit': 200},
            ],
            description='Test',
            date=timezone.now().date(),
            actor=self.user,
        )
        balance = get_account_balance(self.cash)
        self.assertEqual(balance, Decimal('200.00'))

        revenue_balance = get_account_balance(self.revenue)
        self.assertEqual(revenue_balance, Decimal('200.00'))


class DoubleEntryInvariantTest(TransactionTestCase):
    """Test that all posted journal entries maintain debit == credit."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='invariant_user', password='testpass123', role='ACCOUNTANT'
        )
        self.account_a = Account.objects.create(
            code='A1', name='Account A', account_type='ASSET', is_active=True
        )
        self.account_b = Account.objects.create(
            code='B1', name='Account B', account_type='LIABILITY', is_active=True
        )

    def test_all_posted_entries_balance(self):
        entries_data = [
            ([{'account_id': self.account_a.pk, 'debit': 500, 'credit': 0},
              {'account_id': self.account_b.pk, 'debit': 0, 'credit': 500}], 'Test 1'),
            ([{'account_id': self.account_a.pk, 'debit': 250, 'credit': 0},
              {'account_id': self.account_b.pk, 'debit': 0, 'credit': 250}], 'Test 2'),
            ([{'account_id': self.account_a.pk, 'debit': 1000, 'credit': 0},
              {'account_id': self.account_b.pk, 'debit': 0, 'credit': 500},
              {'account_id': self.account_a.pk, 'debit': 0, 'credit': 500}], 'Test 3'),
        ]

        for items, desc in entries_data:
            entry = post_journal_entry(
                items_data=items, description=desc,
                date=timezone.now().date(), actor=self.user,
            )
            self.assertTrue(
                entry.is_balanced,
                f"Journal entry {entry.entry_number} is not balanced"
            )
            self.assertEqual(entry.total_debit, entry.total_credit)
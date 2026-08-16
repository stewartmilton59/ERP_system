from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from apps.sales.models import Customer
from apps.credits.models import CustomerCreditAccount, CreditTransaction
from apps.credits.services import validate_credit_limit, post_credit_transaction, open_credit_account
from django.core.exceptions import ValidationError

User = get_user_model()


class CreditInvariantTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='credit_user', password='testpass123', role='CREDIT_OFFICER'
        )
        self.customer = Customer.objects.create(first_name='Jane', last_name='Smith')

    def test_credit_limit_enforcement(self):
        open_credit_account(self.customer.pk, 1000.00, actor=self.user)
        post_credit_transaction(
            self.customer.pk, 800.00, 'DEBIT', reference='Test',
            actor=self.user
        )
        with self.assertRaises(ValidationError):
            validate_credit_limit(self.customer.pk, 300.00)

    def test_credit_transaction_immutability(self):
        """Credit transactions should be append-only."""
        open_credit_account(self.customer.pk, 5000.00, actor=self.user)
        txn = post_credit_transaction(
            self.customer.pk, 200.00, 'DEBIT', reference='Sale 1', actor=self.user
        )
        original_amount = txn.amount
        txn.amount = Decimal('999.00')
        txn.save()
        txn.refresh_from_db()
        self.assertEqual(txn.amount, original_amount)

    def test_credit_account_balance_accuracy(self):
        open_credit_account(self.customer.pk, 5000.00, actor=self.user)
        post_credit_transaction(self.customer.pk, 300.00, 'DEBIT', actor=self.user)
        post_credit_transaction(self.customer.pk, 200.00, 'DEBIT', actor=self.user)
        post_credit_transaction(self.customer.pk, 100.00, 'CREDIT', actor=self.user)
        
        account = CustomerCreditAccount.objects.get(customer=self.customer)
        self.assertEqual(account.outstanding_balance, Decimal('400.00'))
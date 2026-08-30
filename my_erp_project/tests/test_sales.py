from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from django.core.exceptions import ValidationError
from apps.inventory.models import Product, Warehouse, StockLevel
from apps.inventory.services import receive_stock
from apps.sales.models import Customer, Invoice
from apps.sales.services import generate_invoice_number, post_credit_sale, post_cash_sale

User = get_user_model()


class InvoiceNumberTest(TestCase):
    def test_generate_unique_invoice_numbers(self):
        num1 = generate_invoice_number()
        num2 = generate_invoice_number()
        self.assertNotEqual(num1, num2)
        self.assertTrue(num1.startswith('INV-'))


class SalesWorkflowTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cashier', password='testpass123', role='CASHIER'
        )
        from apps.accounting.models import Account
        Account.objects.create(code='CASH_ACCOUNT', name='Cash', account_type='ASSET')
        Account.objects.create(code='REVENUE_ACCOUNT', name='Revenue', account_type='REVENUE')
        Account.objects.create(code='COGS_ACCOUNT', name='COGS', account_type='EXPENSE')
        Account.objects.create(code='INVENTORY_ACCOUNT', name='Inventory', account_type='ASSET')
        Account.objects.create(code='RECEIVABLE_ACCOUNT', name='Receivable', account_type='ASSET')
        Account.objects.create(code='TAX_PAYABLE_ACCOUNT', name='Tax Payable', account_type='LIABILITY')
        Account.objects.create(code='DISCOUNT_ACCOUNT', name='Discount Allowed', account_type='EXPENSE')
        self.warehouse = Warehouse.objects.create(code='WH01', name='Main')
        self.product = Product.objects.create(
            sku='P001', name='Widget', unit_price=Decimal('10.00'),
            cost_price=Decimal('6.00'), tax_rate=Decimal('15.00')
        )
        receive_stock(self.product.pk, self.warehouse.pk, 100, 6.00, actor=self.user)
        self.customer = Customer.objects.create(
            first_name='John', last_name='Doe', email='john@test.com'
        )

    def _invoice_data(self, payment_type='CASH'):
        return {
            'customer_id': self.customer.pk,
            'warehouse_id': self.warehouse.pk,
            'discount_amount': 0,
            'payment_type': payment_type,
            'notes': '',
        }

    def _item_data(self):
        return [{
            'product': self.product,
            'quantity': 2,
            'unit_price': 10.00,
            'discount': 0,
        }]

    def test_credit_sale_without_account_is_rolled_back(self):
        stock_before = StockLevel.objects.get(
            product=self.product, warehouse=self.warehouse
        ).quantity

        with self.assertRaises(ValidationError):
            post_credit_sale(self._invoice_data('CREDIT'), self._item_data(), self.user)

        self.assertEqual(Invoice.objects.count(), 0)
        stock_after = StockLevel.objects.get(
            product=self.product, warehouse=self.warehouse
        ).quantity
        self.assertEqual(stock_after, stock_before)

    def test_cash_sale_works(self):
        invoice = post_cash_sale(self._invoice_data(), self._item_data(), self.user)
        self.assertEqual(Invoice.objects.count(), 1)
        self.assertEqual(invoice.status, 'PAID')

    def test_credit_sale_over_limit_shows_friendly_message(self):
        from apps.credits.models import CustomerCreditAccount
        from django.test import Client

        CustomerCreditAccount.objects.create(
            customer=self.customer, credit_limit=Decimal('1.00'),
            payment_terms_days=30, is_active=True,
        )

        self.client = Client()
        self.client.force_login(self.user)

        grand_total = 2 * 10.00 * 1.15
        response = self.client.post('/sales/invoices/create/', {
            'customer_id': str(self.customer.pk),
            'warehouse_id': str(self.warehouse.pk),
            'discount_amount': 0,
            'payment_type': 'CREDIT',
            'notes': '',
            'items': '[{"product_id": "' + str(self.product.pk) + '", "quantity": 2, "unit_price": 10.00, "discount": 0}]',
        })

        self.assertContains(response, 'credit limit', msg_prefix='Should show friendly credit limit message')
        self.assertEqual(Invoice.objects.count(), 0)
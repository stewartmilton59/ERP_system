from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from apps.inventory.models import Product, Warehouse, StockLevel
from apps.inventory.services import receive_stock
from apps.sales.models import Customer
from apps.sales.services import generate_invoice_number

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
        self.warehouse = Warehouse.objects.create(code='WH01', name='Main')
        self.product = Product.objects.create(
            sku='P001', name='Widget', unit_price=Decimal('10.00'),
            cost_price=Decimal('6.00'), tax_rate=Decimal('15.00')
        )
        receive_stock(self.product.pk, self.warehouse.pk, 100, 6.00, actor=self.user)
        self.customer = Customer.objects.create(
            first_name='John', last_name='Doe', email='john@test.com'
        )
from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from apps.inventory.models import Product, Warehouse, StockLevel, StockBatch
from apps.inventory.services import receive_stock, adjust_stock, deduct_stock_for_sale, transfer_stock
from django.core.exceptions import ValidationError

User = get_user_model()


class InventoryServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='inv_user', password='testpass123', role='INVENTORY_OP'
        )
        self.product = Product.objects.create(
            sku='TEST001', name='Test Product', unit_price=Decimal('25.00'),
            cost_price=Decimal('15.00'), reorder_threshold=10
        )
        self.warehouse = Warehouse.objects.create(code='WH01', name='Main Warehouse')

    def test_receive_stock(self):
        stock = receive_stock(
            product_id=self.product.pk,
            warehouse_id=self.warehouse.pk,
            quantity=100,
            unit_cost=15.00,
            actor=self.user,
        )
        self.assertEqual(stock.quantity, Decimal('100.00'))

    def test_receive_stock_increases_level(self):
        receive_stock(self.product.pk, self.warehouse.pk, 50, 15.00, actor=self.user)
        receive_stock(self.product.pk, self.warehouse.pk, 30, 15.50, actor=self.user)
        stock = StockLevel.objects.get(product=self.product, warehouse=self.warehouse)
        self.assertEqual(stock.quantity, Decimal('80.00'))

    def test_adjust_stock(self):
        receive_stock(self.product.pk, self.warehouse.pk, 100, 15.00, actor=self.user)
        stock = adjust_stock(
            self.product.pk, self.warehouse.pk, 85.0,
            reason='Damaged goods', actor=self.user,
        )
        self.assertEqual(stock.quantity, Decimal('85'))

    def test_deduct_stock_success(self):
        receive_stock(self.product.pk, self.warehouse.pk, 100, 15.00, actor=self.user)
        stock = deduct_stock_for_sale(
            self.product.pk, self.warehouse.pk, 30, 15.00,
            invoice_reference='INV-TEST', actor=self.user,
        )
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, Decimal('70.00'))

    def test_deduct_insufficient_stock(self):
        receive_stock(self.product.pk, self.warehouse.pk, 10, 15.00, actor=self.user)
        with self.assertRaises(ValidationError):
            deduct_stock_for_sale(
                self.product.pk, self.warehouse.pk, 20, 15.00,
                actor=self.user,
            )

    def test_transfer_stock(self):
        receive_stock(self.product.pk, self.warehouse.pk, 100, 15.00, actor=self.user)
        wh2 = Warehouse.objects.create(code='WH02', name='Second Warehouse')
        source, dest = transfer_stock(
            self.product.pk, self.warehouse.pk, wh2.pk, 40,
            reason='Transfer', actor=self.user,
        )
        source.refresh_from_db()
        dest.refresh_from_db()
        self.assertEqual(source.quantity, Decimal('60.00'))
        self.assertEqual(dest.quantity, Decimal('40.00'))
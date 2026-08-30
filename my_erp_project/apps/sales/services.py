from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Invoice, InvoiceItem, POSTerminalSession, Customer, InvoicePayment
from apps.inventory.services import deduct_stock_for_sale
from apps.accounting.services import post_journal_entry
from apps.core.models import AuditLog


def generate_invoice_number():
    today = timezone.now().strftime('%Y%m%d')
    last = Invoice.objects.filter(
        invoice_number__startswith=f'INV-{today}'
    ).order_by('-invoice_number').first()
    if last:
        seq = int(last.invoice_number.split('-')[-1]) + 1
    else:
        seq = 1
    return f'INV-{today}-{seq:04d}'


def open_terminal_session(terminal_id, cashier, warehouse, opening_balance=Decimal('0.00')):
    """Open a new POS terminal session."""
    existing = POSTerminalSession.objects.filter(
        terminal_id=terminal_id, status='OPEN'
    ).first()
    if existing:
        raise ValidationError(f'Terminal {terminal_id} already has an open session.')
    
    session = POSTerminalSession.objects.create(
        terminal_id=terminal_id,
        cashier=cashier,
        warehouse=warehouse,
        opening_balance=opening_balance,
    )
    
    AuditLog.objects.create(
        actor=cashier, action='OPEN_TERMINAL', model_name='POSTerminalSession',
        object_id=str(session.pk),
        new_state={'terminal_id': terminal_id, 'opening_balance': str(opening_balance)},
    )
    return session


def close_terminal_session(session_id, closing_balance, actor):
    """Close a terminal session and calculate discrepancy."""
    session = POSTerminalSession.objects.select_for_update().get(pk=session_id)
    if session.status != 'OPEN':
        raise ValidationError('Session is not open.')
    
    expected = session.opening_balance + session.total_sales
    session.closing_balance = Decimal(str(closing_balance))
    session.expected_balance = expected
    session.discrepancy = Decimal(str(closing_balance)) - expected
    session.status = 'CLOSED'
    session.closed_at = timezone.now()
    session.save(update_fields=['closing_balance', 'expected_balance', 'discrepancy', 'status', 'closed_at'])
    
    AuditLog.objects.create(
        actor=actor, action='CLOSE_TERMINAL', model_name='POSTerminalSession',
        object_id=str(session.pk),
        new_state={'discrepancy': str(session.discrepancy)},
    )
    return session


@transaction.atomic
def post_cash_sale(invoice_data, items_data, actor, terminal_session_id=None):
    """
    Post a cash sale: create invoice, deduct stock, post accounting journal.
    invoice_data: dict with customer_id (optional), warehouse_id, discount_amount, payment_type, notes
    items_data: list of dicts: product_id, quantity, unit_price, discount
    """
    from apps.inventory.models import StockLevel
    
    warehouse_id = invoice_data['warehouse_id']
    
    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        customer_id=invoice_data.get('customer_id'),
        warehouse_id=warehouse_id,
        terminal_session_id=terminal_session_id,
        payment_type=invoice_data.get('payment_type', 'CASH'),
        status='PAID',
        discount_amount=Decimal(str(invoice_data.get('discount_amount', 0))),
        created_by=actor,
        due_date=timezone.now().date(),
    )
    invoice.save()
    
    total_subtotal = Decimal('0')
    total_tax = Decimal('0')
    total_cogs = Decimal('0')
    
    for item_data in items_data:
        product = item_data['product']
        quantity = Decimal(str(item_data['quantity']))
        
        stock_level = StockLevel.objects.select_for_update().get(
            product=product, warehouse_id=warehouse_id
        )
        if stock_level.quantity < quantity:
            raise ValidationError(
                f'Insufficient stock for {product.sku}. Available: {stock_level.quantity}'
            )
        
        cost_price = product.cost_price
        
        item = InvoiceItem(
            invoice=invoice,
            product=product,
            quantity=quantity,
            unit_price=Decimal(str(item_data['unit_price'])),
            discount=Decimal(str(item_data.get('discount', 0))),
            tax_rate=product.tax_rate,
            cost_price_at_sale=cost_price,
        )
        item.total_price = (quantity * item.unit_price) - item.discount
        item.tax_amount = item.total_price * (item.tax_rate / Decimal('100'))
        item.save()
        
        total_subtotal += item.total_price
        total_tax += item.tax_amount
        total_cogs += quantity * cost_price
        
        deduct_stock_for_sale(
            product_id=product.pk,
            warehouse_id=warehouse_id,
            quantity=float(quantity),
            unit_cost=float(cost_price),
            invoice_reference=invoice.invoice_number,
            actor=actor,
        )
    
    invoice.subtotal = total_subtotal
    invoice.tax_amount = total_tax
    invoice.grand_total = total_subtotal - invoice.discount_amount + total_tax
    invoice.amount_paid = invoice.grand_total
    invoice.status = 'PAID'
    invoice.posted_at = timezone.now()
    invoice.save(update_fields=['subtotal', 'tax_amount', 'grand_total', 'amount_paid', 'status', 'posted_at'])

    # Record the cash payment as received today (credit sales get recorded on collection).
    if invoice.payment_type != 'CREDIT':
        InvoicePayment.objects.create(
            invoice=invoice,
            amount=invoice.grand_total,
            payment_date=timezone.now().date(),
            payment_type=invoice.payment_type,
            reference=f'PAY-{invoice.invoice_number}',
            recorded_by=actor,
        )

    # Post accounting journal
    cash_account = apps_account_helper('CASH_ACCOUNT')
    revenue_account = apps_account_helper('REVENUE_ACCOUNT')
    cogs_account = apps_account_helper('COGS_ACCOUNT')
    inventory_account = apps_account_helper('INVENTORY_ACCOUNT')
    tax_payable_account = apps_account_helper('TAX_PAYABLE_ACCOUNT')
    discount_account = apps_account_helper('DISCOUNT_ACCOUNT')

    # cash debit = grand_total; revenue credit = subtotal; tax credit = tax;
    # discount debit = header discount (keeps journal balanced)
    journal_items = [
        {'account_id': cash_account, 'debit': float(invoice.grand_total), 'credit': 0,
         'description': f'Cash received for INV-{invoice.invoice_number}'},
        {'account_id': revenue_account, 'debit': 0, 'credit': float(total_subtotal),
         'description': f'Revenue for INV-{invoice.invoice_number}'},
    ]
    if invoice.tax_amount > 0 and tax_payable_account:
        journal_items.append(
            {'account_id': tax_payable_account, 'debit': 0, 'credit': float(invoice.tax_amount),
             'description': f'Sales tax for INV-{invoice.invoice_number}'}
        )
    if invoice.discount_amount > 0 and discount_account:
        journal_items.append(
            {'account_id': discount_account, 'debit': float(invoice.discount_amount), 'credit': 0,
             'description': f'Sales discount for INV-{invoice.invoice_number}'}
        )
    if total_cogs > 0:
        journal_items.extend([
            {'account_id': cogs_account, 'debit': float(total_cogs), 'credit': 0,
             'description': f'COGS for INV-{invoice.invoice_number}'},
            {'account_id': inventory_account, 'debit': 0, 'credit': float(total_cogs),
             'description': f'Inventory reduction for INV-{invoice.invoice_number}'},
        ])
    
    post_journal_entry(
        items_data=journal_items,
        description=f'Cash sale INV-{invoice.invoice_number}',
        date=timezone.now().date(),
        reference=f'INV-{invoice.invoice_number}',
        source_app='sales',
        source_object_id=str(invoice.pk),
        actor=actor,
    )
    
    AuditLog.objects.create(
        actor=actor, action='POST_SALE', model_name='Invoice',
        object_id=str(invoice.pk),
        object_repr=f'INV-{invoice.invoice_number}',
        new_state={'grand_total': str(invoice.grand_total), 'payment_type': 'CASH'},
    )
    
    return invoice


ACCOUNT_CODE_MAP = {
    'CASH_ACCOUNT': ('1000', 'ASSET'),
    'BANK_ACCOUNT': ('1100', 'ASSET'),
    'INVENTORY_ACCOUNT': ('1200', 'ASSET'),
    'RECEIVABLE_ACCOUNT': ('1300', 'ASSET'),
    'PAYABLE_ACCOUNT': ('2000', 'LIABILITY'),
    'TAX_PAYABLE_ACCOUNT': ('2100', 'LIABILITY'),
    'EQUITY_ACCOUNT': ('3000', 'EQUITY'),
    'RETAINED_EARNINGS_ACCOUNT': ('3100', 'EQUITY'),
    'REVENUE_ACCOUNT': ('4000', 'REVENUE'),
    'SERVICE_REVENUE_ACCOUNT': ('4100', 'REVENUE'),
    'INTEREST_INCOME_ACCOUNT': ('4200', 'REVENUE'),
    'COGS_ACCOUNT': ('5000', 'EXPENSE'),
    'BAD_DEBT_ACCOUNT': ('5100', 'EXPENSE'),
    'DISCOUNT_ACCOUNT': ('4000', 'REVENUE'),
}


def apps_account_helper(code):
    """Resolve a symbolic account constant to an active Account ID."""
    from apps.accounting.models import Account
    code_prefix, acc_type = ACCOUNT_CODE_MAP.get(code, ('', 'ASSET'))
    account = None
    if code_prefix:
        account = (
            Account.objects
            .filter(code__startswith=code_prefix, is_active=True)
            .order_by('code')
            .first()
        )
    if not account:
        account = (
            Account.objects
            .filter(account_type=acc_type, is_active=True)
            .order_by('code')
            .first()
        )
    return account.pk if account else None


@transaction.atomic
@transaction.atomic
def post_credit_sale(invoice_data, items_data, actor):
    """Post a credit sale with credit limit validation."""
    from apps.credits.services import validate_credit_limit, post_credit_transaction

    customer_id = invoice_data.get('customer_id')
    if not customer_id:
        raise ValidationError('Credit sale requires a customer.')

    invoice = post_cash_sale(
        invoice_data={**invoice_data, 'payment_type': 'CREDIT'},
        items_data=items_data,
        actor=actor,
    )
    
    validate_credit_limit(customer_id, float(invoice.grand_total))
    post_credit_transaction(
        customer_id=customer_id,
        amount=float(invoice.grand_total),
        transaction_type='DEBIT',
        reference=f'INV-{invoice.invoice_number}',
        description=f'Credit sale - INV-{invoice.invoice_number}',
        actor=actor,
    )
    
    invoice.amount_paid = Decimal('0')
    invoice.status = 'SENT'
    invoice.save(update_fields=['amount_paid', 'status'])
    
    return invoice


@transaction.atomic
def record_payment(invoice_id, amount, payment_mode_id, actor, notes=''):
    """Record a payment against an invoice."""
    from apps.accounting.services import post_journal_entry as post_je
    
    invoice = Invoice.objects.select_for_update().get(pk=invoice_id)
    if invoice.is_fully_paid:
        raise ValidationError('Invoice is already fully paid.')
    
    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValidationError('Payment amount must be positive.')
    
    remaining = invoice.balance_due
    if amount > remaining:
        amount = remaining
    
    invoice.amount_paid += amount
    if invoice.amount_paid >= invoice.grand_total:
        invoice.status = 'PAID'
    else:
        invoice.status = 'PARTIAL'
    invoice.save(update_fields=['amount_paid', 'status'])

    InvoicePayment.objects.create(
        invoice=invoice,
        amount=amount,
        payment_date=timezone.now().date(),
        payment_type='CREDIT',
        payment_mode_id=payment_mode_id,
        reference=f'PAY-{invoice.invoice_number}',
        notes=notes,
        recorded_by=actor,
    )

    # Record credit-transaction history (reduces outstanding balance).
    # The cash/receivable journal is already posted below; we do NOT call
    # post_credit_transaction() here to avoid doubling the journal entry.
    if invoice.payment_type == 'CREDIT' and hasattr(invoice.customer, 'credit_account'):
        from apps.credits.models import CreditTransaction
        CreditTransaction.objects.create(
            credit_account=invoice.customer.credit_account,
            transaction_type='CREDIT',
            amount=amount,
            reference=f'PAY-{invoice.invoice_number}',
            description=f'Payment received for {invoice.invoice_number}' + (f' - {notes}' if notes else ''),
            related_invoice=invoice,
            posted_by=actor,
        )
    
    cash_account = apps_account_helper('CASH_ACCOUNT')
    receivable_account = apps_account_helper('RECEIVABLE_ACCOUNT')
    
    post_je(
        items_data=[
            {'account_id': cash_account, 'debit': float(amount), 'credit': 0,
             'description': f'Payment for INV-{invoice.invoice_number}'},
            {'account_id': receivable_account, 'debit': 0, 'credit': float(amount),
             'description': f'Receivable reduction for INV-{invoice.invoice_number}'},
        ],
        description=f'Payment received for INV-{invoice.invoice_number}',
        date=timezone.now().date(),
        reference=f'PAY-INV-{invoice.invoice_number}',
        source_app='sales',
        source_object_id=str(invoice.pk),
        actor=actor,
    )
    
    AuditLog.objects.create(
        actor=actor, action='RECORD_PAYMENT', model_name='Invoice',
        object_id=str(invoice.pk),
        new_state={'amount_paid': str(invoice.amount_paid), 'status': invoice.status},
    )
    
    return invoice


def void_invoice(invoice_id, reason, actor):
    """Void an invoice (non-destructive)."""
    invoice = Invoice.objects.get(pk=invoice_id)
    if invoice.status == 'VOIDED':
        raise ValidationError('Invoice is already voided.')
    
    invoice.status = 'VOIDED'
    invoice.notes = f'{invoice.notes}\nVOIDED: {reason}'
    invoice.save(update_fields=['status', 'notes'])
    
    AuditLog.objects.create(
        actor=actor, action='VOID_INVOICE', model_name='Invoice',
        object_id=str(invoice.pk), business_reason=reason,
    )
    return invoice

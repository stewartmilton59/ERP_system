from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import CustomerCreditAccount, CreditTransaction
from apps.accounting.services import post_journal_entry
from apps.core.models import AuditLog


def open_credit_account(customer_id, credit_limit, payment_terms_days=30,
                         actor=None, approved_by=None):
    """Open a credit account for a customer."""
    from apps.sales.models import Customer
    customer = Customer.objects.get(pk=customer_id)

    if hasattr(customer, 'credit_account') and customer.credit_account.is_active:
        raise ValidationError('Customer already has an active credit account.')

    account = CustomerCreditAccount.objects.create(
        customer=customer,
        credit_limit=Decimal(str(credit_limit)),
        payment_terms_days=payment_terms_days,
        approved_by=approved_by or actor,
    )

    AuditLog.objects.create(
        actor=actor, action='OPEN_CREDIT_ACCOUNT', model_name='CustomerCreditAccount',
        object_id=str(account.pk),
        new_state={'credit_limit': str(credit_limit)},
    )
    return account


def validate_credit_limit(customer_id, new_amount):
    """Validate that a credit sale won't exceed the limit."""
    try:
        account = CustomerCreditAccount.objects.get(customer_id=customer_id, is_active=True)
    except CustomerCreditAccount.DoesNotExist:
        raise ValidationError('Customer does not have a credit account.')

    if account.is_locked:
        raise ValidationError('Credit account is locked. Reason: ' + account.locked_reason)

    projected = account.outstanding_balance + Decimal(str(new_amount))
    if projected > account.credit_limit:
        raise ValidationError(
            f'Credit limit exceeded. Limit: {account.credit_limit}, '
            f'Current: {account.outstanding_balance}, New: {new_amount}'
        )
    return account


def post_credit_transaction(customer_id, amount, transaction_type, reference='',
                             description='', actor=None):
    """Post a credit transaction (debit or credit)."""
    account = CustomerCreditAccount.objects.select_for_update().get(
        customer_id=customer_id, is_active=True
    )

    txn = CreditTransaction.objects.create(
        credit_account=account,
        transaction_type=transaction_type,
        amount=Decimal(str(amount)),
        balance_after=account.outstanding_balance,
        reference=reference,
        description=description,
        posted_by=actor,
    )

    # Post accounting journal
    from apps.accounting.models import Account
    receivable = Account.objects.filter(code__startswith='RECEIVABLE', is_active=True).first()
    cash = Account.objects.filter(code__startswith='CASH', is_active=True).first()
    revenue = Account.objects.filter(code__startswith='REVENUE', is_active=True).first()

    if transaction_type == 'CREDIT' and cash and receivable:
        post_journal_entry(
            items_data=[
                {'account_id': cash.pk, 'debit': float(amount), 'credit': 0,
                 'description': f'Credit payment from {account.customer}'},
                {'account_id': receivable.pk, 'debit': 0, 'credit': float(amount),
                 'description': f'Receivable reduction for {account.customer}'},
            ],
            description=f'Credit settlement for {account.customer}',
            date=timezone.now().date(),
            reference=reference,
            source_app='credits',
            source_object_id=str(txn.pk),
            actor=actor,
        )

    AuditLog.objects.create(
        actor=actor, action='CREDIT_TRANSACTION', model_name='CreditTransaction',
        object_id=str(txn.pk),
        new_state={'amount': str(amount), 'type': transaction_type, 'balance': str(account.outstanding_balance)},
    )

    return txn


@transaction.atomic
def settle_customer_account(customer_id, amount, payment_reference='', actor=None):
    """Record a credit settlement (payment against credit account)."""
    account = CustomerCreditAccount.objects.select_for_update().get(
        customer_id=customer_id, is_active=True
    )

    if account.outstanding_balance <= 0:
        raise ValidationError('No outstanding balance to settle.')

    settle_amount = min(Decimal(str(amount)), account.outstanding_balance)

    txn = post_credit_transaction(
        customer_id=customer_id,
        amount=float(settle_amount),
        transaction_type='CREDIT',
        reference=payment_reference,
        description=f'Settlement of {settle_amount}',
        actor=actor,
    )

    return txn


def write_off(customer_id, amount, reason, actor=None):
    """Write off bad debt."""
    account = CustomerCreditAccount.objects.select_for_update().get(
        customer_id=customer_id, is_active=True
    )

    if Decimal(str(amount)) > account.outstanding_balance:
        raise ValidationError('Write-off amount exceeds outstanding balance.')

    txn = post_credit_transaction(
        customer_id=customer_id,
        amount=float(amount),
        transaction_type='WRITEOFF',
        reference=f'WRITEOFF-{timezone.now().strftime("%Y%m%d")}',
        description=f'Write-off: {reason}',
        actor=actor,
    )

    from apps.accounting.models import Account
    bad_debt = Account.objects.filter(code__startswith='BAD_DEBT', is_active=True).first()
    receivable = Account.objects.filter(code__startswith='RECEIVABLE', is_active=True).first()

    if bad_debt and receivable:
        post_journal_entry(
            items_data=[
                {'account_id': bad_debt.pk, 'debit': float(amount), 'credit': 0,
                 'description': f'Bad debt write-off for {account.customer}'},
                {'account_id': receivable.pk, 'debit': 0, 'credit': float(amount),
                 'description': f'Receivable write-off for {account.customer}'},
            ],
            description=f'Bad debt write-off: {account.customer}',
            date=timezone.now().date(),
            reference=f'WRITEOFF-{timezone.now().strftime("%Y%m%d")}',
            source_app='credits',
            actor=actor,
            business_reason=reason,
        )

    return txn


def lock_credit_account(customer_id, reason, actor=None):
    """Lock a credit account."""
    account = CustomerCreditAccount.objects.get(pk=customer_id)
    account.is_locked = True
    account.locked_reason = reason
    account.save(update_fields=['is_locked', 'locked_reason'])

    AuditLog.objects.create(
        actor=actor, action='LOCK_CREDIT', model_name='CustomerCreditAccount',
        object_id=str(account.pk), business_reason=reason,
    )
    return account


def unlock_credit_account(customer_id, actor=None):
    """Unlock a credit account."""
    account = CustomerCreditAccount.objects.get(pk=customer_id)
    account.is_locked = False
    account.locked_reason = ''
    account.save(update_fields=['is_locked', 'locked_reason'])

    AuditLog.objects.create(
        actor=actor, action='UNLOCK_CREDIT', model_name='CustomerCreditAccount',
        object_id=str(account.pk),
    )
    return account

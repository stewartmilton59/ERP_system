from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Account, JournalEntry, JournalItem
from apps.core.models import AuditLog


def generate_entry_number():
    today = timezone.now().strftime('%Y%m%d')
    last = JournalEntry.objects.filter(
        entry_number__startswith=f'JE-{today}'
    ).order_by('-entry_number').first()
    if last:
        seq = int(last.entry_number.split('-')[-1]) + 1
    else:
        seq = 1
    return f'JE-{today}-{seq:04d}'


@transaction.atomic
def post_journal_entry(items_data, description, date, reference='',
                       source_app='', source_object_id='', actor=None,
                       business_reason=''):
    """
    Create and post a balanced journal entry.
    items_data: list of dicts with keys: account_id, debit, credit, description
    """
    entry = JournalEntry(
        entry_number=generate_entry_number(),
        date=date,
        description=description,
        reference=reference,
        source_app=source_app,
        source_object_id=source_object_id,
        status='DRAFT',
    )
    entry.save()

    total_debit = 0
    total_credit = 0
    for item_data in items_data:
        debit = item_data.get('debit', 0)
        credit = item_data.get('credit', 0)
        total_debit += debit
        total_credit += credit

        JournalItem.objects.create(
            entry=entry,
            account_id=item_data['account_id'],
            debit=debit,
            credit=credit,
            description=item_data.get('description', ''),
        )

    if total_debit != total_credit:
        raise ValidationError(
            f'Journal entry does not balance. Debits: {total_debit}, Credits: {total_credit}'
        )
    if total_debit == 0:
        raise ValidationError('Journal entry must have non-zero amounts.')

    entry.status = 'POSTED'
    entry.posted_by = actor
    entry.posted_at = timezone.now()
    entry.save(update_fields=['status', 'posted_by', 'posted_at'])

    AuditLog.objects.create(
        actor=actor,
        action='POST_JOURNAL',
        model_name='JournalEntry',
        object_id=str(entry.pk),
        object_repr=str(entry),
        new_state={
            'entry_number': entry.entry_number,
            'total_debit': str(total_debit),
            'total_credit': str(total_credit),
        },
        ip_address=None,
        business_reason=business_reason,
    )

    return entry


@transaction.atomic
def reverse_journal_entry(original_entry, reason, actor=None):
    """Create a reversing journal entry."""
    if original_entry.status != 'POSTED':
        raise ValidationError('Only posted entries can be reversed.')

    reversal_items = []
    for item in original_entry.items.all():
        reversal_items.append({
            'account_id': item.account_id,
            'debit': float(item.credit),
            'credit': float(item.debit),
            'description': f"Reversal: {item.description}",
        })

    reversal = post_journal_entry(
        items_data=reversal_items,
        description=f"Reversal of {original_entry.entry_number}: {reason}",
        date=timezone.now().date(),
        reference=f"REV-{original_entry.entry_number}",
        source_app=original_entry.source_app,
        source_object_id=original_entry.source_object_id,
        actor=actor,
        business_reason=reason,
    )

    reversal.is_reversal = True
    reversal.save(update_fields=['is_reversal'])
    original_entry.reversed_by = reversal
    original_entry.save(update_fields=['reversed_by'])

    AuditLog.objects.create(
        actor=actor,
        action='REVERSE_JOURNAL',
        model_name='JournalEntry',
        object_id=str(original_entry.pk),
        new_state={'reversed_by': str(reversal.pk)},
        business_reason=reason,
    )

    return reversal


def get_account_balance(account, as_of_date=None):
    """Calculate the balance for an account up to a given date."""
    from django.db.models import Sum, Q
    from decimal import Decimal

    items = JournalItem.objects.filter(
        account=account,
        entry__status='POSTED',
    )
    if as_of_date:
        items = items.filter(entry__date__lte=as_of_date)

    totals = items.aggregate(
        total_debit=Sum('debit'),
        total_credit=Sum('credit'),
    )

    total_debit = totals['total_debit'] or Decimal('0')
    total_credit = totals['total_credit'] or Decimal('0')

    if account.account_type in ('ASSET', 'EXPENSE'):
        return total_debit - total_credit
    else:
        return total_credit - total_debit

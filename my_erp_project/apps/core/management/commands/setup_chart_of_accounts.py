from django.core.management.base import BaseCommand
from apps.accounting.models import Account


class Command(BaseCommand):
    help = 'Set up the default chart of accounts for the ERP'

    def handle(self, *args, **options):
        accounts = [
            ('1000', 'Cash on Hand', 'ASSET'),
            ('1100', 'Bank Account', 'ASSET'),
            ('1200', 'Inventory', 'ASSET'),
            ('1300', 'Accounts Receivable', 'ASSET'),
            ('1400', 'Prepaid Expenses', 'ASSET'),
            ('2000', 'Accounts Payable', 'LIABILITY'),
            ('2100', 'Sales Tax Payable', 'LIABILITY'),
            ('2200', 'Accrued Expenses', 'LIABILITY'),
            ('3000', 'Owner Equity', 'EQUITY'),
            ('3100', 'Retained Earnings', 'EQUITY'),
            ('4000', 'Sales Revenue', 'REVENUE'),
            ('4100', 'Service Revenue', 'REVENUE'),
            ('4200', 'Interest Income', 'REVENUE'),
            ('5000', 'Cost of Goods Sold', 'EXPENSE'),
            ('5100', 'Bad Debt Expense', 'EXPENSE'),
            ('6000', 'Rent Expense', 'EXPENSE'),
            ('6100', 'Salary Expense', 'EXPENSE'),
            ('6200', 'Utilities Expense', 'EXPENSE'),
            ('6300', 'Depreciation Expense', 'EXPENSE'),
        ]

        created = 0
        for code, name, acc_type in accounts:
            obj, was_created = Account.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'account_type': acc_type,
                    'is_system_account': True,
                }
            )
            if was_created:
                created += 1
                self.stdout.write(f'Created: {code} - {name} ({acc_type})')

        self.stdout.write(
            self.style.SUCCESS(f'Done. {created} accounts created, {len(accounts) - created} already existed.')
        )
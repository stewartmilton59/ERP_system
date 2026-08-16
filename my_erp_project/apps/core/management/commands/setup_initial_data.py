from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Set up initial data: admin user, roles, default warehouse'

    def handle(self, *args, **options):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@erp.local',
                password='admin123',
                role='ADMIN',
                first_name='System',
                last_name='Administrator',
                branch='HQ',
            )
            self.stdout.write(self.style.SUCCESS('Created admin user (admin/admin123)'))
        else:
            self.stdout.write('Admin user already exists.')

        # Create default warehouse
        from apps.inventory.models import Warehouse
        wh, created = Warehouse.objects.get_or_create(
            code='WH01',
            defaults={'name': 'Main Warehouse', 'is_active': True}
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created default warehouse: WH01'))

        # Create sample customers
        from apps.sales.models import Customer, PaymentMode
        for name, email in [
            ('Walk-in', ''),
            ('Acme Corp', 'acme@example.com'),
            ('Global Trading', 'global@example.com'),
        ]:
            Customer.objects.get_or_create(
                first_name=name.split()[0],
                last_name=' '.join(name.split()[1:]) if len(name.split()) > 1 else '',
                defaults={'email': email}
            )

        # Create payment modes
        for code, name in [('CASH', 'Cash'), ('CARD', 'Card'), ('MOBILE', 'Mobile'), ('CREDIT', 'Credit')]:
            PaymentMode.objects.get_or_create(code=code, defaults={'name': name})

        self.stdout.write(self.style.SUCCESS('Initial data setup complete.'))
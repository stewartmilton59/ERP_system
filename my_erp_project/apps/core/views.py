from django.views.generic import TemplateView
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta
from .mixins import ERPLoginRequiredMixin


class DashboardView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.sales.models import Invoice, InvoicePayment
        from apps.inventory.models import StockLevel, Product
        from apps.accounting.models import JournalEntry
        from apps.credits.models import CustomerCreditAccount

        today = timezone.now().date()
        month_start = today.replace(day=1)
        last_30_days = today - timedelta(days=30)

        # Sales summary (money actually received today / this month)
        context['today_sales'] = InvoicePayment.objects.filter(
            payment_date=today
        ).aggregate(total=Sum('amount'))['total'] or 0

        context['month_sales'] = InvoicePayment.objects.filter(
            payment_date__gte=month_start
        ).aggregate(total=Sum('amount'))['total'] or 0

        context['today_invoice_count'] = Invoice.objects.filter(
            created_at__date=today
        ).count()

        # Inventory alerts
        low_stock = Product.objects.filter(
            is_active=True,
            stock_levels__quantity__lte=F('reorder_threshold'),
            stock_levels__is_deleted=False
        ).distinct()
        context['low_stock_count'] = low_stock.count()

        # Credit summary
        credit_accounts = CustomerCreditAccount.objects.filter(is_active=True)
        context['total_receivables'] = credit_accounts.filter(
            outstanding_balance__gt=0
        ).aggregate(total=Sum('outstanding_balance'))['total'] or 0

        credit_agg = credit_accounts.aggregate(
            total_outstanding=Sum('outstanding_balance'),
            total_limit=Sum('credit_limit'),
        )
        context['credit_account_count'] = credit_accounts.count()
        context['credit_total_outstanding'] = credit_agg['total_outstanding'] or 0
        context['credit_total_limit'] = credit_agg['total_limit'] or 0
        context['credit_total_available'] = (
            (credit_agg['total_limit'] or 0) - (credit_agg['total_outstanding'] or 0)
        )
        context['credit_top_accounts'] = credit_accounts.filter(
            outstanding_balance__gt=0
        ).select_related('customer').order_by('-outstanding_balance')[:5]

        # Recent credit history
        from apps.credits.models import CreditTransaction
        context['recent_credit_transactions'] = CreditTransaction.objects.select_related(
            'credit_account__customer'
        ).order_by('-created_at')[:8]

        # Warehouse sales (current month, paid invoices)
        from apps.analytics.selectors import sales_by_warehouse
        from apps.inventory.models import Warehouse
        wh_map = {
            w['warehouse__code']: w
            for w in sales_by_warehouse(month_start, today)
        }
        warehouse_sales = []
        for wh in Warehouse.objects.filter(is_active=True):
            info = wh_map.get(wh.code, {})
            warehouse_sales.append({
                'name': f"{wh.code} - {wh.name}",
                'code': wh.code,
                'total': info.get('total') or 0,
                'count': info.get('count') or 0,
            })
        warehouse_sales.sort(key=lambda x: x['total'], reverse=True)
        context['warehouse_sales'] = warehouse_sales

        # Unposted journals
        context['unposted_journals'] = JournalEntry.objects.filter(
            status='DRAFT'
        ).count()

        # Recent activity
        from apps.core.models import AuditLog
        context['recent_activity'] = AuditLog.objects.select_related('actor')[:10]

        # Outstanding invoices
        context['overdue_invoices'] = Invoice.objects.filter(
            status__in=['SENT', 'OVERDUE'],
            due_date__lt=today
        ).count()

        return context


class ActivityLogView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'core/activity_log.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.core.models import AuditLog
        context['logs'] = AuditLog.objects.select_related('actor').order_by('-created_at')[:100]
        return context

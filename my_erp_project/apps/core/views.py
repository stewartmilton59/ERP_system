from django.views.generic import TemplateView
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta
from .mixins import ERPLoginRequiredMixin


class DashboardView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.sales.models import Invoice
        from apps.inventory.models import StockLevel, Product
        from apps.accounting.models import JournalEntry
        from apps.credits.models import CustomerCreditAccount

        today = timezone.now().date()
        month_start = today.replace(day=1)
        last_30_days = today - timedelta(days=30)

        # Sales summary
        context['today_sales'] = Invoice.objects.filter(
            created_at__date=today, status='PAID'
        ).aggregate(total=Sum('grand_total'))['total'] or 0

        context['month_sales'] = Invoice.objects.filter(
            created_at__date__gte=month_start, status='PAID'
        ).aggregate(total=Sum('grand_total'))['total'] or 0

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
        context['total_receivables'] = CustomerCreditAccount.objects.filter(
            is_active=True, outstanding_balance__gt=0
        ).aggregate(total=Sum('outstanding_balance'))['total'] or 0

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

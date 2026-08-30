from django.views.generic import TemplateView
from django.contrib import messages
from django.shortcuts import redirect
from django.utils import timezone
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin


class GenerateReportView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'reports/generate_report.html'
    required_roles = ['ADMIN', 'MANAGER', 'ACCOUNTANT']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.sales.models import Customer
        context['customers'] = Customer.objects.filter(is_active=True).order_by('first_name', 'last_name')
        return context

    def post(self, request, *args, **kwargs):
        report_type = request.POST.get('report_type')
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')

        if report_type == 'pnl':
            from apps.analytics.selectors import profit_and_loss
            from datetime import datetime
            start = datetime.strptime(date_from, '%Y-%m-%d').date()
            end = datetime.strptime(date_to, '%Y-%m-%d').date()
            pnl_data = profit_and_loss(start, end)
            from apps.analytics.models import ReportCache
            ReportCache.objects.create(
                report_type='PNL',
                parameters={'start_date': date_from, 'end_date': date_to},
                data=pnl_data,
                expires_at=timezone.now() + timezone.timedelta(hours=24),
            )
            messages.success(request, 'P&L report generated successfully.')

        elif report_type == 'inventory':
            from apps.inventory.selectors import get_inventory_valuation, get_stock_summary
            from apps.analytics.selectors import inventory_turnover
            valuation = get_inventory_valuation()
            turnover = inventory_turnover(timezone.now().date().replace(day=1), timezone.now().date())
            from apps.analytics.models import ReportCache
            ReportCache.objects.create(
                report_type='INVENTORY',
                parameters={},
                data={'valuation': valuation, 'turnover': turnover},
                expires_at=timezone.now() + timezone.timedelta(hours=12),
            )
            messages.success(request, 'Inventory report generated successfully.')

        elif report_type == 'customer_statement':
            customer_id = request.POST.get('customer_id')
            if not customer_id:
                messages.error(request, 'Please select a customer for the statement.')
                return redirect('reporting:generate_report')
            from apps.sales.models import Invoice
            from apps.credits.models import CreditTransaction
            from apps.analytics.models import ReportCache
            invoices = list(Invoice.objects.filter(
                customer_id=customer_id
            ).order_by('-created_at').values(
                'invoice_number', 'created_at', 'grand_total', 'amount_paid', 'status'
            ))
            credit_txns = list(CreditTransaction.objects.filter(
                credit_account__customer_id=customer_id
            ).order_by('-created_at').values(
                'transaction_type', 'amount', 'balance_after', 'reference', 'created_at'
            ))
            ReportCache.objects.create(
                report_type='CUSTOMER_STATEMENT',
                parameters={'customer_id': customer_id},
                data={'invoices': invoices, 'credit_transactions': credit_txns},
                expires_at=timezone.now() + timezone.timedelta(hours=12),
            )
            messages.success(request, 'Customer statement generated successfully.')

        return redirect('analytics:dashboard')


class ReportStatusView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'reports/report_status.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.analytics.models import ReportCache
        context['reports'] = ReportCache.objects.order_by('-generated_at')[:20]
        return context

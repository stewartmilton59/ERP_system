from django.views.generic import TemplateView
from django.utils import timezone
from datetime import timedelta
from . import selectors
from apps.core.mixins import ERPLoginRequiredMixin


class AnalyticsDashboardView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'analytics/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        month_start = today.replace(day=1)
        year_start = today.replace(month=1, day=1)

        context['today'] = selectors.gross_profit_for_period(today, today)
        context['month'] = selectors.gross_profit_for_period(month_start, today)
        context['year'] = selectors.gross_profit_for_period(year_start, today)

        context['daily_trend'] = selectors.daily_sales_trend(today - timedelta(days=30), today)
        context['top_products'] = selectors.top_selling_products(month_start, today)
        context['sales_by_warehouse'] = selectors.sales_by_warehouse(month_start, today)
        context['sales_by_payment'] = selectors.sales_by_payment_type(month_start, today)

        return context


class PnLReportView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'analytics/pnl_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')

        if date_from and date_to:
            from datetime import datetime
            start = datetime.strptime(date_from, '%Y-%m-%d').date()
            end = datetime.strptime(date_to, '%Y-%m-%d').date()
        else:
            today = timezone.now().date()
            start = today.replace(day=1)
            end = today

        context['pnl'] = selectors.profit_and_loss(start, end)
        context['daily_trend'] = selectors.daily_sales_trend(start, end)
        context['date_from'] = date_from or start
        context['date_to'] = date_to or end
        return context


class TopProductsView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'analytics/top_products.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        month_start = today.replace(day=1)
        context['products'] = selectors.top_selling_products(month_start, today, limit=25)
        context['daily_trend'] = selectors.daily_sales_trend(month_start, today)
        return context


class InventoryTurnoverView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'analytics/inventory_turnover.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        month_start = today.replace(day=1)
        context['turnover'] = selectors.inventory_turnover(month_start, today)
        return context


class SalesByWarehouseView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'analytics/sales_by_warehouse.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()
        month_start = today.replace(day=1)
        context['sales_data'] = selectors.sales_by_warehouse(month_start, today)
        context['payment_data'] = selectors.sales_by_payment_type(month_start, today)
        return context

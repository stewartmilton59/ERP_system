from django.db.models import Sum, Count, F, Q, Avg, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth, TruncDate
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone


def revenue_for_period(start_date, end_date):
    """Calculate total revenue for a date range."""
    from apps.sales.models import InvoiceItem
    items = InvoiceItem.objects.filter(
        invoice__created_at__date__gte=start_date,
        invoice__created_at__date__lte=end_date,
        invoice__status='PAID',
    )
    return items.aggregate(
        total_revenue=Sum('total_price'),
        total_tax=Sum('tax_amount'),
        total_discount=Sum('discount'),
        invoice_count=Count('invoice', distinct=True),
    )


def cogs_for_period(start_date, end_date):
    """Calculate Cost of Goods Sold for a date range."""
    from apps.sales.models import InvoiceItem
    items = InvoiceItem.objects.filter(
        invoice__created_at__date__gte=start_date,
        invoice__created_at__date__lte=end_date,
        invoice__status='PAID',
    )
    return items.aggregate(
        total_cogs=Sum(
            ExpressionWrapper(
                F('quantity') * F('cost_price_at_sale'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            )
        ),
    )


def gross_profit_for_period(start_date, end_date):
    """Calculate gross profit for a date range."""
    rev = revenue_for_period(start_date, end_date)
    cogs = cogs_for_period(start_date, end_date)
    total_revenue = rev['total_revenue'] or Decimal('0')
    total_cogs = cogs['total_cogs'] or Decimal('0')

    return {
        'revenue': total_revenue,
        'cogs': total_cogs,
        'gross_profit': total_revenue - total_cogs,
        'gross_margin_pct': (
            ((total_revenue - total_cogs) / total_revenue * Decimal('100'))
            if total_revenue > 0 else Decimal('0')
        ),
        'invoice_count': rev['invoice_count'] or 0,
    }


def daily_sales_trend(start_date, end_date):
    """Get daily sales (payments received) data for charting."""
    from apps.sales.models import InvoicePayment
    return InvoicePayment.objects.filter(
        payment_date__gte=start_date,
        payment_date__lte=end_date,
    ).annotate(
        day=TruncDate('payment_date')
    ).values('day').annotate(
        total=Sum('amount'),
        count=Count('id'),
    ).order_by('day')


def monthly_revenue_trend(year):
    """Get monthly sales (payments received) for a year."""
    from apps.sales.models import InvoicePayment
    return InvoicePayment.objects.filter(
        payment_date__year=year,
    ).annotate(
        month=TruncMonth('payment_date')
    ).values('month').annotate(
        total=Sum('amount'),
        count=Count('id'),
    ).order_by('month')


def top_selling_products(start_date, end_date, limit=10):
    """Get top selling products by revenue."""
    from apps.sales.models import InvoiceItem
    return InvoiceItem.objects.filter(
        invoice__created_at__date__gte=start_date,
        invoice__created_at__date__lte=end_date,
        invoice__status='PAID',
    ).values(
        'product__sku', 'product__name'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('total_price'),
    ).order_by('-total_revenue')[:limit]


def inventory_turnover(start_date, end_date):
    """Calculate inventory turnover ratio."""
    cogs = cogs_for_period(start_date, end_date)
    from apps.inventory.models import StockLevel
    avg_inventory = StockLevel.objects.filter(
        is_deleted=False
    ).aggregate(
        avg_value=Avg(
            ExpressionWrapper(
                F('quantity') * F('product__cost_price'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            )
        )
    )

    total_cogs = cogs['total_cogs'] or Decimal('0')
    avg_inv = avg_inventory['avg_value'] or Decimal('0')

    turnover = total_cogs / avg_inv if avg_inv > 0 else Decimal('0')

    return {
        'turnover_ratio': turnover,
        'total_cogs': total_cogs,
        'average_inventory_value': avg_inv,
    }


def profit_and_loss(start_date, end_date):
    """Generate a simplified P&L statement."""
    rev = revenue_for_period(start_date, end_date)
    cogs_data = cogs_for_period(start_date, end_date)

    total_revenue = rev['total_revenue'] or Decimal('0')
    total_cogs = cogs_data['total_cogs'] or Decimal('0')

    return {
        'period': {'start': start_date, 'end': end_date},
        'revenue': {
            'total': total_revenue,
            'tax': rev['total_tax'] or Decimal('0'),
            'discounts': rev['total_discount'] or Decimal('0'),
        },
        'cogs': total_cogs,
        'gross_profit': total_revenue - total_cogs,
        'gross_margin': (
            ((total_revenue - total_cogs) / total_revenue * 100)
            if total_revenue > 0 else 0
        ),
        'invoice_count': rev['invoice_count'] or 0,
    }


def sales_by_warehouse(start_date, end_date):
    """Breakdown sales by warehouse."""
    from apps.sales.models import Invoice
    return Invoice.objects.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status='PAID',
    ).values(
        'warehouse__code', 'warehouse__name'
    ).annotate(
        total=Sum('grand_total'),
        count=Count('id'),
    ).order_by('-total')


def sales_by_payment_type(start_date, end_date):
    """Breakdown sales by payment type."""
    from apps.sales.models import Invoice
    return Invoice.objects.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status='PAID',
    ).values('payment_type').annotate(
        total=Sum('grand_total'),
        count=Count('id'),
    ).order_by('-total')

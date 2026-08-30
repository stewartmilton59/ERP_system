from django.views.generic import ListView, DetailView, CreateView, TemplateView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Sum
from .models import CustomerCreditAccount, CreditTransaction
from . import services
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin


class CreditAccountListView(ERPLoginRequiredMixin, ListView):
    template_name = 'credits/credit_list.html'
    context_object_name = 'accounts'
    paginate_by = 25

    def get_queryset(self):
        qs = CustomerCreditAccount.objects.filter(
            is_active=True
        ).select_related('customer', 'approved_by')
        search = self.request.GET.get('search')
        if search:
            from django.db.models import Q
            qs = qs.filter(Q(customer__first_name__icontains=search) | Q(customer__last_name__icontains=search))
        only_balance = self.request.GET.get('only_balance')
        if only_balance:
            qs = qs.filter(outstanding_balance__gt=0)
        return qs


class CreditPaymentListView(ERPLoginRequiredMixin, RoleRequiredMixin, ListView):
    template_name = 'credits/credit_payments.html'
    context_object_name = 'invoices'
    paginate_by = 25
    required_roles = ['ADMIN', 'CREDIT_OFFICER', 'CASHIER', 'MANAGER']

    def get_queryset(self):
        from apps.sales.models import Invoice
        from django.db.models import Exists, OuterRef, Q
        return Invoice.objects.filter(
            payment_type='CREDIT',
            status__in=['SENT', 'PARTIAL', 'OVERDUE'],
        ).select_related('customer', 'warehouse').order_by('due_date')

    def post(self, request, *args, **kwargs):
        invoice_id = request.POST.get('invoice_id')
        from apps.sales import services as sales_services
        try:
            txn = sales_services.record_payment(
                invoice_id=invoice_id,
                amount=float(request.POST['amount']),
                payment_mode_id=None,
                actor=request.user,
                notes=request.POST.get('reference', ''),
            )
            messages.success(request, f'Payment recorded against invoice.')
        except Exception as e:
            messages.error(request, f'Error recording payment: {str(e)}')
        return redirect('credits:payments')


class CreditAccountDetailView(ERPLoginRequiredMixin, DetailView):
    model = CustomerCreditAccount
    template_name = 'credits/credit_detail.html'
    context_object_name = 'account'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transactions'] = self.object.transactions.select_related('posted_by')[:50]
        return context


class CreditAccountCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'credits/credit_open.html'
    required_roles = ['ADMIN', 'CREDIT_OFFICER', 'MANAGER']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.sales.models import Customer
        context['customers'] = Customer.objects.filter(is_active=True)
        return context

    def post(self, request, *args, **kwargs):
        try:
            account = services.open_credit_account(
                customer_id=request.POST['customer_id'],
                credit_limit=float(request.POST['credit_limit']),
                payment_terms_days=int(request.POST.get('payment_terms_days', 30)),
                actor=request.user,
            )
            messages.success(request, f'Credit account opened for {account.customer}.')
            return redirect('credits:account_detail', pk=account.pk)
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return self.get(request, *args, **kwargs)


class CreditSettlementView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'credits/settlement_form.html'
    required_roles = ['ADMIN', 'CREDIT_OFFICER', 'CASHIER', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            txn = services.settle_customer_account(
                customer_id=pk,
                amount=float(request.POST['amount']),
                payment_reference=request.POST.get('reference', ''),
                actor=request.user,
            )
            messages.success(request, f'Settlement of {txn.amount} recorded.')
            return redirect('credits:account_detail', pk=pk)
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('credits:account_list')


class CreditLockView(ERPLoginRequiredMixin, RoleRequiredMixin, View):
    required_roles = ['ADMIN', 'CREDIT_OFFICER', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            services.lock_credit_account(pk, request.POST.get('reason', ''), request.user)
            messages.success(request, 'Credit account locked.')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        return redirect('credits:account_detail', pk=pk)


class CreditUnlockView(ERPLoginRequiredMixin, RoleRequiredMixin, View):
    required_roles = ['ADMIN', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            services.unlock_credit_account(pk, request.user)
            messages.success(request, 'Credit account unlocked.')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        return redirect('credits:account_detail', pk=pk)


class AgingReportView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'credits/aging_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from decimal import Decimal
        from django.utils import timezone
        from apps.sales.models import Invoice

        # AR aging is computed from open credit invoices (the source of truth),
        # not the running account balance which can drift. Unpaid/partially paid
        # credit invoices are bucketed by how long they have been outstanding.
        include_statuses = ['SENT', 'PARTIAL', 'OVERDUE']
        invoices = Invoice.objects.filter(
            payment_type='CREDIT',
            status__in=include_statuses,
        ).exclude(status='VOIDED').select_related('customer') \
            .order_by('created_at')

        aging = {
            'current': [],
            '30_days': [],
            '60_days': [],
            '90_days': [],
            'over_90': [],
        }

        today = timezone.now().date()
        total_receivables = Decimal('0')

        for inv in invoices:
            balance = inv.grand_total - inv.amount_paid
            if balance <= 0:
                continue
            total_receivables += balance

            age_days = (today - inv.created_at.date()).days if inv.created_at else 0
            entry = {
                'customer': inv.customer,
                'outstanding_balance': balance,
                'invoice_number': inv.invoice_number,
                'due_date': inv.due_date or inv.created_at.date() if inv.created_at else None,
                'age_days': max(age_days, 0),
            }

            if age_days <= 30:
                aging['current'].append(entry)
            elif age_days <= 60:
                aging['30_days'].append(entry)
            elif age_days <= 90:
                aging['60_days'].append(entry)
            elif age_days <= 120:
                aging['90_days'].append(entry)
            else:
                aging['over_90'].append(entry)

        context['aging_data'] = aging
        context['total_receivables'] = total_receivables
        return context

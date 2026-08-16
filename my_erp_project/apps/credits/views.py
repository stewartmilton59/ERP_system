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
        show_all = self.request.GET.get('show_all')
        if not show_all:
            qs = qs.filter(outstanding_balance__gt=0)
        return qs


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
                customer_id=int(request.POST['customer_id']),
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
        from datetime import timedelta
        from django.utils import timezone

        accounts = CustomerCreditAccount.objects.filter(
            outstanding_balance__gt=0, is_active=True
        ).select_related('customer')

        aging = {'current': [], '30_days': [], '60_days': [], '90_days': [], 'over_90': []}
        for account in accounts:
            aging['current'].append(account)

        context['aging_data'] = aging
        context['total_receivables'] = accounts.aggregate(
            total=Sum('outstanding_balance')
        )['total'] or 0
        return context

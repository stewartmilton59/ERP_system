from django.views.generic import ListView, CreateView, DetailView, TemplateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from .models import Account, JournalEntry, JournalItem
from . import services
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin


class AccountListView(ERPLoginRequiredMixin, ListView):
    model = Account
    template_name = 'accounting/account_list.html'
    context_object_name = 'accounts'
    paginate_by = 50


class AccountCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, CreateView):
    model = Account
    template_name = 'accounting/account_form.html'
    fields = ['code', 'name', 'account_type', 'description', 'parent', 'is_active']
    success_url = reverse_lazy('accounting:account_list')
    required_roles = ['ADMIN', 'ACCOUNTANT']
    success_message = 'Account created successfully.'


class AccountUpdateView(ERPLoginRequiredMixin, RoleRequiredMixin, UpdateView):
    model = Account
    template_name = 'accounting/account_form.html'
    fields = ['code', 'name', 'account_type', 'description', 'parent', 'is_active']
    success_url = reverse_lazy('accounting:account_list')
    required_roles = ['ADMIN', 'ACCOUNTANT']
    success_message = 'Account updated successfully.'


class JournalEntryListView(ERPLoginRequiredMixin, ListView):
    model = JournalEntry
    template_name = 'accounting/journal_list.html'
    context_object_name = 'entries'
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset().select_related('posted_by')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        return qs


class JournalEntryCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'accounting/journal_form.html'
    required_roles = ['ADMIN', 'ACCOUNTANT']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['accounts'] = Account.objects.filter(is_active=True)
        return context

    def post(self, request, *args, **kwargs):
        import json
        try:
            items_json = request.POST.get('items', '[]')
            items_data = json.loads(items_json)

            if not items_data:
                messages.error(request, 'Journal entry must have at least one line.')
                return self.get(request, *args, **kwargs)

            entry = services.post_journal_entry(
                items_data=items_data,
                description=request.POST.get('description', ''),
                date=timezone.now().date(),
                reference=request.POST.get('reference', ''),
                source_app='accounting',
                actor=request.user,
                business_reason=request.POST.get('business_reason', ''),
            )
            messages.success(request, f'Journal entry {entry.entry_number} posted successfully.')
            return reverse_lazy('accounting:journal_detail', kwargs={'pk': entry.pk})
        except Exception as e:
            messages.error(request, f'Error posting journal entry: {str(e)}')
            return self.get(request, *args, **kwargs)


class JournalEntryDetailView(ERPLoginRequiredMixin, DetailView):
    model = JournalEntry
    template_name = 'accounting/journal_detail.html'
    context_object_name = 'entry'


class TrialBalanceView(ERPLoginRequiredMixin, TemplateView):
    template_name = 'accounting/trial_balance.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from decimal import Decimal
        accounts = Account.objects.filter(is_active=True).order_by('code')
        as_of = self.request.GET.get('date')
        if as_of:
            as_of_date = timezone.datetime.strptime(as_of, '%Y-%m-%d').date()
        else:
            as_of_date = timezone.now().date()

        trial_balance = []
        total_debit = Decimal('0')
        total_credit = Decimal('0')
        for account in accounts:
            balance = services.get_account_balance(account, as_of_date)
            if balance != 0:
                if account.account_type in ('ASSET', 'EXPENSE'):
                    if balance > 0:
                        total_debit += balance
                    else:
                        total_credit += abs(balance)
                else:
                    if balance > 0:
                        total_credit += balance
                    else:
                        total_debit += abs(balance)
                trial_balance.append({
                    'account': account,
                    'balance': balance,
                })

        context['trial_balance'] = trial_balance
        context['total_debit'] = total_debit
        context['total_credit'] = total_credit
        context['as_of_date'] = as_of_date
        context['is_balanced'] = total_debit == total_credit
        return context

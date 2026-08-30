from django.views.generic import ListView, CreateView, UpdateView, DetailView, TemplateView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.utils import timezone
from django.http import HttpResponse
from .models import Invoice, InvoiceItem, Customer, POSTerminalSession, PaymentMode
from . import services
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin


class CustomerListView(ERPLoginRequiredMixin, ListView):
    model = Customer
    template_name = 'sales/customer_list.html'
    context_object_name = 'customers'
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            from django.db.models import Q
            qs = qs.filter(Q(first_name__icontains=search) | Q(last_name__icontains=search) | Q(email__icontains=search))
        return qs


class CustomerCreateView(ERPLoginRequiredMixin, CreateView):
    model = Customer
    template_name = 'sales/customer_form.html'
    fields = ['first_name', 'last_name', 'email', 'phone', 'address']
    success_url = reverse_lazy('sales:customer_list')
    success_message = 'Customer created successfully.'


class CustomerUpdateView(ERPLoginRequiredMixin, UpdateView):
    model = Customer
    template_name = 'sales/customer_form.html'
    fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'is_active']
    success_url = reverse_lazy('sales:customer_list')
    success_message = 'Customer updated successfully.'


class CustomerDetailView(ERPLoginRequiredMixin, DetailView):
    model = Customer
    template_name = 'sales/customer_detail.html'
    context_object_name = 'customer'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['invoices'] = Invoice.objects.filter(customer=self.object).order_by('-created_at')[:10]
        return context


class InvoiceListView(ERPLoginRequiredMixin, ListView):
    model = Invoice
    template_name = 'sales/invoice_list.html'
    context_object_name = 'invoices'
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset().select_related('customer', 'warehouse', 'created_by')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs


class InvoiceCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'sales/invoice_form.html'
    required_roles = ['ADMIN', 'CASHIER', 'MANAGER']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.inventory.models import Product, Warehouse
        from apps.credits.models import CustomerCreditAccount
        context['products'] = Product.objects.filter(is_active=True)
        context['warehouses'] = Warehouse.objects.filter(is_active=True)
        context['payment_modes'] = PaymentMode.objects.filter(is_active=True)
        credit_accounts = CustomerCreditAccount.objects.filter(is_active=True)
        context['credit_customer_ids'] = set(credit_accounts.values_list('customer_id', flat=True))
        customers = list(Customer.objects.filter(is_active=True))
        credit_by_customer = {str(a.customer_id): a.available_credit for a in credit_accounts}
        for cust in customers:
            cust.available_credit = credit_by_customer.get(str(cust.pk))
        context['customers'] = customers
        return context

    def post(self, request, *args, **kwargs):
        import json
        try:
            items_json = request.POST.get('items', '[]')
            items_data = json.loads(items_json)
            from apps.inventory.models import Product
            
            processed_items = []
            for item in items_data:
                product = Product.objects.get(pk=item['product_id'])
                processed_items.append({
                    'product': product,
                    'quantity': item['quantity'],
                    'unit_price': item['unit_price'],
                    'discount': item.get('discount', 0),
                })
            
            invoice_data = {
                'customer_id': request.POST.get('customer_id') or None,
                'warehouse_id': request.POST['warehouse_id'],
                'discount_amount': request.POST.get('discount_amount', 0),
                'payment_type': request.POST.get('payment_type', 'CASH'),
                'notes': request.POST.get('notes', ''),
            }
            
            if invoice_data['payment_type'] == 'CREDIT':
                invoice = services.post_credit_sale(invoice_data, processed_items, request.user)
            else:
                invoice = services.post_cash_sale(invoice_data, processed_items, request.user)
            
            messages.success(request, f'Invoice {invoice.invoice_number} created successfully.')
            return redirect('sales:invoice_detail', pk=invoice.pk)
        except Exception as e:
            if 'does not have a credit account' in str(e):
                messages.error(
                    request,
                    'This customer does not have an active credit account. '
                    'Open one in the Credits section before making a credit sale, '
                    'or use Cash payment.',
                )
            elif 'Credit limit exceeded' in str(e):
                messages.error(
                    request,
                    'Credit sale was not saved. This customer has reached their '
                    'credit limit, so the sale cannot be posted on credit. '
                    'Reduce the sale amount, collect a payment against the credit '
                    'account, have a manager increase the credit limit, or use '
                    'Cash/Card payment instead.',
                )
            else:
                messages.error(request, f'Error creating invoice: {str(e)}')
            return self.get(request, *args, **kwargs)


class InvoiceDetailView(ERPLoginRequiredMixin, DetailView):
    model = Invoice
    template_name = 'sales/invoice_detail.html'
    context_object_name = 'invoice'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['items'] = self.object.items.select_related('product').all()
        context['journal_entries'] = JournalEntry.objects.filter(
            source_app='sales', source_object_id=str(self.object.pk)
        ) if hasattr(self, '_journal_loaded') else self._get_journals()
        return context
    
    def _get_journals(self):
        from apps.accounting.models import JournalEntry
        return JournalEntry.objects.filter(
            source_app='sales', source_object_id=str(self.object.pk)
        )


class InvoicePaymentView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'sales/invoice_payment.html'
    required_roles = ['ADMIN', 'CASHIER', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            invoice = services.record_payment(
                invoice_id=pk,
                amount=float(request.POST['amount']),
                payment_mode_id=int(request.POST.get('payment_mode_id', 0)),
                actor=request.user,
                notes=request.POST.get('notes', ''),
            )
            messages.success(request, 'Payment recorded successfully.')
            return redirect('sales:invoice_detail', pk=invoice.pk)
        except Exception as e:
            messages.error(request, f'Error recording payment: {str(e)}')
            return redirect('sales:invoice_detail', pk=pk)


class InvoiceVoidView(ERPLoginRequiredMixin, RoleRequiredMixin, View):
    required_roles = ['ADMIN', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            services.void_invoice(pk, request.POST.get('reason', ''), request.user)
            messages.success(request, 'Invoice voided successfully.')
        except Exception as e:
            messages.error(request, f'Error voiding invoice: {str(e)}')
        return redirect('sales:invoice_list')


class TerminalSessionListView(ERPLoginRequiredMixin, ListView):
    model = POSTerminalSession
    template_name = 'sales/terminal_list.html'
    context_object_name = 'sessions'
    paginate_by = 25


class TerminalOpenView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'sales/terminal_open.html'
    required_roles = ['ADMIN', 'CASHIER', 'MANAGER']

    def post(self, request, *args, **kwargs):
        try:
            from apps.inventory.models import Warehouse
            session = services.open_terminal_session(
                terminal_id=request.POST['terminal_id'],
                cashier=request.user,
                warehouse=Warehouse.objects.get(pk=request.POST['warehouse_id']),
                opening_balance=Decimal(request.POST.get('opening_balance', '0')),
            )
            messages.success(request, f'Terminal session opened. Session ID: {session.pk}')
            return redirect('sales:terminal_list')
        except Exception as e:
            messages.error(request, f'Error opening terminal: {str(e)}')
            return self.get(request, *args, **kwargs)


class TerminalCloseView(ERPLoginRequiredMixin, RoleRequiredMixin, View):
    required_roles = ['ADMIN', 'CASHIER', 'MANAGER']

    def post(self, request, pk, *args, **kwargs):
        try:
            from decimal import Decimal
            session = services.close_terminal_session(
                session_id=pk,
                closing_balance=Decimal(request.POST['closing_balance']),
                actor=request.user,
            )
            if session.discrepancy and session.discrepancy != 0:
                messages.warning(request, f'Terminal closed. Discrepancy: {session.discrepancy}')
            else:
                messages.success(request, 'Terminal closed successfully. No discrepancy.')
        except Exception as e:
            messages.error(request, f'Error closing terminal: {str(e)}')
        return redirect('sales:terminal_list')

from django.views.generic import ListView, CreateView, UpdateView, DetailView, TemplateView, View
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from .models import Product, Warehouse, StockLevel, StockBatch, StockMovement, ProductCategory
from . import services, selectors
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin


class ProductListView(ERPLoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'
    paginate_by = 25

    def get_queryset(self):
        return selectors.get_active_products(
            search=self.request.GET.get('search'),
            category_id=self.request.GET.get('category'),
        )


class ProductCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, CreateView):
    model = Product
    template_name = 'inventory/product_form.html'
    fields = ['sku', 'barcode', 'name', 'description', 'category', 'unit_of_measure',
              'unit_price', 'cost_price', 'reorder_threshold', 'tax_rate', 'image', 'is_active']
    success_url = reverse_lazy('inventory:product_list')
    required_roles = ['ADMIN', 'INVENTORY_OP', 'MANAGER']
    success_message = 'Product created successfully.'


class ProductUpdateView(ERPLoginRequiredMixin, RoleRequiredMixin, UpdateView):
    model = Product
    template_name = 'inventory/product_form.html'
    fields = ['sku', 'barcode', 'name', 'description', 'category', 'unit_of_measure',
              'unit_price', 'cost_price', 'reorder_threshold', 'tax_rate', 'image', 'is_active']
    success_url = reverse_lazy('inventory:product_list')
    required_roles = ['ADMIN', 'INVENTORY_OP', 'MANAGER']
    success_message = 'Product updated successfully.'


class ProductDetailView(ERPLoginRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stock_levels'] = StockLevel.objects.filter(
            product=self.object, is_deleted=False
        ).select_related('warehouse')
        context['recent_movements'] = StockMovement.objects.filter(
            product=self.object
        )[:20]
        return context


class WarehouseListView(ERPLoginRequiredMixin, ListView):
    model = Warehouse
    template_name = 'inventory/warehouse_list.html'
    context_object_name = 'warehouses'
    paginate_by = 25


class WarehouseCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, CreateView):
    model = Warehouse
    template_name = 'inventory/warehouse_form.html'
    fields = ['code', 'name', 'address', 'manager', 'is_active']
    success_url = reverse_lazy('inventory:warehouse_list')
    required_roles = ['ADMIN', 'MANAGER']


class StockLevelListView(ERPLoginRequiredMixin, ListView):
    template_name = 'inventory/stock_list.html'
    context_object_name = 'stock_levels'
    paginate_by = 25

    def get_queryset(self):
        qs = StockLevel.objects.filter(
            is_deleted=False
        ).select_related('product', 'warehouse')
        warehouse = self.request.GET.get('warehouse')
        if warehouse:
            qs = qs.filter(warehouse_id=warehouse)
        return qs.order_by('warehouse__code', 'product__sku')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['warehouses'] = Warehouse.objects.filter(is_active=True)
        return context


class ReceiveStockView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'inventory/receive_stock.html'
    required_roles = ['ADMIN', 'INVENTORY_OP', 'MANAGER']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['products'] = Product.objects.filter(is_active=True)
        context['warehouses'] = Warehouse.objects.filter(is_active=True)
        return context

    def post(self, request, *args, **kwargs):
        try:
            services.receive_stock(
                product_id=int(request.POST['product_id']),
                warehouse_id=int(request.POST['warehouse_id']),
                quantity=float(request.POST['quantity']),
                unit_cost=float(request.POST['unit_cost']),
                batch_number=request.POST.get('batch_number', ''),
                actor=request.user,
                notes=request.POST.get('notes', ''),
            )
            messages.success(request, 'Stock received successfully.')
            return redirect('inventory:stock_list')
        except Exception as e:
            messages.error(request, f'Error receiving stock: {str(e)}')
            return self.get(request, *args, **kwargs)


class AdjustStockView(ERPLoginRequiredMixin, RoleRequiredMixin, TemplateView):
    template_name = 'inventory/adjust_stock.html'
    required_roles = ['ADMIN', 'INVENTORY_OP', 'MANAGER']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['products'] = Product.objects.filter(is_active=True)
        context['warehouses'] = Warehouse.objects.filter(is_active=True)
        return context

    def post(self, request, *args, **kwargs):
        try:
            services.adjust_stock(
                product_id=int(request.POST['product_id']),
                warehouse_id=int(request.POST['warehouse_id']),
                new_quantity=float(request.POST['new_quantity']),
                reason=request.POST['reason'],
                actor=request.user,
            )
            messages.success(request, 'Stock adjusted successfully.')
            return redirect('inventory:stock_list')
        except Exception as e:
            messages.error(request, f'Error adjusting stock: {str(e)}')
            return self.get(request, *args, **kwargs)


class StockMovementListView(ERPLoginRequiredMixin, ListView):
    template_name = 'inventory/movement_list.html'
    context_object_name = 'movements'
    paginate_by = 50

    def get_queryset(self):
        return selectors.get_stock_movements(
            product_id=self.request.GET.get('product_id'),
            warehouse_id=self.request.GET.get('warehouse_id'),
            movement_type=self.request.GET.get('movement_type'),
        )


class LowStockAlertView(ERPLoginRequiredMixin, ListView):
    template_name = 'inventory/low_stock.html'
    context_object_name = 'low_stock_products'

    def get_queryset(self):
        return selectors.get_low_stock_products()


class CategoryListView(ERPLoginRequiredMixin, ListView):
    model = ProductCategory
    template_name = 'inventory/category_list.html'
    context_object_name = 'categories'


class CategoryCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, CreateView):
    model = ProductCategory
    template_name = 'inventory/category_form.html'
    fields = ['name', 'description', 'parent']
    success_url = reverse_lazy('inventory:category_list')
    required_roles = ['ADMIN', 'INVENTORY_OP', 'MANAGER']

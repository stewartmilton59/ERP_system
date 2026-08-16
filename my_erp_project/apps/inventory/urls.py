from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<uuid:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/<uuid:pk>/edit/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('warehouses/', views.WarehouseListView.as_view(), name='warehouse_list'),
    path('warehouses/create/', views.WarehouseCreateView.as_view(), name='warehouse_create'),
    path('stock/', views.StockLevelListView.as_view(), name='stock_list'),
    path('stock/receive/', views.ReceiveStockView.as_view(), name='receive_stock'),
    path('stock/adjust/', views.AdjustStockView.as_view(), name='adjust_stock'),
    path('movements/', views.StockMovementListView.as_view(), name='movement_list'),
    path('low-stock/', views.LowStockAlertView.as_view(), name='low_stock'),
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='category_create'),
]

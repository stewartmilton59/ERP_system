from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.AnalyticsDashboardView.as_view(), name='dashboard'),
    path('pnl/', views.PnLReportView.as_view(), name='pnl_report'),
    path('top-products/', views.TopProductsView.as_view(), name='top_products'),
    path('inventory-turnover/', views.InventoryTurnoverView.as_view(), name='inventory_turnover'),
    path('sales-by-warehouse/', views.SalesByWarehouseView.as_view(), name='sales_by_warehouse'),
]

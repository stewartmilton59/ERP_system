from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('customers/', views.CustomerListView.as_view(), name='customer_list'),
    path('customers/create/', views.CustomerCreateView.as_view(), name='customer_create'),
    path('customers/<uuid:pk>/', views.CustomerDetailView.as_view(), name='customer_detail'),
    path('customers/<uuid:pk>/edit/', views.CustomerUpdateView.as_view(), name='customer_edit'),
    path('invoices/', views.InvoiceListView.as_view(), name='invoice_list'),
    path('invoices/create/', views.InvoiceCreateView.as_view(), name='invoice_create'),
    path('invoices/<uuid:pk>/', views.InvoiceDetailView.as_view(), name='invoice_detail'),
    path('invoices/<uuid:pk>/pay/', views.InvoicePaymentView.as_view(), name='invoice_pay'),
    path('invoices/<uuid:pk>/void/', views.InvoiceVoidView.as_view(), name='invoice_void'),
    path('terminals/', views.TerminalSessionListView.as_view(), name='terminal_list'),
    path('terminals/open/', views.TerminalOpenView.as_view(), name='terminal_open'),
    path('terminals/<uuid:pk>/close/', views.TerminalCloseView.as_view(), name='terminal_close'),
]

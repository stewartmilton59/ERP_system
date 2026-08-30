from django.urls import path
from . import views

app_name = 'credits'

urlpatterns = [
    path('accounts/', views.CreditAccountListView.as_view(), name='account_list'),
    path('payments/', views.CreditPaymentListView.as_view(), name='payments'),
    path('accounts/create/', views.CreditAccountCreateView.as_view(), name='account_create'),
    path('accounts/<uuid:pk>/', views.CreditAccountDetailView.as_view(), name='account_detail'),
    path('accounts/<uuid:pk>/settle/', views.CreditSettlementView.as_view(), name='settle'),
    path('accounts/<uuid:pk>/lock/', views.CreditLockView.as_view(), name='lock'),
    path('accounts/<uuid:pk>/unlock/', views.CreditUnlockView.as_view(), name='unlock'),
    path('aging-report/', views.AgingReportView.as_view(), name='aging_report'),
]

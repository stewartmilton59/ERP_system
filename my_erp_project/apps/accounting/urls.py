from django.urls import path
from . import views

app_name = 'accounting'

urlpatterns = [
    path('accounts/', views.AccountListView.as_view(), name='account_list'),
    path('accounts/create/', views.AccountCreateView.as_view(), name='account_create'),
    path('accounts/<uuid:pk>/edit/', views.AccountUpdateView.as_view(), name='account_edit'),
    path('journals/', views.JournalEntryListView.as_view(), name='journal_list'),
    path('journals/create/', views.JournalEntryCreateView.as_view(), name='journal_create'),
    path('journals/<uuid:pk>/', views.JournalEntryDetailView.as_view(), name='journal_detail'),
    path('trial-balance/', views.TrialBalanceView.as_view(), name='trial_balance'),
]

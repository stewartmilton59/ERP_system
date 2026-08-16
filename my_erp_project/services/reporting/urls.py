from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    path('generate/', views.GenerateReportView.as_view(), name='generate_report'),
    path('status/', views.ReportStatusView.as_view(), name='report_status'),
]

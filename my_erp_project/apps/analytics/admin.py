from django.contrib import admin
from .models import ReportCache


@admin.register(ReportCache)
class ReportCacheAdmin(admin.ModelAdmin):
    list_display = ['report_type', 'generated_at', 'expires_at']
    list_filter = ['report_type']

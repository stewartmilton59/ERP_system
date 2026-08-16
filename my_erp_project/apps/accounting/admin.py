from django.contrib import admin
from .models import Account, JournalEntry, JournalItem


class JournalItemInline(admin.TabularInline):
    model = JournalItem
    extra = 0
    readonly_fields = ['account', 'debit', 'credit', 'description']


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'account_type', 'parent', 'is_active']
    list_filter = ['account_type', 'is_active']
    search_fields = ['code', 'name']


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ['entry_number', 'date', 'description', 'status', 'posted_by']
    list_filter = ['status', 'date']
    search_fields = ['entry_number', 'description']
    inlines = [JournalItemInline]
    readonly_fields = ['entry_number', 'posted_by', 'posted_at', 'is_reversal', 'reversed_by']

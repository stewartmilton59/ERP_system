from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Role, UserRoleAssignment


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'branch', 'is_active_employee']
    list_filter = ['role', 'branch', 'is_active_employee', 'is_staff']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('ERP Info', {'fields': ('role', 'phone', 'branch', 'is_active_employee', 'last_login_ip')}),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(UserRoleAssignment)
class UserRoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'assigned_at', 'assigned_by']
    list_filter = ['role']

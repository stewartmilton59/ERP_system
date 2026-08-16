from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
class User(AbstractUser):
    """Custom user model with RBAC roles."""
    
    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('CASHIER', 'Cashier'),
        ('INVENTORY_OP', 'Inventory Operator'),
        ('CREDIT_OFFICER', 'Credit Officer'),
        ('ACCOUNTANT', 'Accountant'),
        ('MANAGER', 'Manager'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CASHIER', db_index=True)
    phone = models.CharField(max_length=20, blank=True, default='')
    branch = models.CharField(max_length=100, blank=True, default='')
    is_active_employee = models.BooleanField(default=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['role', 'is_active_employee']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"
    
    @property
    def is_cashier(self):
        return self.role == 'CASHIER'
    
    @property
    def is_inventory_operator(self):
        return self.role == 'INVENTORY_OP'
    
    @property
    def is_credit_officer(self):
        return self.role == 'CREDIT_OFFICER'
    
    @property
    def is_accountant(self):
        return self.role == 'ACCOUNTANT'
    
    @property
    def is_manager(self):
        return self.role == 'MANAGER'
    
    def has_permission_for(self, action):
        """Check role-based permissions."""
        permissions = {
            'ADMIN': ['all'],
            'MANAGER': [
                'sales.view', 'sales.create', 'sales.void',
                'inventory.view', 'inventory.receive', 'inventory.adjust',
                'credits.view', 'credits.approve', 'credits.settle',
                'accounting.view', 'reports.view',
            ],
            'CASHIER': ['sales.view', 'sales.create', 'inventory.view'],
            'INVENTORY_OP': ['inventory.view', 'inventory.receive', 'inventory.adjust', 'inventory.transfer'],
            'CREDIT_OFFICER': ['credits.view', 'credits.approve', 'credits.settle'],
            'ACCOUNTANT': ['accounting.view', 'accounting.post', 'accounting.journal', 'reports.view'],
        }
        role_perms = permissions.get(self.role, [])
        return 'all' in role_perms or action in role_perms


class Role(models.Model):
    """Granular permission roles for RBAC."""
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default='')
    permissions = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def has_permission(self, permission_code):
        return permission_code in self.permissions or 'all' in self.permissions


class UserRoleAssignment(models.Model):
    """Assign multiple roles to a user."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='role_assignments')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_assignments')
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True,
        related_name='assigned_roles'
    )
    
    class Meta:
        unique_together = ['user', 'role']
    
    def __str__(self):
        return f"{self.user} -> {self.role}"

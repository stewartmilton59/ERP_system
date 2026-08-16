import uuid
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract base model with created/updated timestamps."""
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """Abstract base model with soft-delete capability."""
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_deleted', 'deleted_at'])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=['is_deleted', 'deleted_at'])


class UUIDModel(models.Model):
    """Abstract base model with UUID primary key."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class BaseModel(TimeStampedModel, SoftDeleteModel, UUIDModel):
    """Combined base model for all ERP domain models."""

    class Meta:
        abstract = True


class AuditLog(TimeStampedModel):
    """Immutable audit trail for all significant actions."""
    actor = models.ForeignKey(
        'authentication.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=100, db_index=True)
    model_name = models.CharField(max_length=100, db_index=True)
    object_id = models.CharField(max_length=100, blank=True, default='')
    object_repr = models.CharField(max_length=255, blank=True, default='')
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default='')
    previous_state = models.JSONField(default=dict, blank=True)
    new_state = models.JSONField(default=dict, blank=True)
    business_reason = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['model_name', 'object_id']),
            models.Index(fields=['actor', '-created_at']),
        ]

    def __str__(self):
        return f"[{self.action}] {self.model_name} by {self.actor} at {self.created_at}"


class AuditMixin:
    """Mixin to provide audit logging for any model save."""

    def log_audit(self, actor, action, ip_address=None, user_agent='', business_reason=''):
        from apps.core.models import AuditLog

        AuditLog.objects.create(
            actor=actor,
            action=action,
            model_name=self.__class__.__name__,
            object_id=str(self.pk),
            object_repr=str(self)[:255],
            previous_state=self._state.fields_cache if hasattr(self._state, 'fields_cache') else {},
            new_state={f.name: str(getattr(self, f.name)) for f in self._meta.fields},
            ip_address=ip_address,
            user_agent=user_agent,
            business_reason=business_reason,
        )

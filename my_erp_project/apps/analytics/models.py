import json
from decimal import Decimal
from datetime import date, datetime
from django.db import models


class ERPEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            return float(o)
        if isinstance(o, (date, datetime)):
            return o.isoformat()
        return super().default(o)


class ReportCache(models.Model):
    """Cache for generated reports to avoid recomputation."""
    report_type = models.CharField(max_length=50, db_index=True)
    parameters = models.JSONField(default=dict, encoder=ERPEncoder)
    data = models.JSONField(default=dict, encoder=ERPEncoder)
    generated_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['report_type', 'expires_at']),
        ]

    def __str__(self):
        return f"{self.report_type} - {self.generated_at}"

    @property
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.expires_at

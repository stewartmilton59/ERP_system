from django.db import models


class SoftDeleteManager(models.Manager):
    """Manager that excludes soft-deleted records by default."""

    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class AllObjectsManager(models.Manager):
    """Manager that includes all records (deleted and non-deleted)."""

    def get_queryset(self):
        return super().get_queryset()

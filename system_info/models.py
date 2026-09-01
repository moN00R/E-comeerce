from django.db import models
from django.core.exceptions import ValidationError
from safedelete.models import (
    SafeDeleteManager,
    SafeDeleteAllManager,
    SafeDeleteDeletedManager,
)
from common.audit.models import AuditModel
from common.singleton_model.models import SingletonModel
from common.singleton_model.querysets import SingletonQuerySet


class SystemInfo(SingletonModel, AuditModel):
    privacy_policy = models.TextField()
    term_of_us = models.TextField()
    about_us = models.TextField()

    objects = SafeDeleteManager(SingletonQuerySet)
    all_objects = SafeDeleteAllManager(SingletonQuerySet)
    deleted_objects = SafeDeleteDeletedManager(SingletonQuerySet)


class ShamCashAccount(AuditModel):
    holder_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    notes = models.TextField(blank=True, null=True)

    def clean(self):
        if self.deleted:
            return

        already_exists = ShamCashAccount.objects.exclude(pk=self.pk).exists()
        if already_exists:
            raise ValidationError(
                "A ShamCash account already exists. Delete it before creating a new one."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.holder_name} - {self.phone_number}'

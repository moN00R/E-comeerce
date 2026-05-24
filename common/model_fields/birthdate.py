from django.utils.translation import gettext_lazy as _
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta


def validate_birthdate(birth_date):
    today = timezone.now().date()

    if birth_date > today:
        raise ValidationError(_("Birth date cannot be in the future."))

    if birth_date < today - timedelta(days=365 * 150):
        raise ValidationError(_("Birth date cannot be more than 150 years ago."))

    if birth_date > today - timedelta(days=365 * 18):
        raise ValidationError(_("You must be at least 18 years old."))


class BirthdateField(models.DateField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('validators', []).append(
            validate_birthdate
        )

        super().__init__(*args, **kwargs)
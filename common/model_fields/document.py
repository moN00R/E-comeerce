from django.db import models
from django.core import validators
from django.core.exceptions import ValidationError

def validate_document_size(file):
    max_document_size = 20

    if file.size > max_document_size * 1024 * 1024:
        raise ValidationError(f"Document size should not exceed {max_document_size} MB.")

class DocumentField(models.FileField):
    def __init__(self, *args, **kwargs) -> None:
        default_validators = [
            validators.FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']),
            validate_document_size
        ]

        # Each migration round-trip re-runs __init__ with the previous
        # migration's already-resolved `validators` kwarg — extend()ing
        # unconditionally doubled the list every time, so only add defaults
        # that aren't already present (this dedupes the validator list
        # regardless of how many times __init__ has already run on it).
        existing_validators = kwargs.setdefault('validators', [])
        for validator in default_validators:
            if validator not in existing_validators:
                existing_validators.append(validator)

        super().__init__(*args, **kwargs)

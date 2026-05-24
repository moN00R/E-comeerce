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

        kwargs.setdefault('validators', []).extend(default_validators)
        super().__init__(*args, **kwargs)

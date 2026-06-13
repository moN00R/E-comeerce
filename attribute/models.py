from django.db import models
from django.core.exceptions import ValidationError
from common.audit.models import AuditModel
from common.model_fields.svg import SVGField
from category.models import Category


class Attribute(AuditModel):

    TYPE_BOOLEAN = 1
    TYPE_NUMBER = 2
    TYPE_STRING = 3
    TYPE_DATE = 4
    TYPE_TIME = 5   
    TYPE_DATETIME = 6
    TYPE_COLOR = 7
    TYPE_NUMBER_RANGE = 8
    TYPE_DATE_RANGE = 9
    TYPE_TIME_RANGE = 10
    TYPE_DATETIME_RANGE = 11
    TYPE_SELECT = 12

    TYPE_CHOICES = (
        (TYPE_BOOLEAN, 'Boolean'),
        (TYPE_NUMBER, 'Number'),
        (TYPE_STRING, 'String'),
        (TYPE_DATE, 'Date'),
        (TYPE_TIME, 'Time'),
        (TYPE_DATETIME, 'DateTime'),
        (TYPE_COLOR, 'Color'),
        (TYPE_NUMBER_RANGE, 'Number Range'),
        (TYPE_DATE_RANGE, 'Date Range'),
        (TYPE_TIME_RANGE, 'Time Range'),
        (TYPE_DATETIME_RANGE, 'DateTime Range'),
        (TYPE_SELECT, 'Select'),
    )

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='attributes')
    name = models.CharField(max_length=50)
    icon = SVGField(upload_to='attributes/icons')

    type = models.PositiveIntegerField(choices=TYPE_CHOICES)
    is_multiple = models.BooleanField(default=False)
    is_required = models.BooleanField(default=False)
    is_filterable = models.BooleanField(default=False)
    is_base = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def clean(self):
        if self.category and not self.category.related_to_product:
            raise ValidationError('Category must be related to product.')
        return super().clean()

class Choice(AuditModel):

    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE, related_name='choices')
    value = models.CharField(max_length=255)
    is_filterable = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.attribute} - {self.value}'

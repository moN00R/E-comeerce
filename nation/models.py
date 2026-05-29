from django.db import models
from common.audit.models import AuditModel


class Country(AuditModel):
    name = models.CharField(max_length=50)
    short_code = models.CharField(max_length=10)

    def __str__(self):
        return f'{self.name} - {self.short_code}'


class City(AuditModel):
    name = models.CharField(max_length=50)
    country = models.ForeignKey(Country, on_delete=models.PROTECT, related_name='cities')
    
    def __str__(self):
        return f'{self.name} - {self.country}'

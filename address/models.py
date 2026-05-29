from django.db import models
from django.conf import settings


class Address(models.Model):
    
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)

    city=models.CharField(max_length=100)
    street_address=models.CharField(max_length=255)
    apartment_address=models.CharField(max_length=255,blank=True,null=True)
    country=models.CharField(max_length=100)

    is_primary=models.BooleanField(default=False)
    
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} - {self.city}" 

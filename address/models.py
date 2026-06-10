from django.db import models
from common.audit.models import HistoricalAuditModel
from nation.models import City, Country
from user_profile.models import UserProfile
from product.models import Product
from category.models import Category

class Address(HistoricalAuditModel):
    product_id=models.ForeignKey(Product, on_delete=models.CASCADE, related_name='addresses', null=True, blank=True)
    category_id=models.ForeignKey(Category, on_delete=models.CASCADE, related_name='addresses', null=True, blank=True)
    user_profile=models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='addresses')
    country=models.ForeignKey(Country, on_delete=models.PROTECT, related_name='addresses')
    city=models.ForeignKey(City, on_delete=models.PROTECT, related_name='addresses')

    street=models.CharField(max_length=255)
    apartment=models.CharField(max_length=255,blank=True,null=True)
    name = models.CharField(max_length=255, blank=True, null=True)  
    
    is_primary=models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_primary:
            Address.objects.filter(user_profile=self.user_profile, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user_profile} - {self.city}" 

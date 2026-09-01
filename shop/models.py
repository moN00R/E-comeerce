from django.db import models
from django.core.exceptions import ValidationError
from common.audit.models import HistoricalAuditModel
from category.models import Category
from user_profile.models import UserProfile


class Shop(HistoricalAuditModel):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.PROTECT, related_name='shops')
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='child_shops')
    categories = models.ManyToManyField(Category, related_name='shops')
    
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='shop_images/',)

    address_description = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_base = models.BooleanField(default=False)
    allows_branches = models.BooleanField(default=True)

    def clean(self):
        super().clean()

        if not self.is_base and self.parent is None:
            raise ValidationError({'parent':'the branch shop should have a parent.'})

        if not self.user_profile.user.is_staff:
            raise ValidationError({'user_profile':'The owner should be staff.'})

        if self.parent_id == self.id and self.id is not None:
            raise ValidationError({"parent": "A shop cannot be its own parent."})

        if self.is_base and self.parent is not None:
            raise ValidationError({"parent": "A base shop represents the main brand/father and cannot be assigned a parent branch."})

        if self.is_base:
            existing_base = Shop.objects.filter(
                user_profile=self.user_profile, is_base=True
            ).exclude(pk=self.pk).exists()
            if existing_base:
                raise ValidationError({'is_base': 'This owner already has a base shop. Only one base shop is allowed per owner.'})

        if self.parent:
            if self.parent.parent_id is not None:
                raise ValidationError({ "parent": f"Cannot assign '{self.parent.name}' as a parent. It is already a child branch."})

            if self.id and self.child_shops.exists():
                raise ValidationError({ "parent": "This shop is already a father to other child branches. It cannot become a child."})

            if self.user_profile != self.parent.user_profile:
                raise ValidationError({"parent": f"Authorization Error: You cannot create a branch under '{self.parent.name}' because you do not own that base brand."})

            if not self.parent.allows_branches:
                raise ValidationError({"parent": f"'{self.parent.name}' was set up as a single shop and does not accept branches."})
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.name} - {self.user_profile}'



class ShopEmployee(HistoricalAuditModel):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='employees')
    user_profile = models.ForeignKey('user_profile.UserProfile', on_delete=models.PROTECT, related_name='employee_shops')
    class Meta:
        unique_together = ('shop', 'user_profile')

    def __str__(self):
        return f'{self.user_profile} @ {self.shop}'

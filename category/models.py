from django.db import models
from django.core.exceptions import ValidationError
from common.audit.models import AuditModel
from common.model_fields.svg import SVGField


class Category(AuditModel):
    parent = models.ForeignKey('self', on_delete=models.PROTECT, null=True, blank=True, related_name='children')

    name = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    icon = SVGField(upload_to='categories/icons')
    
    related_to_shop = models.BooleanField(default=False)
    related_to_product = models.BooleanField(default=True)

    def clean(self):
        from category.methods import get_parents_by_category
        super().clean()

        if self.related_to_shop and self.parent:
            raise ValidationError('shop cateigory cant have parent')
        
        if self.parent and self.parent.related_to_shop:
            raise ValidationError('shop cateigory be parent to another category')

        
        if self.parent:
            existing_parents = get_parents_by_category(self.parent)
            
            total_expected_parents = len(existing_parents) + 1
            
            if total_expected_parents > 5:
                raise ValidationError({'parent': f"Cannot set '{self.parent.name}' as parent. This action would create a chain of {total_expected_parents} parents, exceeding the maximum limit of 5."})

    def save(self, keep_deleted=False, **kwargs):
        self.full_clean()
        return super().save(keep_deleted, **kwargs)

    def __str__(self) -> str:
        return self.name

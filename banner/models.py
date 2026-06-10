from django.db import models


class Banner(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to='banners/')

    is_active=models.BooleanField(default=True)
    product_id=models.ForeignKey('product.Product', on_delete=models.CASCADE, null=True, blank=True)
    category_id=models.ForeignKey('product.Category', on_delete=models.CASCADE, null=True, blank=True) 

    def __str__(self):
        return self.title

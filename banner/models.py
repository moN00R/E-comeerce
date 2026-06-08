from django.db import models

# Create your models here.
class Banner(models.Model):
    title = models.CharField(max_length=100)
    image = models.ImageField(upload_to='banners/')

    url = models.URLField(blank=True, null=True)
    is_active=models.BooleanField(default=True)
    order=models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title
    
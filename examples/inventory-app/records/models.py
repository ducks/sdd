from django.conf import settings
from django.core import validators
from django.db import models


class Record(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    name = models.CharField(verbose_name='Item name', blank=False, max_length=120)
    quantity = models.IntegerField(verbose_name='Quantity on hand', blank=False, null=False, validators=[validators.MinValueValidator(0), validators.MaxValueValidator(1000000)])
    location = models.CharField(verbose_name='Storage location', blank=False, max_length=9, choices=[('Workbench', 'Workbench'), ('Cabinet', 'Cabinet'), ('Garage', 'Garage')])
    reorder_at = models.IntegerField(verbose_name='Reorder threshold', blank=True, null=True, validators=[validators.MinValueValidator(0)])

    def __str__(self):
        return self.name

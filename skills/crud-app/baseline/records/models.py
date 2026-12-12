from django.conf import settings
from django.core import validators
from django.db import models


class Record(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(verbose_name='Title', blank=False, max_length=160)
    author = models.CharField(verbose_name='Author', blank=True, max_length=200)
    status = models.CharField(verbose_name='Reading status', blank=False, max_length=8, choices=[('To read', 'To read'), ('Reading', 'Reading'), ('Finished', 'Finished')])
    finished_on = models.DateField(verbose_name='Finished on (YYYY-MM-DD)', blank=True, null=True)
    notes = models.TextField(verbose_name='Notes', blank=True, max_length=4000)

    def __str__(self):
        return self.title

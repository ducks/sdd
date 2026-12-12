from django.conf import settings
from django.core import validators
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Record",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ('title', models.CharField(verbose_name='Title', blank=False, max_length=160)),
                ('author', models.CharField(verbose_name='Author', blank=True, max_length=200)),
                ('status', models.CharField(verbose_name='Reading status', blank=False, max_length=8, choices=[('To read', 'To read'), ('Reading', 'Reading'), ('Finished', 'Finished')])),
                ('finished_on', models.DateField(verbose_name='Finished on (YYYY-MM-DD)', blank=True, null=True)),
                ('notes', models.TextField(verbose_name='Notes', blank=True, max_length=4000)),
            ],
        ),
    ]

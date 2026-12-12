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
                ('name', models.CharField(verbose_name='Item name', blank=False, max_length=120)),
                ('quantity', models.IntegerField(verbose_name='Quantity on hand', blank=False, null=False, validators=[validators.MinValueValidator(0), validators.MaxValueValidator(1000000)])),
                ('location', models.CharField(verbose_name='Storage location', blank=False, max_length=9, choices=[('Workbench', 'Workbench'), ('Cabinet', 'Cabinet'), ('Garage', 'Garage')])),
                ('reorder_at', models.IntegerField(verbose_name='Reorder threshold', blank=True, null=True, validators=[validators.MinValueValidator(0)])),
            ],
        ),
    ]

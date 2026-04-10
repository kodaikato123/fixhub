# Generated migration for fixing tenant CASCADE deletion issue

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('reports', '0001_initial'),  # Update this to match your latest migration
    ]

    operations = [
        migrations.AlterField(
            model_name='report',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='tenant_reports',
                to=settings.AUTH_USER_MODEL
            ),
        ),
    ]

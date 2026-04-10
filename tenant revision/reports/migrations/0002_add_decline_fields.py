from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('reports', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='report',
            name='counter_offer_declined',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='report',
            name='decline_reason',
            field=models.TextField(blank=True, max_length=500, null=True),
        ),
        migrations.AddField(
            model_name='report',
            name='decline_date',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]

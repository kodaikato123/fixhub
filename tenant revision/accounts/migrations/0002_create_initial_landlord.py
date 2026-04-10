from django.db import migrations
from django.conf import settings
import os

def create_initial_landlord(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    
    if not User.objects.filter(role='landlord').exists():
        username = os.environ.get('INITIAL_LANDLORD_USERNAME', 'admin')
        email = os.environ.get('INITIAL_LANDLORD_EMAIL', 'admin@fixhub.com')
        password = os.environ.get('INITIAL_LANDLORD_PASSWORD', 'admin123')
        
        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='landlord'
        )

def reverse_create_initial_landlord(apps, schema_editor):
    pass

class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_initial_landlord, reverse_create_initial_landlord),
    ]

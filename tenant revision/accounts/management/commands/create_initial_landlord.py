import os
from django.core.management.base import BaseCommand
from accounts.models import User

class Command(BaseCommand):
    help = 'Create initial landlord account'

    def handle(self, *args, **options):
        username = os.environ.get('INITIAL_LANDLORD_USERNAME', 'admin')
        email = os.environ.get('INITIAL_LANDLORD_EMAIL', 'admin@fixhub.com')
        password = os.environ.get('INITIAL_LANDLORD_PASSWORD', 'admin123')
        
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f'User {username} already exists')
            )
            return
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='landlord'
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created landlord: {username}')
        )

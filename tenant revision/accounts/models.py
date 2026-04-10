from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    ROLE_CHOICES = [
        ('tenant', 'Tenant'),
        ('landlord', 'Landlord'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    room_number = models.CharField(max_length=10, blank=True, null=True)
    contact_number = models.CharField(max_length=15, blank=True, null=True)
    is_blocked = models.BooleanField(default=False)
    blocked_at = models.DateTimeField(null=True, blank=True)
    blocked_reason = models.TextField(blank=True)
    is_checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)
    
    # Contract fields
    contract_start_date = models.DateField(null=True, blank=True)
    contract_end_date = models.DateField(null=True, blank=True)
    contract_duration_months = models.IntegerField(null=True, blank=True, help_text="Duration in months")
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"
    
    @property
    def is_landlord(self):
        return self.role == 'landlord'
    
    @property 
    def is_tenant(self):
        return self.role == 'tenant'
    
    @property
    def warning_count(self):
        try:
            return self.warnings_received.count()
        except:
            return 0
    
    def should_be_blocked(self):
        return self.warning_count >= 3 and not self.is_blocked
    
    @property
    def contract_status(self):
        """Return contract status: active, expiring_soon, expired, or none"""
        if not self.contract_end_date:
            return 'none'
        
        today = timezone.now().date()
        days_until_expiry = (self.contract_end_date - today).days
        
        if days_until_expiry < 0:
            return 'expired'
        elif days_until_expiry <= 30:
            return 'expiring_soon'
        else:
            return 'active'
    
    @property
    def days_until_contract_expires(self):
        """Return number of days until contract expires"""
        if not self.contract_end_date:
            return None
        
        today = timezone.now().date()
        return (self.contract_end_date - today).days

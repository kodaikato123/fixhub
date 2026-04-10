from django.db import models
from django.conf import settings

class FAQ(models.Model):
    CATEGORY_CHOICES = [
        ('general', 'General'),
        ('maintenance', 'Maintenance'),
        ('billing', 'Billing'),
        ('emergency', 'Emergency'),
        ('rules', 'Rules & Policies'),
        ('messaging', 'Messaging & Communication'),
    ]
    
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['category', 'order', '-created_at']
    
    def __str__(self):
        return self.question

class Hotline(models.Model):
    HOTLINE_TYPES = [
        ('emergency', 'Emergency'),
        ('maintenance', 'Maintenance'),
        ('security', 'Security'),
        ('medical', 'Medical'),
        ('fire', 'Fire Department'),
        ('police', 'Police'),
        ('general', 'General Inquiry'),
        ('dormitory', 'Dormitory Management'),
    ]
    
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    hotline_type = models.CharField(max_length=20, choices=HOTLINE_TYPES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    is_emergency = models.BooleanField(default=False)
    available_24_7 = models.BooleanField(default=False)
    operating_hours = models.CharField(max_length=100, blank=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-is_emergency', 'order', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.phone_number}"

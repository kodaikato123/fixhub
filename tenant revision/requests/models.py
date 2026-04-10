from django.db import models
from django.conf import settings

class Request(models.Model):
    REQUEST_TYPES = [
        ('ac_repair', 'Air Conditioner Repair'),
        ('ac_install', 'Air Conditioner Installation'),
        ('garage_access', 'Garage Access'),
        ('wifi_setup', 'WiFi Setup'),
        ('key_replacement', 'Key Replacement'),
        ('room_transfer', 'Room Transfer'),
        ('guest_permission', 'Guest Permission'),
        ('maintenance', 'General Maintenance'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
    ]
    
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tenant_requests'
    )
    landlord = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='landlord_requests'
    )
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    room_number = models.CharField(max_length=10)
    priority = models.CharField(
        max_length=10,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')],
        default='medium'
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    
    # Response fields
    response_message = models.TextField(blank=True, null=True)
    response_date = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_request_type_display()} - {self.tenant.username}"
    
    @property
    def status_color(self):
        colors = {
            'pending': 'warning',
            'approved': 'success',
            'declined': 'danger'
        }
        return colors.get(self.status, 'secondary')
    
    @property
    def priority_color(self):
        colors = {
            'low': 'secondary',
            'medium': 'info',
            'high': 'warning',
            'urgent': 'danger'
        }
        return colors.get(self.priority, 'secondary')

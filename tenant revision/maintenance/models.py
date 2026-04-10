from django.db import models
from django.conf import settings

class MaintenanceRequest(models.Model):
    REQUEST_TYPES = [
        ('ac_repair', 'AC Repair'),
        ('ac_install', 'AC Installation'),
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
        related_name='maintenance_requests'
    )
    landlord = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='handled_requests'
    )
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    room_number = models.CharField(max_length=10)
    available_date = models.DateField()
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

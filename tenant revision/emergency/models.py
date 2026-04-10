from django.db import models
from django.conf import settings

class EmergencyReport(models.Model):
    EMERGENCY_TYPES = [
        ('fire', 'Fire Emergency'),
        ('electrical', 'Electrical Issue'),
        ('water', 'Water Leak/Flood'),
        ('gas', 'Gas Leak'),
        ('appliance', 'Appliance Left On'),
        ('security', 'Security Issue'),
        ('medical', 'Medical Emergency'),
        ('other', 'Other Emergency'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('resolved', 'Resolved'),
        ('false_alarm', 'False Alarm'),
    ]
    
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='emergency_reports'
    )
    emergency_type = models.CharField(max_length=20, choices=EMERGENCY_TYPES)
    room_number = models.CharField(max_length=10)
    description = models.TextField()
    location_details = models.CharField(max_length=200, help_text="Specific location (e.g., Kitchen, Bathroom, etc.)")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')
    
    # Timestamps
    reported_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_emergencies'
    )
    
    class Meta:
        ordering = ['-reported_at']
    
    def __str__(self):
        return f"{self.get_emergency_type_display()} - Room {self.room_number}"
    
    @property
    def status_color(self):
        colors = {
            'active': 'danger',
            'resolved': 'success',
            'false_alarm': 'warning'
        }
        return colors.get(self.status, 'secondary')
    
    @property
    def priority_color(self):
        priority_colors = {
            'fire': 'danger',
            'electrical': 'warning',
            'water': 'info',
            'gas': 'danger',
            'appliance': 'warning',
            'security': 'danger',
            'medical': 'danger',
            'other': 'secondary'
        }
        return priority_colors.get(self.emergency_type, 'secondary')

from django.db import models
from django.conf import settings

class Warning(models.Model):
    WARNING_TYPES = [
        ('noise', 'Noise Complaint'),
        ('cleanliness', 'Cleanliness Issue'),
        ('damage', 'Property Damage'),
        ('behavior', 'Inappropriate Behavior'),
        ('violation', 'Rule Violation'),
        ('other', 'Other'),
    ]
    
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='warnings_received'
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='warnings_issued'
    )
    warning_type = models.CharField(max_length=20, choices=WARNING_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.IntegerField(default=1, help_text="1=Minor, 2=Moderate, 3=Severe")
    issued_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-issued_at']
    
    def __str__(self):
        return f"Warning #{self.id} - {self.tenant.username} ({self.get_warning_type_display()})"

class Appeal(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='appeals'
    )
    reason = models.TextField(help_text="Explain why you believe the block should be lifted")
    additional_info = models.TextField(blank=True, help_text="Any additional information")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Review fields
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appeals_reviewed'
    )
    review_notes = models.TextField(blank=True)
    
    # Timestamps
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"Appeal by {self.tenant.username} - {self.get_status_display()}"

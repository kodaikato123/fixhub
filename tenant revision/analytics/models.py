from django.db import models
from django.utils import timezone
from django.conf import settings

class SystemAnalytics(models.Model):
    date = models.DateField(default=timezone.now)
    total_reports = models.IntegerField(default=0)
    pending_reports = models.IntegerField(default=0)
    completed_reports = models.IntegerField(default=0)
    archived_reports = models.IntegerField(default=0)
    total_maintenance_requests = models.IntegerField(default=0)
    total_users = models.IntegerField(default=0)
    total_tenants = models.IntegerField(default=0)
    total_warnings = models.IntegerField(default=0)
    emergency_reports = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['date']
        ordering = ['-date']
    
    def __str__(self):
        return f"Analytics for {self.date}"

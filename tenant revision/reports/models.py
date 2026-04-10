from django.db import models
from django.conf import settings
from django.utils import timezone

class Report(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ongoing', 'Ongoing'),
        ('done', 'Done'),
    ]
    
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True, 
        related_name='tenant_reports'
    )
    landlord = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='landlord_reports'
    )
    room_number = models.CharField(max_length=10)
    problem_description = models.TextField()
    image = models.ImageField(upload_to='report_images/', blank=True, null=True)
    date_posted = models.DateTimeField(auto_now_add=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    counter_offer = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_accepted = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    counter_offer_declined = models.BooleanField(default=False)
    decline_reason = models.TextField(blank=True, null=True, max_length=500)
    decline_date = models.DateTimeField(blank=True, null=True)
    price_updated = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    is_archived = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True, blank=True)
    archived_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='archived_reports')
    negotiation_terms = models.TextField(blank=True, null=True, help_text="Additional terms for negotiation")
    terms_accepted = models.BooleanField(default=False)
    terms_declined = models.BooleanField(default=False)
    negotiation_history = models.JSONField(default=list, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-date_posted']
    
    def __str__(self):
        return f"Report #{self.id} - {self.tenant.username} - Room {self.room_number}"
    
    def save(self, *args, **kwargs):
        if not self.room_number and self.tenant.room_number:
            self.room_number = self.tenant.room_number
        # Track if price was updated
        if self.pk:
            old_instance = Report.objects.get(pk=self.pk)
            if old_instance.price != self.price and self.price is not None:
                self.price_updated = True
        super().save(*args, **kwargs)
    
    def archive(self, user):
        """Archive this report"""
        self.is_archived = True
        self.archived_at = timezone.now()
        self.archived_by = user
        self.save()
    
    def add_negotiation_entry(self, user, action, terms=None, comment=None):
        """Add entry to negotiation history"""
        entry = {
            'timestamp': timezone.now().isoformat(),
            'user': user.username,
            'action': action,  # 'propose', 'accept', 'decline', 'modify'
            'terms': terms,
            'comment': comment
        }
        if not self.negotiation_history:
            self.negotiation_history = []
        self.negotiation_history.append(entry)
        self.save()

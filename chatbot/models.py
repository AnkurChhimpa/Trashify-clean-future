from django.db import models
from django.contrib.auth.models import User

class GovWasteReport(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('cleaned', 'Cleaned'),
    ]

    image = models.TextField(blank=True)  # Base64 encrypted string
    waste_type = models.CharField(max_length=100)
    location = models.CharField(max_length=500, default='Unknown Location')
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.waste_type} - {self.status} ({self.timestamp.strftime('%Y-%m-%d %H:%M')})"

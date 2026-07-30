from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    organization = models.CharField(max_length=200, default='Global Pharma Inc.')
    role = models.CharField(max_length=100, default='Clinical Data Manager')
    avatar_color = models.CharField(max_length=20, default='#0d6efd')

    def __str__(self):
        return f"{self.user.username} ({self.role})"

from django.db import models
from django.contrib.auth.models import User
from upload.models import Dataset

class AnomalyRecord(models.Model):
    STATUS_CHOICES = [
        ('Open', 'Open / Under Review'),
        ('Accepted', 'Accepted Anomaly'),
        ('Rejected', 'Rejected (False Positive)'),
        ('Resolved', 'Resolved / Data Corrected')
    ]

    RISK_LEVEL_CHOICES = [
        ('Green', 'Low Risk (0-30)'),
        ('Yellow', 'Medium Risk (31-60)'),
        ('Orange', 'High Risk (61-80)'),
        ('Red', 'Critical Risk (81-100)')
    ]

    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='anomalies')
    record_index = models.IntegerField(default=0)
    patient_id = models.CharField(max_length=100, default='UNKNOWN')
    visit_number = models.CharField(max_length=100, default='Baseline')
    site_id = models.CharField(max_length=100, default='Site_001')
    
    issue_category = models.CharField(max_length=200, default='AI Anomaly')
    rule_triggered = models.CharField(max_length=100, default='RULE_00')
    original_value = models.CharField(max_length=255, default='N/A')
    expected_range = models.CharField(max_length=255, default='Per Protocol')
    
    risk_score = models.FloatField(default=0.0)
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, default='Green')
    ai_confidence = models.FloatField(default=90.0)
    
    explanation = models.TextField(blank=True)
    
    reviewer_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    reviewer_comment = models.TextField(blank=True, default='')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_anomalies')
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-risk_score', 'patient_id']

    def __str__(self):
        return f"Patient {self.patient_id} - {self.issue_category} (Score: {self.risk_score})"

class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] {self.action}"

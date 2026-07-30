from django.db import models
from django.contrib.auth.models import User

class Dataset(models.Model):
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='datasets/')
    file_format = models.CharField(max_length=10, choices=[('CSV', 'CSV'), ('EXCEL', 'Excel'), ('JSON', 'JSON')])
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets', null=True, blank=True)
    
    # Metadata stats
    total_records = models.IntegerField(default=0)
    total_columns = models.IntegerField(default=0)
    file_size_kb = models.FloatField(default=0.0)
    missing_pct = models.FloatField(default=0.0)
    duplicate_pct = models.FloatField(default=0.0)
    
    numeric_cols_count = models.IntegerField(default=0)
    date_cols_count = models.IntegerField(default=0)
    categorical_cols_count = models.IntegerField(default=0)
    
    is_processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} ({self.total_records} rows, {self.uploaded_at.strftime('%Y-%m-%d %H:%M')})"

class DatasetColumn(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='columns')
    column_name = models.CharField(max_length=255)
    detected_type = models.CharField(max_length=50) # Numeric, Date, Categorical, String
    missing_count = models.IntegerField(default=0)
    missing_pct = models.FloatField(default=0.0)
    unique_count = models.IntegerField(default=0)
    sample_values = models.JSONField(default=list, blank=True)

    def __str__(self):
        return f"{self.column_name} ({self.detected_type}) - {self.dataset.title}"

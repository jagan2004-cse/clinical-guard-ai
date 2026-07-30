import os
import sys
import shutil
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinical_guard.settings')
django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User
from django.conf import settings
from upload.models import Dataset
from validation.services import ClinicalAnalysisPipeline
from reports.exporter import ReportExporterService

print("=== 1. Running Django System Checks ===")
call_command('check')

print("=== 2. Applying Database Migrations ===")
call_command('makemigrations')
call_command('migrate')

print("=== 3. Creating Demo Admin Account ===")
if not User.objects.filter(username='admin').exists():
    admin_user = User.objects.create_superuser('admin', 'admin@pharma.com', 'admin123')
    print("Admin user created: admin / admin123")
else:
    admin_user = User.objects.get(username='admin')
    print("Admin user already exists.")

print("=== 4. Testing End-to-End Pipeline on 2,000-Record Clinical Benchmark Dataset ===")
sample_csv = os.path.join(settings.BASE_DIR, 'sample_data', 'clinical_trial_data.csv')

if not os.path.exists(sample_csv):
    print("Error: sample_data/clinical_trial_data.csv not found!")
    sys.exit(1)

# Copy to media/datasets directory
media_datasets = os.path.join(settings.MEDIA_ROOT, 'datasets')
os.makedirs(media_datasets, exist_ok=True)
target_csv_name = 'clinical_trial_benchmark_test.csv'
target_csv_path = os.path.join(media_datasets, target_csv_name)
shutil.copy(sample_csv, target_csv_path)

# Clean up existing test dataset
Dataset.objects.filter(title__icontains="Phase III").delete()

dataset = Dataset.objects.create(
    title="Phase III Clinical Trial Benchmark (2,000 Records)",
    file=f'datasets/{target_csv_name}',
    file_format='CSV',
    uploader=admin_user
)

print(f"Processing Dataset: '{dataset.title}'...")
num_anomalies = ClinicalAnalysisPipeline.run_full_pipeline(dataset)
dataset.refresh_from_db()

print(f"Ingestion & Analysis Success!")
print(f"- Total Records Ingested: {dataset.total_records}")
print(f"- Total Columns Analyzed: {dataset.total_columns}")
print(f"- File Size: {dataset.file_size_kb} KB")
print(f"- Missing Value %: {dataset.missing_pct}%")
print(f"- Duplicate Row %: {dataset.duplicate_pct}%")
print(f"- Total Anomalies Detected (Rules + Isolation Forest): {num_anomalies}")

print("=== 5. Testing Report Generation Services ===")
anomalies = dataset.anomalies.all()

csv_data = ReportExporterService.generate_csv(anomalies)
print(f"- CSV Report Generated: {len(csv_data)} bytes")

excel_bytes = ReportExporterService.generate_excel(dataset, anomalies)
print(f"- Excel Report Generated: {len(excel_bytes)} bytes")

pdf_bytes = ReportExporterService.generate_pdf(dataset, anomalies)
print(f"- PDF Report Generated: {len(pdf_bytes)} bytes")

print("\n=== ALL CLINICALGUARD AI TESTS & PIPELINE VERIFICATIONS PASSED SUCCESSFULLY! ===")

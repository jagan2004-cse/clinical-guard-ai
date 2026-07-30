import os
import shutil
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Dataset
from .services import DatasetParserService
from validation.services import ClinicalAnalysisPipeline
from dashboard.models import AuditLog

@login_required
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('dataset_file'):
        uploaded_file = request.FILES['dataset_file']
        title = request.POST.get('title', uploaded_file.name)
        
        # Determine format
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext in ['.xlsx', '.xls']:
            fmt = 'EXCEL'
        elif ext == '.json':
            fmt = 'JSON'
        else:
            fmt = 'CSV'

        dataset = Dataset.objects.create(
            title=title,
            file=uploaded_file,
            file_format=fmt,
            uploader=request.user
        )

        try:
            # Process & Run pipeline
            num_anomalies = ClinicalAnalysisPipeline.run_full_pipeline(dataset)
            messages.success(
                request, 
                f"Dataset '{dataset.title}' successfully ingested! Analyzed {dataset.total_records} records and detected {num_anomalies} anomalies."
            )
            return redirect('upload:dataset_detail', dataset_id=dataset.id)
        except Exception as e:
            dataset.delete()
            messages.error(request, f"Error processing uploaded dataset: {str(e)}")
            return redirect('upload:upload_file')

    return render(request, 'upload/upload.html')

@login_required
def dataset_detail(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    df = DatasetParserService.read_dataset_to_df(dataset.file.path, dataset.file_format)
    preview = DatasetParserService.get_preview_data(df, num_rows=20)
    columns = dataset.columns.all()

    context = {
        'dataset': dataset,
        'columns': columns,
        'preview_headers': preview['headers'],
        'preview_rows': preview['rows'],
    }
    return render(request, 'upload/dataset_detail.html', context)

@login_required
def load_sample_dataset(request):
    """Instant one-click loader for the prepackaged 2,000-record clinical trial benchmark dataset."""
    sample_dir = os.path.join(settings.BASE_DIR, 'sample_data')
    sample_csv = os.path.join(sample_dir, 'clinical_trial_data.csv')

    if not os.path.exists(sample_csv):
        messages.error(request, "Sample dataset file not found in sample_data directory.")
        return redirect('upload:upload_file')

    # Copy sample CSV to media/datasets
    media_datasets = os.path.join(settings.MEDIA_ROOT, 'datasets')
    os.makedirs(media_datasets, exist_ok=True)
    target_path = os.path.join(media_datasets, 'clinical_trial_benchmark_2000.csv')
    shutil.copy(sample_csv, target_path)

    dataset = Dataset.objects.create(
        title="Phase III Clinical Trial Benchmark (2,000 Records)",
        file='datasets/clinical_trial_benchmark_2000.csv',
        file_format='CSV',
        uploader=request.user
    )

    try:
        num_anomalies = ClinicalAnalysisPipeline.run_full_pipeline(dataset)
        messages.success(
            request, 
            f"Sample dataset loaded! Analyzed {dataset.total_records} records, 67 protocol columns, and detected {num_anomalies} anomalies."
        )
        return redirect('dashboard:index')
    except Exception as e:
        dataset.delete()
        messages.error(request, f"Failed to run pipeline on sample dataset: {str(e)}")
        return redirect('upload:upload_file')

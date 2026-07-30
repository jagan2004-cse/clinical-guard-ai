import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Count, Avg, Q, Sum
from upload.models import Dataset
from .models import AnomalyRecord, AuditLog
from validation.services import ClinicalAnalysisPipeline

@login_required
def index(request):
    """Main Executive Analytics Dashboard."""
    dataset_id = request.GET.get('dataset_id')
    datasets = Dataset.objects.filter(is_processed=True)
    
    if not datasets.exists():
        return render(request, 'dashboard/empty.html')

    if dataset_id:
        active_dataset = get_object_or_404(Dataset, id=dataset_id)
    else:
        active_dataset = datasets.first()

    anomalies = active_dataset.anomalies.all()

    # KPI Statistics
    total_records = active_dataset.total_records
    total_columns = active_dataset.total_columns
    missing_pct = active_dataset.missing_pct
    duplicate_pct = active_dataset.duplicate_pct

    total_anomalies_count = anomalies.count()
    rule_violations_count = anomalies.exclude(rule_triggered='AI_MODEL').count()
    ai_anomalies_count = anomalies.filter(rule_triggered='AI_MODEL').count()

    green_count = anomalies.filter(risk_level='Green').count()
    yellow_count = anomalies.filter(risk_level='Yellow').count()
    orange_count = anomalies.filter(risk_level='Orange').count()
    red_count = anomalies.filter(risk_level='Red').count()

    avg_risk_score = anomalies.aggregate(Avg('risk_score'))['risk_score__avg'] or 0.0
    avg_risk_score = round(avg_risk_score, 1)

    # Chart Data 1: Risk Distribution (Pie/Donut)
    risk_distribution = {
        'labels': ['Low Risk (Green)', 'Medium Risk (Yellow)', 'High Risk (Orange)', 'Critical Risk (Red)'],
        'data': [green_count, yellow_count, orange_count, red_count],
        'colors': ['#198754', '#ffc107', '#fd7e14', '#dc3545']
    }

    # Chart Data 2: Anomaly Categories (Bar Chart)
    category_counts = anomalies.values('issue_category').annotate(count=Count('id')).order_by('-count')[:6]
    cat_labels = [c['issue_category'] for c in category_counts]
    cat_data = [c['count'] for c in category_counts]

    # Chart Data 3: Review Status Distribution
    open_cnt = anomalies.filter(reviewer_status='Open').count()
    accepted_cnt = anomalies.filter(reviewer_status='Accepted').count()
    rejected_cnt = anomalies.filter(reviewer_status='Rejected').count()
    resolved_cnt = anomalies.filter(reviewer_status='Resolved').count()

    status_distribution = {
        'labels': ['Open Review', 'Accepted Anomaly', 'Rejected (False Positive)', 'Resolved / Corrected'],
        'data': [open_cnt, accepted_cnt, rejected_cnt, resolved_cnt],
        'colors': ['#0d6efd', '#fd7e14', '#6c757d', '#198754']
    }

    # Top High Risk Patients Table preview
    top_high_risk = anomalies.order_by('-risk_score')[:10]

    context = {
        'datasets': datasets,
        'active_dataset': active_dataset,
        'total_records': total_records,
        'total_columns': total_columns,
        'missing_pct': missing_pct,
        'duplicate_pct': duplicate_pct,
        'total_anomalies_count': total_anomalies_count,
        'rule_violations_count': rule_violations_count,
        'ai_anomalies_count': ai_anomalies_count,
        'green_count': green_count,
        'yellow_count': yellow_count,
        'orange_count': orange_count,
        'red_count': red_count,
        'avg_risk_score': avg_risk_score,
        'risk_dist_json': json.dumps(risk_distribution),
        'cat_labels_json': json.dumps(cat_labels),
        'cat_data_json': json.dumps(cat_data),
        'status_dist_json': json.dumps(status_distribution),
        'top_high_risk': top_high_risk,
    }

    return render(request, 'dashboard/index.html', context)

@login_required
def reviewer_dashboard(request):
    """Interactive Data Reviewer Workspace & Anomaly Table."""
    dataset_id = request.GET.get('dataset_id')
    status_filter = request.GET.get('status', 'ALL')
    risk_filter = request.GET.get('risk', 'ALL')
    search_query = request.GET.get('q', '').strip()

    datasets = Dataset.objects.filter(is_processed=True)
    if not datasets.exists():
        return render(request, 'dashboard/empty.html')

    if dataset_id:
        active_dataset = get_object_or_404(Dataset, id=dataset_id)
    else:
        active_dataset = datasets.first()

    qs = active_dataset.anomalies.all()

    if status_filter != 'ALL':
        qs = qs.filter(reviewer_status=status_filter)
    if risk_filter != 'ALL':
        qs = qs.filter(risk_level=risk_filter)
    if search_query:
        qs = qs.filter(
            Q(patient_id__icontains=search_query) |
            Q(issue_category__icontains=search_query) |
            Q(explanation__icontains=search_query) |
            Q(rule_triggered__icontains=search_query)
        )

    context = {
        'datasets': datasets,
        'active_dataset': active_dataset,
        'anomalies': qs[:300], # Limit display for crisp performance
        'selected_status': status_filter,
        'selected_risk': risk_filter,
        'search_query': search_query,
        'total_count': qs.count(),
    }
    return render(request, 'reviewer/reviewer.html', context)

@login_required
def update_anomaly_action(request, anomaly_id):
    """AJAX endpoint to update reviewer action (Accept, Reject, Resolve) & comment."""
    if request.method == 'POST':
        anomaly = get_object_or_404(AnomalyRecord, id=anomaly_id)
        new_status = request.POST.get('status')
        comment = request.POST.get('comment', '').strip()

        if new_status in ['Open', 'Accepted', 'Rejected', 'Resolved']:
            anomaly.reviewer_status = new_status
            if comment:
                anomaly.reviewer_comment = comment
            anomaly.reviewed_by = request.user
            anomaly.save()

            AuditLog.objects.create(
                user=request.user,
                action=f"Updated Anomaly ID #{anomaly.id} Status to '{new_status}'",
                details=f"Patient: {anomaly.patient_id}, Comment: {comment}"
            )

            return JsonResponse({'success': True, 'new_status': new_status, 'message': 'Status updated successfully!'})

    return JsonResponse({'success': False, 'error': 'Invalid request.'}, status=400)

@login_required
def rerun_pipeline(request, dataset_id):
    """Admin feature: re-executes validation engine and AI anomaly detection."""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    try:
        num_anomalies = ClinicalAnalysisPipeline.run_full_pipeline(dataset)
        messages.success(request, f"Pipeline re-run completed! Regenerated {num_anomalies} anomaly records for '{dataset.title}'.")
    except Exception as e:
        messages.error(request, f"Error re-running pipeline: {str(e)}")
    return redirect('dashboard:reviewer')

@login_required
def delete_dataset(request, dataset_id):
    """Admin feature: deletes dataset and associated anomalies."""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    title = dataset.title
    dataset.delete()
    messages.info(request, f"Dataset '{title}' deleted.")
    return redirect('dashboard:index')

@login_required
def audit_logs(request):
    """View administrative audit trail."""
    logs = AuditLog.objects.all()[:200]
    return render(request, 'dashboard/audit_logs.html', {'logs': logs})

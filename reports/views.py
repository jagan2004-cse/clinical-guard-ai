from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from upload.models import Dataset
from .exporter import ReportExporterService

@login_required
def export_csv(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    anomalies = dataset.anomalies.all()
    csv_data = ReportExporterService.generate_csv(anomalies)

    response = HttpResponse(csv_data, content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="ClinicalGuard_Report_{dataset.id}.csv"'
    return response

@login_required
def export_excel(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    anomalies = dataset.anomalies.all()
    excel_data = ReportExporterService.generate_excel(dataset, anomalies)

    response = HttpResponse(
        excel_data,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="ClinicalGuard_Report_{dataset.id}.xlsx"'
    return response

@login_required
def export_pdf(request, dataset_id):
    dataset = get_object_or_404(Dataset, id=dataset_id)
    anomalies = dataset.anomalies.all()
    pdf_data = ReportExporterService.generate_pdf(dataset, anomalies)

    response = HttpResponse(pdf_data, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ClinicalGuard_Quality_Report_{dataset.id}.pdf"'
    return response

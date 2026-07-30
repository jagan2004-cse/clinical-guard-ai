from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('reviewer/', views.reviewer_dashboard, name='reviewer'),
    path('update-action/<int:anomaly_id>/', views.update_anomaly_action, name='update_action'),
    path('rerun/<int:dataset_id>/', views.rerun_pipeline, name='rerun'),
    path('delete/<int:dataset_id>/', views.delete_dataset, name='delete_dataset'),
    path('audit-logs/', views.audit_logs, name='audit_logs'),
]

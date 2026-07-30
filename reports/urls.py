from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('csv/<int:dataset_id>/', views.export_csv, name='export_csv'),
    path('excel/<int:dataset_id>/', views.export_excel, name='export_excel'),
    path('pdf/<int:dataset_id>/', views.export_pdf, name='export_pdf'),
]

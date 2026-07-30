from django.urls import path
from . import views

app_name = 'upload'

urlpatterns = [
    path('', views.upload_file, name='upload_file'),
    path('<int:dataset_id>/', views.dataset_detail, name='dataset_detail'),
    path('load-sample/', views.load_sample_dataset, name='load_sample'),
]

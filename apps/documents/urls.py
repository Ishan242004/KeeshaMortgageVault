from django.urls import path

from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.document_list_upload_view, name='list'),
    path('<int:pk>/download/', views.download_document_view, name='download'),
    path('<int:pk>/delete/', views.delete_document_view, name='delete'),
]

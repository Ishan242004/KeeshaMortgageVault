from django.urls import path

from . import views

app_name = 'consultations'

urlpatterns = [
    path('', views.consultation_list_book_view, name='list'),
    path('<int:pk>/cancel/', views.cancel_consultation_view, name='cancel'),
]

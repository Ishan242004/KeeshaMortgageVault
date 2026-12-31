from django.urls import path

from . import views

app_name = 'mortgages'

urlpatterns = [
    path('', views.loan_list_view, name='list'),
    path('calculator/', views.emi_calculator_view, name='calculator'),
    path('calculator/<int:pk>/delete/', views.delete_calculation_view, name='delete_calculation'),
    path('<slug:slug>/', views.loan_detail_view, name='detail'),
]

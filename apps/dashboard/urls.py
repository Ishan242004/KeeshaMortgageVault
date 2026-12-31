from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.customer_dashboard_view, name='home'),
    path('staff/', views.staff_dashboard_view, name='staff_home'),
    path('staff/customers/', views.staff_customers_view, name='staff_customers'),
    path('staff/loan-requests/', views.staff_loan_requests_view, name='staff_loan_requests'),
    path('staff/loan-requests/<int:pk>/', views.staff_loan_request_update_view, name='staff_loan_request_update'),
    path('staff/documents/', views.staff_documents_view, name='staff_documents'),
    path('staff/documents/<int:pk>/', views.staff_document_review_view, name='staff_document_review'),
    path('staff/consultations/', views.staff_consultations_view, name='staff_consultations'),
    path('staff/consultations/<int:pk>/', views.staff_consultation_update_view, name='staff_consultation_update'),
    path('staff/enquiries/', views.staff_enquiries_view, name='staff_enquiries'),
    path('staff/enquiries/<int:pk>/', views.staff_enquiry_update_view, name='staff_enquiry_update'),
    path('staff/mortgages/', views.staff_mortgages_view, name='staff_mortgages'),
    path('staff/mortgages/add/', views.staff_mortgage_create_view, name='staff_mortgage_create'),
    path('staff/mortgages/<int:pk>/edit/', views.staff_mortgage_edit_view, name='staff_mortgage_edit'),
]

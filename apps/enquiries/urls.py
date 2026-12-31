from django.urls import path

from . import views

app_name = 'enquiries'

urlpatterns = [
    path('loan-request/', views.submit_loan_request_view, name='loan_request'),
    path('loan-request/<int:pk>/', views.loan_request_detail_view, name='loan_request_detail'),
    path('my-requests/', views.my_requests_view, name='my_requests'),
    path('contact/', views.contact_enquiry_view, name='contact'),
]

from django.contrib import admin

from .models import Enquiry, LoanRequest


@admin.register(LoanRequest)
class LoanRequestAdmin(admin.ModelAdmin):
    list_display = ('reference_code', 'user', 'loan_option', 'requested_amount', 'preferred_tenure_years', 'status', 'created_at')
    list_filter = ('status', 'employment_status', 'created_at')
    search_fields = ('reference_code', 'user__username', 'user__email', 'property_location')
    readonly_fields = ('reference_code', 'created_at', 'updated_at')


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('subject', 'name', 'email', 'message')
    readonly_fields = ('created_at', 'updated_at')

from django.contrib import admin

from .models import CustomerDocument


@admin.register(CustomerDocument)
class CustomerDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'document_type', 'loan_request', 'status', 'uploaded_at')
    list_filter = ('status', 'document_type', 'uploaded_at')
    search_fields = ('title', 'user__username', 'user__email', 'loan_request__reference_code')
    readonly_fields = ('uploaded_at', 'reviewed_at')

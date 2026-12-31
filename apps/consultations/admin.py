from django.contrib import admin

from .models import Consultation


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('topic', 'user', 'consultation_type', 'preferred_date', 'preferred_time_slot', 'status', 'assigned_advisor')
    list_filter = ('status', 'consultation_type', 'preferred_date')
    search_fields = ('topic', 'user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')

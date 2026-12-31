from django.contrib import admin

from .models import EMICalculation, LoanOption


@admin.register(LoanOption)
class LoanOptionAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'interest_rate', 'min_amount', 'max_amount', 'is_featured', 'is_active')
    list_filter = ('category', 'is_featured', 'is_active')
    search_fields = ('name', 'short_description', 'description')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(EMICalculation)
class EMICalculationAdmin(admin.ModelAdmin):
    list_display = ('user', 'loan_option', 'loan_amount', 'annual_interest_rate', 'tenure_years', 'monthly_emi', 'created_at')
    list_filter = ('tenure_years', 'created_at')
    search_fields = ('user__username', 'user__email', 'loan_option__name')
    readonly_fields = ('created_at',)

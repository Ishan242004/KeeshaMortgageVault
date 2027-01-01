from django import forms

from .models import LoanOption


class EMICalculatorForm(forms.Form):
    """Validates inputs for interactive and server-side EMI calculation."""

    loan_option = forms.ModelChoiceField(
        queryset=LoanOption.objects.filter(is_active=True),
        required=False,
        empty_label='Custom Rate (No Specific Loan Product)',
    )
    loan_amount = forms.DecimalField(
        min_value=1000,
        max_value=50000000,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={'min': '1000', 'max': '50000000', 'step': '1000', 'placeholder': 'Enter loan amount'}
        ),
    )
    annual_interest_rate = forms.DecimalField(
        min_value=0,
        max_value=40,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={'min': '0', 'max': '40', 'step': '0.05', 'placeholder': 'Enter annual rate (%)'}
        ),
    )
    tenure_years = forms.IntegerField(
        min_value=1,
        max_value=40,
        widget=forms.NumberInput(
            attrs={'min': '1', 'max': '40', 'step': '1', 'placeholder': 'Enter tenure (years)'}
        ),
    )


class LoanOptionForm(forms.ModelForm):
    """Staff management form for creating or updating mortgage loan products."""

    class Meta:
        model = LoanOption
        fields = (
            'name',
            'category',
            'short_description',
            'description',
            'interest_rate',
            'min_amount',
            'max_amount',
            'min_tenure_years',
            'max_tenure_years',
            'processing_fee_percent',
            'eligibility_summary',
            'required_documents_summary',
            'is_featured',
            'is_active',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'eligibility_summary': forms.Textarea(attrs={'rows': 3}),
            'required_documents_summary': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned = super().clean()
        min_amt = cleaned.get('min_amount')
        max_amt = cleaned.get('max_amount')
        min_ten = cleaned.get('min_tenure_years')
        max_ten = cleaned.get('max_tenure_years')
        if min_amt is not None and max_amt is not None and min_amt > max_amt:
            self.add_error('max_amount', 'Maximum amount must be greater than or equal to minimum amount.')
        if min_ten is not None and max_ten is not None and min_ten > max_ten:
            self.add_error('max_tenure_years', 'Maximum tenure must be greater than or equal to minimum tenure.')
        return cleaned

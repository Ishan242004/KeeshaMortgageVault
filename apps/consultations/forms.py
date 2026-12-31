from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.mortgages.models import LoanOption

from .models import Consultation

User = get_user_model()


class ConsultationBookingForm(forms.ModelForm):
    """Customer form to book a mortgage consultation."""

    loan_option = forms.ModelChoiceField(
        queryset=LoanOption.objects.filter(is_active=True),
        required=False,
        empty_label='General Mortgage Advice',
    )

    class Meta:
        model = Consultation
        fields = (
            'loan_option',
            'consultation_type',
            'preferred_date',
            'preferred_time_slot',
            'topic',
            'notes',
        )
        widgets = {
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
            'topic': forms.TextInput(attrs={'placeholder': 'e.g., First-time buyer eligibility & EMI plan'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any questions or context you want the advisor to prepare...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preferred_date'].widget.attrs['min'] = timezone.localdate().isoformat()

    def clean_preferred_date(self):
        chosen_date = self.cleaned_data['preferred_date']
        if chosen_date < timezone.localdate():
            raise forms.ValidationError('Please select today or a future date for your consultation.')
        return chosen_date


class ConsultationStaffForm(forms.ModelForm):
    """Staff management form for confirming, assigning, and annotating consultations."""

    class Meta:
        model = Consultation
        fields = ('status', 'assigned_advisor', 'preferred_date', 'preferred_time_slot', 'staff_notes')
        widgets = {
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
            'staff_notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_advisor'].queryset = User.objects.filter(is_staff=True, is_active=True)
        self.fields['assigned_advisor'].required = False

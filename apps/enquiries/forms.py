from django import forms

from apps.mortgages.models import LoanOption

from .models import Enquiry, LoanRequest


class LoanRequestForm(forms.ModelForm):
    """Customer form to submit a formal mortgage or loan request."""

    loan_option = forms.ModelChoiceField(
        queryset=LoanOption.objects.filter(is_active=True),
        required=True,
        empty_label='Select a mortgage / loan option',
    )

    class Meta:
        model = LoanRequest
        fields = (
            'loan_option',
            'requested_amount',
            'preferred_tenure_years',
            'monthly_income',
            'employment_status',
            'property_location',
            'property_value',
            'notes',
        )
        widgets = {
            'requested_amount': forms.NumberInput(attrs={'min': '1000', 'step': '500'}),
            'preferred_tenure_years': forms.NumberInput(attrs={'min': '1', 'max': '40'}),
            'monthly_income': forms.NumberInput(attrs={'min': '0', 'step': '100'}),
            'property_value': forms.NumberInput(attrs={'min': '0', 'step': '1000'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share any special requirements or preferred timeline...'}),
        }


class LoanRequestStaffForm(forms.ModelForm):
    """Staff review form to update loan request status and remarks."""

    class Meta:
        model = LoanRequest
        fields = ('status', 'staff_remarks')
        widgets = {
            'staff_remarks': forms.Textarea(attrs={'rows': 3}),
        }


class EnquiryForm(forms.ModelForm):
    """Public or customer contact enquiry form."""

    class Meta:
        model = Enquiry
        fields = ('name', 'email', 'phone', 'subject', 'message')
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'How can our mortgage advisors help you?'}),
        }


class EnquiryStaffForm(forms.ModelForm):
    """Staff management form for responding to customer enquiries."""

    class Meta:
        model = Enquiry
        fields = ('status', 'admin_reply')
        widgets = {
            'admin_reply': forms.Textarea(attrs={'rows': 4}),
        }

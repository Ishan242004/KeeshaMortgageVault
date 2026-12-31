from django import forms

from apps.enquiries.models import LoanRequest

from .models import CustomerDocument


class DocumentUploadForm(forms.ModelForm):
    """Customer form to upload supporting files safely scoped to their own loan requests."""

    class Meta:
        model = CustomerDocument
        fields = ('loan_request', 'document_type', 'title', 'file', 'notes')
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional note about this document...'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['loan_request'].required = False
        self.fields['loan_request'].empty_label = 'General Profile Document (Not tied to a specific request)'
        if user is not None:
            self.fields['loan_request'].queryset = LoanRequest.objects.filter(user=user)
        else:
            self.fields['loan_request'].queryset = LoanRequest.objects.none()


class DocumentReviewForm(forms.ModelForm):
    """Staff review form to verify or reject a customer document."""

    class Meta:
        model = CustomerDocument
        fields = ('status', 'review_notes')
        widgets = {
            'review_notes': forms.Textarea(attrs={'rows': 3}),
        }

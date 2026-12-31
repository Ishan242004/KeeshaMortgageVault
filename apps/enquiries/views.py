from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.mortgages.models import LoanOption

from .forms import EnquiryForm, LoanRequestForm
from .models import Enquiry, LoanRequest


@login_required
def submit_loan_request_view(request):
    """Allow an authenticated customer to submit a formal loan request."""
    initial = {}
    loan_slug = request.GET.get('loan', '').strip()
    if loan_slug:
        loan_opt = LoanOption.objects.filter(slug=loan_slug, is_active=True).first()
        if loan_opt:
            initial['loan_option'] = loan_opt

    raw_amount = request.GET.get('amount', '').strip()
    if raw_amount:
        try:
            initial['requested_amount'] = Decimal(raw_amount)
        except InvalidOperation:
            pass

    raw_tenure = request.GET.get('tenure', '').strip()
    if raw_tenure.isdigit():
        initial['preferred_tenure_years'] = int(raw_tenure)

    profile = getattr(request.user, 'profile', None)
    if profile:
        if profile.monthly_income is not None:
            initial.setdefault('monthly_income', profile.monthly_income)
        if profile.employment_type:
            initial.setdefault('employment_status', profile.employment_type)
        if profile.city:
            initial.setdefault('property_location', profile.city)

    if request.method == 'POST':
        form = LoanRequestForm(request.POST)
        if form.is_valid():
            loan_request = form.save(commit=False)
            loan_request.user = request.user
            loan_request.save()
            messages.success(
                request,
                f'Loan request {loan_request.reference_code} submitted! You can now upload supporting documents.',
            )
            return redirect('enquiries:loan_request_detail', pk=loan_request.pk)
    else:
        form = LoanRequestForm(initial=initial)

    return render(request, 'enquiries/loan_request_form.html', {'form': form})


@login_required
def my_requests_view(request):
    """List loan requests and tracked enquiries belonging to the current customer."""
    loan_requests = LoanRequest.objects.filter(user=request.user).select_related('loan_option')
    enquiries = Enquiry.objects.filter(user=request.user)
    return render(
        request,
        'enquiries/my_requests.html',
        {
            'loan_requests': loan_requests,
            'enquiries': enquiries,
        },
    )


@login_required
def loan_request_detail_view(request, pk):
    """Display details and linked documents for a single customer-owned loan request."""
    loan_request = get_object_or_404(
        LoanRequest.objects.select_related('loan_option'),
        pk=pk,
        user=request.user,
    )
    documents = loan_request.documents.all()
    return render(
        request,
        'enquiries/loan_request_detail.html',
        {
            'loan_request': loan_request,
            'documents': documents,
        },
    )


def contact_enquiry_view(request):
    """Allow visitors or logged-in customers to submit general mortgage enquiries."""
    initial = {}
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        initial = {
            'name': request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'phone': profile.phone if profile else '',
        }

    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            if request.user.is_authenticated:
                enquiry.user = request.user
            enquiry.save()
            messages.success(
                request,
                'Your enquiry has been received. A KeeshaMortgageVault advisor will respond shortly.',
            )
            return redirect('enquiries:contact')
    else:
        form = EnquiryForm(initial=initial)

    recent_enquiries = (
        Enquiry.objects.filter(user=request.user)[:5]
        if request.user.is_authenticated
        else []
    )

    return render(
        request,
        'enquiries/contact.html',
        {
            'form': form,
            'recent_enquiries': recent_enquiries,
        },
    )

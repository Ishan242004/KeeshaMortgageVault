from functools import wraps

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.consultations.forms import ConsultationStaffForm
from apps.consultations.models import Consultation
from apps.documents.forms import DocumentReviewForm
from apps.documents.models import CustomerDocument
from apps.enquiries.forms import EnquiryStaffForm, LoanRequestStaffForm
from apps.enquiries.models import Enquiry, LoanRequest
from apps.mortgages.forms import LoanOptionForm
from apps.mortgages.models import EMICalculation, LoanOption

User = get_user_model()


def staff_required(view_func):
    """Ensure the user is authenticated and authorized as staff (returns 403 for customers)."""

    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied('Staff access is required for this management page.')
        return view_func(request, *args, **kwargs)

    return _wrapped


@login_required
def customer_dashboard_view(request):
    """Render the personalized customer dashboard scoped strictly to the signed-in user."""
    loan_requests = LoanRequest.objects.filter(user=request.user).select_related('loan_option')
    documents = CustomerDocument.objects.filter(user=request.user).select_related('loan_request')
    consultations = Consultation.objects.filter(user=request.user).select_related('loan_option', 'assigned_advisor')
    emi_calculations = EMICalculation.objects.filter(user=request.user).select_related('loan_option')
    enquiries = Enquiry.objects.filter(user=request.user)

    context = {
        'loan_requests': loan_requests[:5],
        'documents': documents[:5],
        'consultations': consultations[:5],
        'emi_calculations': emi_calculations[:5],
        'enquiries': enquiries[:5],
        'stats': {
            'loan_requests_count': loan_requests.count(),
            'pre_approved_count': loan_requests.filter(status='pre_approved').count(),
            'documents_count': documents.count(),
            'verified_documents_count': documents.filter(status='verified').count(),
            'consultations_count': consultations.count(),
            'upcoming_consultations_count': consultations.filter(status__in=['pending', 'confirmed']).count(),
            'saved_emis_count': emi_calculations.count(),
            'enquiries_count': enquiries.count(),
        },
    }
    return render(request, 'dashboard/customer_dashboard.html', context)


@staff_required
def staff_dashboard_view(request):
    """Render the staff and administrator operations overview dashboard."""
    context = {
        'stats': {
            'customers_count': User.objects.filter(is_staff=False).count(),
            'pending_loan_requests': LoanRequest.objects.filter(
                status__in=['submitted', 'under_review', 'additional_info_needed']
            ).count(),
            'total_loan_requests': LoanRequest.objects.count(),
            'pending_documents': CustomerDocument.objects.filter(status='pending').count(),
            'pending_consultations': Consultation.objects.filter(status='pending').count(),
            'open_enquiries': Enquiry.objects.filter(status__in=['new', 'in_progress']).count(),
            'active_loans': LoanOption.objects.filter(is_active=True).count(),
        },
        'recent_loan_requests': LoanRequest.objects.select_related('user', 'loan_option')[:5],
        'recent_documents': CustomerDocument.objects.select_related('user', 'loan_request')[:5],
        'recent_consultations': Consultation.objects.select_related('user', 'loan_option')[:5],
        'recent_enquiries': Enquiry.objects.all()[:5],
    }
    return render(request, 'dashboard/staff_dashboard.html', context)


@staff_required
def staff_customers_view(request):
    """List registered non-staff customers and their platform activity counts."""
    query = request.GET.get('q', '').strip()
    customers = (
        User.objects.filter(is_staff=False)
        .select_related('profile')
        .annotate(
            loan_request_count=Count('loan_requests', distinct=True),
            document_count=Count('documents', distinct=True),
            consultation_count=Count('consultations', distinct=True),
        )
        .order_by('-date_joined')
    )
    if query:
        customers = customers.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
    return render(
        request,
        'dashboard/staff_customers.html',
        {'customers': customers, 'search_query': query},
    )


@staff_required
def staff_loan_requests_view(request):
    """List all customer loan requests with optional status filter."""
    status_filter = request.GET.get('status', '').strip()
    requests_qs = LoanRequest.objects.select_related('user', 'loan_option')
    if status_filter:
        requests_qs = requests_qs.filter(status=status_filter)

    return render(
        request,
        'dashboard/staff_loan_requests.html',
        {
            'loan_requests': requests_qs,
            'status_choices': LoanRequest.STATUS_CHOICES,
            'selected_status': status_filter,
        },
    )


@staff_required
def staff_loan_request_update_view(request, pk):
    """Allow staff to review and update a customer loan request."""
    loan_request = get_object_or_404(
        LoanRequest.objects.select_related('user', 'loan_option'),
        pk=pk,
    )
    documents = loan_request.documents.all()

    if request.method == 'POST':
        form = LoanRequestStaffForm(request.POST, instance=loan_request)
        if form.is_valid():
            form.save()
            messages.success(request, f'Loan request {loan_request.reference_code} updated.')
            return redirect('dashboard:staff_loan_requests')
    else:
        form = LoanRequestStaffForm(instance=loan_request)

    return render(
        request,
        'dashboard/staff_loan_request_detail.html',
        {
            'loan_request': loan_request,
            'documents': documents,
            'form': form,
        },
    )


@staff_required
def staff_documents_view(request):
    """List customer uploaded documents for staff review."""
    status_filter = request.GET.get('status', '').strip()
    documents = CustomerDocument.objects.select_related('user', 'loan_request', 'reviewed_by')
    if status_filter:
        documents = documents.filter(status=status_filter)

    return render(
        request,
        'dashboard/staff_documents.html',
        {
            'documents': documents,
            'status_choices': CustomerDocument.STATUS_CHOICES,
            'selected_status': status_filter,
        },
    )


@staff_required
def staff_document_review_view(request, pk):
    """Allow staff to inspect metadata, download, and verify or reject a document."""
    doc = get_object_or_404(
        CustomerDocument.objects.select_related('user', 'loan_request', 'reviewed_by'),
        pk=pk,
    )
    if request.method == 'POST':
        form = DocumentReviewForm(request.POST, instance=doc)
        if form.is_valid():
            reviewed_doc = form.save(commit=False)
            reviewed_doc.reviewed_by = request.user
            reviewed_doc.reviewed_at = timezone.now()
            reviewed_doc.save()
            messages.success(request, f'Document "{doc.title}" marked as {reviewed_doc.get_status_display()}.')
            return redirect('dashboard:staff_documents')
    else:
        form = DocumentReviewForm(instance=doc)

    return render(
        request,
        'dashboard/staff_document_review.html',
        {'doc': doc, 'form': form},
    )


@staff_required
def staff_consultations_view(request):
    """List all customer consultation bookings for staff coordination."""
    status_filter = request.GET.get('status', '').strip()
    consultations = Consultation.objects.select_related('user', 'loan_option', 'assigned_advisor')
    if status_filter:
        consultations = consultations.filter(status=status_filter)

    return render(
        request,
        'dashboard/staff_consultations.html',
        {
            'consultations': consultations,
            'status_choices': Consultation.STATUS_CHOICES,
            'selected_status': status_filter,
        },
    )


@staff_required
def staff_consultation_update_view(request, pk):
    """Allow staff to confirm, reschedule, assign advisor, and annotate a consultation."""
    consultation = get_object_or_404(
        Consultation.objects.select_related('user', 'loan_option', 'assigned_advisor'),
        pk=pk,
    )
    if request.method == 'POST':
        form = ConsultationStaffForm(request.POST, instance=consultation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Consultation details updated.')
            return redirect('dashboard:staff_consultations')
    else:
        form = ConsultationStaffForm(instance=consultation)

    return render(
        request,
        'dashboard/staff_consultation_update.html',
        {'consultation': consultation, 'form': form},
    )


@staff_required
def staff_enquiries_view(request):
    """List customer and visitor enquiries for staff follow-up."""
    status_filter = request.GET.get('status', '').strip()
    enquiries = Enquiry.objects.select_related('user')
    if status_filter:
        enquiries = enquiries.filter(status=status_filter)

    return render(
        request,
        'dashboard/staff_enquiries.html',
        {
            'enquiries': enquiries,
            'status_choices': Enquiry.STATUS_CHOICES,
            'selected_status': status_filter,
        },
    )


@staff_required
def staff_enquiry_update_view(request, pk):
    """Allow staff to reply to and resolve a customer enquiry."""
    enquiry = get_object_or_404(Enquiry, pk=pk)
    if request.method == 'POST':
        form = EnquiryStaffForm(request.POST, instance=enquiry)
        if form.is_valid():
            form.save()
            messages.success(request, 'Enquiry status and reply saved.')
            return redirect('dashboard:staff_enquiries')
    else:
        form = EnquiryStaffForm(instance=enquiry)

    return render(
        request,
        'dashboard/staff_enquiry_update.html',
        {'enquiry': enquiry, 'form': form},
    )


@staff_required
def staff_mortgages_view(request):
    """List all mortgage and loan options for staff management."""
    loans = LoanOption.objects.all()
    return render(request, 'dashboard/staff_mortgages.html', {'loans': loans})


@staff_required
def staff_mortgage_create_view(request):
    """Allow staff to add a new mortgage/loan option."""
    if request.method == 'POST':
        form = LoanOptionForm(request.POST)
        if form.is_valid():
            loan = form.save()
            messages.success(request, f'Loan option "{loan.name}" created.')
            return redirect('dashboard:staff_mortgages')
    else:
        form = LoanOptionForm()

    return render(
        request,
        'dashboard/staff_mortgage_form.html',
        {'form': form, 'is_create': True},
    )


@staff_required
def staff_mortgage_edit_view(request, pk):
    """Allow staff to edit an existing mortgage/loan option."""
    loan = get_object_or_404(LoanOption, pk=pk)
    if request.method == 'POST':
        form = LoanOptionForm(request.POST, instance=loan)
        if form.is_valid():
            form.save()
            messages.success(request, f'Loan option "{loan.name}" updated.')
            return redirect('dashboard:staff_mortgages')
    else:
        form = LoanOptionForm(instance=loan)

    return render(
        request,
        'dashboard/staff_mortgage_form.html',
        {'form': form, 'loan': loan, 'is_create': False},
    )

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.mortgages.models import LoanOption

from .forms import ConsultationBookingForm
from .models import Consultation


@login_required
def consultation_list_book_view(request):
    """Allow customers to book a mortgage consultation and track their appointments."""
    initial = {}
    loan_slug = request.GET.get('loan', '').strip()
    if loan_slug:
        loan_opt = LoanOption.objects.filter(slug=loan_slug, is_active=True).first()
        if loan_opt:
            initial['loan_option'] = loan_opt
            initial['topic'] = f'Consultation regarding {loan_opt.name}'

    if request.method == 'POST':
        form = ConsultationBookingForm(request.POST)
        if form.is_valid():
            consultation = form.save(commit=False)
            consultation.user = request.user
            consultation.save()
            messages.success(
                request,
                f'Consultation booked for {consultation.preferred_date} ({consultation.get_preferred_time_slot_display()}).',
            )
            return redirect('consultations:list')
    else:
        form = ConsultationBookingForm(initial=initial)

    consultations = Consultation.objects.filter(user=request.user).select_related(
        'loan_option',
        'assigned_advisor',
    )
    return render(
        request,
        'consultations/consultation_list.html',
        {
            'form': form,
            'consultations': consultations,
        },
    )


@login_required
@require_POST
def cancel_consultation_view(request, pk):
    """Allow customers to cancel their own pending or confirmed consultation."""
    consultation = get_object_or_404(Consultation, pk=pk, user=request.user)
    if consultation.status in {'pending', 'confirmed'}:
        consultation.status = 'cancelled'
        consultation.save(update_fields=['status', 'updated_at'])
        messages.info(request, 'Your consultation booking has been cancelled.')
    else:
        messages.warning(request, 'Only pending or confirmed consultations can be cancelled.')
    return redirect('consultations:list')

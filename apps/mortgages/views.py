from decimal import Decimal
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import EMICalculatorForm
from .models import EMICalculation, LoanOption
from .services import calculate_emi


def loan_list_view(request):
    """Display active mortgage and loan options with category and search filtering."""
    category = request.GET.get('category', '').strip()
    query = request.GET.get('q', '').strip()

    loans = LoanOption.objects.filter(is_active=True)
    if category:
        loans = loans.filter(category=category)
    if query:
        loans = loans.filter(
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
        )

    return render(
        request,
        'mortgages/loan_list.html',
        {
            'loans': loans,
            'categories': LoanOption.CATEGORY_CHOICES,
            'selected_category': category,
            'search_query': query,
        },
    )


def loan_detail_view(request, slug):
    """Display detailed mortgage terms and an illustrative EMI derived from the product bounds."""
    loan = get_object_or_404(LoanOption, slug=slug, is_active=True)
    sample_amount = ((loan.min_amount + loan.max_amount) / Decimal('2')).quantize(Decimal('0.01'))
    sample_tenure = max(loan.min_tenure_years, (loan.min_tenure_years + loan.max_tenure_years) // 2)
    sample_emi = calculate_emi(sample_amount, loan.interest_rate, sample_tenure)

    return render(
        request,
        'mortgages/loan_detail.html',
        {
            'loan': loan,
            'sample_emi': sample_emi,
        },
    )


def emi_calculator_view(request):
    """Interactive EMI calculator driven by user inputs or a selected database LoanOption."""
    active_loans = LoanOption.objects.filter(is_active=True)
    selected_loan = None
    loan_slug = request.GET.get('loan', '').strip()
    if loan_slug:
        selected_loan = active_loans.filter(slug=loan_slug).first()

    initial = {}
    breakdown = None

    if request.method == 'POST':
        form = EMICalculatorForm(request.POST)
        if form.is_valid():
            loan_opt = form.cleaned_data['loan_option']
            amount = form.cleaned_data['loan_amount']
            rate = form.cleaned_data['annual_interest_rate']
            tenure = form.cleaned_data['tenure_years']
            breakdown = calculate_emi(amount, rate, tenure)

            if request.POST.get('action') == 'save':
                if not request.user.is_authenticated:
                    messages.info(request, 'Please sign in to save EMI calculations to your dashboard.')
                    login_url = reverse('accounts:login')
                    return redirect(f'{login_url}?{urlencode({"next": request.get_full_path()})}')

                EMICalculation.objects.create(
                    user=request.user,
                    loan_option=loan_opt,
                    loan_amount=breakdown.loan_amount,
                    annual_interest_rate=breakdown.annual_interest_rate,
                    tenure_years=breakdown.tenure_years,
                    monthly_emi=breakdown.monthly_emi,
                    total_interest=breakdown.total_interest,
                    total_payable=breakdown.total_payable,
                )
                messages.success(request, 'EMI calculation saved to your customer dashboard.')
    else:
        if selected_loan:
            initial_amount = (
                (selected_loan.min_amount + selected_loan.max_amount) / Decimal('2')
            ).quantize(Decimal('0.01'))
            initial_tenure = max(
                selected_loan.min_tenure_years,
                (selected_loan.min_tenure_years + selected_loan.max_tenure_years) // 2,
            )
            initial = {
                'loan_option': selected_loan,
                'loan_amount': initial_amount,
                'annual_interest_rate': selected_loan.interest_rate,
                'tenure_years': initial_tenure,
            }
            breakdown = calculate_emi(
                initial_amount,
                selected_loan.interest_rate,
                initial_tenure,
            )
        form = EMICalculatorForm(initial=initial)

    loan_presets = {
        str(loan.pk): {
            'slug': loan.slug,
            'name': loan.name,
            'rate': str(loan.interest_rate),
            'min_amount': str(loan.min_amount),
            'max_amount': str(loan.max_amount),
            'min_tenure': loan.min_tenure_years,
            'max_tenure': loan.max_tenure_years,
        }
        for loan in active_loans
    }

    saved_calculations = (
        request.user.emi_calculations.select_related('loan_option')[:6]
        if request.user.is_authenticated
        else []
    )

    return render(
        request,
        'mortgages/calculator.html',
        {
            'form': form,
            'breakdown': breakdown,
            'selected_loan': selected_loan,
            'loan_presets': loan_presets,
            'saved_calculations': saved_calculations,
        },
    )


@login_required
@require_POST
def delete_calculation_view(request, pk):
    """Delete one saved EMI calculation owned by the authenticated customer."""
    calc = get_object_or_404(EMICalculation, pk=pk, user=request.user)
    calc.delete()
    messages.info(request, 'Saved EMI calculation removed.')
    return redirect('mortgages:calculator')

from decimal import Decimal

from django.shortcuts import render

from apps.mortgages.models import LoanOption
from apps.mortgages.services import calculate_emi


def home(request):
    """Render the public homepage driven solely by active database loan records."""
    active_loans = LoanOption.objects.filter(is_active=True)
    featured_loans = list(active_loans.filter(is_featured=True)[:3])
    if not featured_loans:
        featured_loans = list(active_loans[:3])

    hero_loans = list(active_loans[:3])
    hero_initial = None
    if hero_loans:
        lead_loan = hero_loans[0]
        initial_amount = (
            (lead_loan.min_amount + lead_loan.max_amount) / Decimal('2')
        ).quantize(Decimal('0.01'))
        initial_tenure = max(
            lead_loan.min_tenure_years,
            (lead_loan.min_tenure_years + lead_loan.max_tenure_years) // 2,
        )
        hero_initial = calculate_emi(
            initial_amount,
            lead_loan.interest_rate,
            initial_tenure,
        )

    return render(
        request,
        'website/home.html',
        {
            'featured_loans': featured_loans,
            'hero_loans': hero_loans,
            'hero_initial': hero_initial,
            'total_active_loans': active_loans.count(),
            'categories': LoanOption.CATEGORY_CHOICES,
        },
    )


def about(request):
    """Render the public About & Services overview page."""
    return render(request, 'website/about.html')

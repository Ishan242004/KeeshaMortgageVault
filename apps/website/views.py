from django.shortcuts import render

from apps.mortgages.models import LoanOption


def home(request):
    """Render the public homepage with featured loan options and platform overview."""
    featured_loans = list(
        LoanOption.objects.filter(is_active=True, is_featured=True)[:3]
    )
    if not featured_loans:
        featured_loans = list(LoanOption.objects.filter(is_active=True)[:3])

    total_active_loans = LoanOption.objects.filter(is_active=True).count()
    return render(
        request,
        'website/home.html',
        {
            'featured_loans': featured_loans,
            'total_active_loans': total_active_loans,
            'categories': LoanOption.CATEGORY_CHOICES,
        },
    )


def about(request):
    """Render the public About & Services overview page."""
    return render(request, 'website/about.html')

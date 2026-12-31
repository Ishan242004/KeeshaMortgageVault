from django.shortcuts import render


def home(request):
    """Render the Week 1 placeholder homepage to verify template and static setup."""
    return render(request, 'website/home.html')

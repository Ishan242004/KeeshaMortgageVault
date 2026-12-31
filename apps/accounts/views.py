from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import (
    CustomerLoginForm,
    CustomerProfileForm,
    CustomerRegistrationForm,
    UserUpdateForm,
)
from .models import CustomerProfile


def register_view(request):
    """Register a new customer account with CustomerProfile and Customer group membership."""
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome to KeeshaMortgageVault, {user.first_name or user.username}! Your customer account is ready.',
            )
            return redirect('dashboard:home')
    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


class CustomerLoginView(LoginView):
    """Log in an existing customer or staff member using Django authentication."""

    template_name = 'accounts/login.html'
    authentication_form = CustomerLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.get_redirect_url()
        if next_url:
            return next_url
        if self.request.user.is_staff:
            return reverse('dashboard:staff_home')
        return reverse('dashboard:home')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Signed in as {self.request.user.get_full_name() or self.request.user.username}.')
        return response


@require_POST
def logout_view(request):
    """Log out the current user via POST request."""
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, 'You have been signed out safely.')
    return redirect('website:home')


@login_required
def profile_view(request):
    """View and update the authenticated customer's account and profile details."""
    profile, _ = CustomerProfile.objects.get_or_create(
        user=request.user,
        defaults={'phone': ''},
    )

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = CustomerProfileForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile details have been updated.')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = CustomerProfileForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )

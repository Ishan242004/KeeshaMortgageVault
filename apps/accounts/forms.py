from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group

from .models import CustomerProfile

User = get_user_model()


class CustomerRegistrationForm(UserCreationForm):
    """Customer signup form creating an unprivileged user and CustomerProfile."""

    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=True)
    city = forms.CharField(max_length=100, required=False)
    preferred_contact = forms.ChoiceField(
        choices=CustomerProfile.CONTACT_CHOICES,
        initial='email',
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'city',
            'preferred_contact',
            'password1',
            'password2',
        )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = self.cleaned_data['last_name'].strip()
        user.email = self.cleaned_data['email']
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
            customer_group, _ = Group.objects.get_or_create(name='Customer')
            user.groups.add(customer_group)
            CustomerProfile.objects.create(
                user=user,
                phone=self.cleaned_data['phone'].strip(),
                city=self.cleaned_data.get('city', '').strip(),
                preferred_contact=self.cleaned_data['preferred_contact'],
            )
        return user


class CustomerLoginForm(AuthenticationForm):
    """Authentication form with standard accessible styling hooks."""

    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )


class UserUpdateForm(forms.ModelForm):
    """Allows customers to update their core identity fields."""

    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Another account is already using this email address.')
        return email


class CustomerProfileForm(forms.ModelForm):
    """Allows customers to update contact and income profile details."""

    class Meta:
        model = CustomerProfile
        fields = (
            'phone',
            'city',
            'address',
            'preferred_contact',
            'employment_type',
            'monthly_income',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'monthly_income': forms.NumberInput(attrs={'min': '0', 'step': '0.01'}),
        }

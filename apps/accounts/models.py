from django.conf import settings
from django.db import models


class CustomerProfile(models.Model):
    """Stores customer contact and financial profile details linked to Django's User."""

    CONTACT_CHOICES = [
        ('email', 'Email'),
        ('phone', 'Phone Call'),
    ]

    EMPLOYMENT_CHOICES = [
        ('salaried', 'Salaried Employee'),
        ('self_employed', 'Self-Employed / Freelancer'),
        ('business', 'Business Owner'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    preferred_contact = models.CharField(
        max_length=10,
        choices=CONTACT_CHOICES,
        default='email',
    )
    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_CHOICES,
        blank=True,
    )
    monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer Profile'
        verbose_name_plural = 'Customer Profiles'

    def __str__(self) -> str:
        full_name = self.user.get_full_name().strip()
        return f'{full_name or self.user.username} ({self.phone})'

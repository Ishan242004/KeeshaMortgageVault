from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.mortgages.models import LoanOption


class LoanRequest(models.Model):
    """Stores formal mortgage/loan requests submitted by logged-in customers."""

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('additional_info_needed', 'Additional Info Needed'),
        ('pre_approved', 'Pre-Approved'),
        ('declined', 'Declined'),
    ]

    EMPLOYMENT_CHOICES = [
        ('salaried', 'Salaried Employee'),
        ('self_employed', 'Self-Employed / Freelancer'),
        ('business', 'Business Owner'),
        ('other', 'Other'),
    ]

    reference_code = models.CharField(max_length=24, unique=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='loan_requests',
    )
    loan_option = models.ForeignKey(
        LoanOption,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='loan_requests',
    )
    requested_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(1000)],
    )
    preferred_tenure_years = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(40)],
    )
    monthly_income = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    employment_status = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_CHOICES,
        default='salaried',
    )
    property_location = models.CharField(max_length=150)
    property_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='submitted',
    )
    staff_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Loan Request'
        verbose_name_plural = 'Loan Requests'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.reference_code:
            self.reference_code = f'KMV-REQ-{self.pk:04d}'
            super().save(update_fields=['reference_code'])

    def __str__(self) -> str:
        return f'{self.reference_code or f"Request #{self.pk}"} - {self.user.username}'


class Enquiry(models.Model):
    """Stores public contact enquiries and tracked customer support enquiries."""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='enquiries',
    )
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=160)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    admin_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Enquiry'
        verbose_name_plural = 'Enquiries'

    def __str__(self) -> str:
        return f'{self.subject} ({self.name})'

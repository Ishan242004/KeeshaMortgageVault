from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class LoanOption(models.Model):
    """Represents a mortgage or loan product published on KeeshaMortgageVault."""

    CATEGORY_CHOICES = [
        ('home_purchase', 'Home Purchase Mortgage'),
        ('first_time_buyer', 'First-Time Buyer Loan'),
        ('refinance', 'Mortgage Refinance'),
        ('home_equity', 'Home Equity & Top-Up'),
        ('commercial', 'Commercial Property Loan'),
    ]

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='home_purchase')
    short_description = models.CharField(max_length=255)
    description = models.TextField()
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text='Annual interest rate percentage (APR).',
        validators=[MinValueValidator(0), MaxValueValidator(40)],
    )
    min_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(1000)])
    max_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(1000)])
    min_tenure_years = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(40)])
    max_tenure_years = models.PositiveIntegerField(default=30, validators=[MinValueValidator(1), MaxValueValidator(40)])
    processing_fee_percent = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.50,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    eligibility_summary = models.TextField()
    required_documents_summary = models.TextField()
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'interest_rate', 'name']
        verbose_name = 'Loan Option'
        verbose_name_plural = 'Loan Options'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while LoanOption.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.name} ({self.interest_rate}%)'


class EMICalculation(models.Model):
    """Stores customer-saved EMI calculations for later review or loan request prefill."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='emi_calculations',
    )
    loan_option = models.ForeignKey(
        LoanOption,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='emi_calculations',
    )
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    tenure_years = models.PositiveIntegerField()
    monthly_emi = models.DecimalField(max_digits=12, decimal_places=2)
    total_interest = models.DecimalField(max_digits=14, decimal_places=2)
    total_payable = models.DecimalField(max_digits=14, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Saved EMI Calculation'
        verbose_name_plural = 'Saved EMI Calculations'

    def __str__(self) -> str:
        return f'{self.user.username} - ${self.loan_amount:,.2f} @ {self.annual_interest_rate}%'

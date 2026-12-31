from pathlib import Path

from django.conf import settings
from django.db import models

from apps.enquiries.models import LoanRequest

from .validators import validate_document_file


class CustomerDocument(models.Model):
    """Stores customer-uploaded supporting documents for mortgage requests."""

    DOCUMENT_TYPE_CHOICES = [
        ('identity_proof', 'Government ID / Passport'),
        ('address_proof', 'Address Proof / Utility Bill'),
        ('income_proof', 'Salary Slip / Tax Return'),
        ('bank_statement', 'Bank Statement'),
        ('property_document', 'Property Valuation / Agreement'),
        ('other', 'Other Supporting Document'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('verified', 'Verified'),
        ('rejected', 'Needs Re-upload / Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='documents',
    )
    loan_request = models.ForeignKey(
        LoanRequest,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='documents',
    )
    document_type = models.CharField(
        max_length=30,
        choices=DOCUMENT_TYPE_CHOICES,
        default='identity_proof',
    )
    title = models.CharField(max_length=150)
    file = models.FileField(
        upload_to='documents/%Y/%m/',
        validators=[validate_document_file],
    )
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    review_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='reviewed_documents',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Customer Document'
        verbose_name_plural = 'Customer Documents'
        permissions = [
            ('review_document', 'Can review customer documents'),
        ]

    @property
    def filename(self) -> str:
        return Path(self.file.name).name if self.file else ''

    def __str__(self) -> str:
        return f'{self.title} ({self.user.username})'

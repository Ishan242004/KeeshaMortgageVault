from django.conf import settings
from django.db import models

from apps.mortgages.models import LoanOption


class Consultation(models.Model):
    """Stores customer consultation booking requests and staff scheduling updates."""

    CONSULTATION_TYPE_CHOICES = [
        ('online_video', 'Online Video Meeting'),
        ('phone_call', 'Phone Consultation'),
        ('in_branch', 'In-Branch Appointment'),
    ]

    TIME_SLOT_CHOICES = [
        ('09:00-10:00', '09:00 AM - 10:00 AM'),
        ('10:30-11:30', '10:30 AM - 11:30 AM'),
        ('12:00-13:00', '12:00 PM - 01:00 PM'),
        ('14:00-15:00', '02:00 PM - 03:00 PM'),
        ('15:30-16:30', '03:30 PM - 04:30 PM'),
        ('17:00-18:00', '05:00 PM - 06:00 PM'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending Confirmation'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='consultations',
    )
    loan_option = models.ForeignKey(
        LoanOption,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='consultations',
    )
    consultation_type = models.CharField(
        max_length=20,
        choices=CONSULTATION_TYPE_CHOICES,
        default='online_video',
    )
    preferred_date = models.DateField()
    preferred_time_slot = models.CharField(
        max_length=20,
        choices=TIME_SLOT_CHOICES,
        default='10:30-11:30',
    )
    topic = models.CharField(max_length=150)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    staff_notes = models.TextField(blank=True)
    assigned_advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='assigned_consultations',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['preferred_date', '-created_at']
        verbose_name = 'Consultation'
        verbose_name_plural = 'Consultations'

    def __str__(self) -> str:
        return f'{self.topic} - {self.user.username} ({self.preferred_date})'

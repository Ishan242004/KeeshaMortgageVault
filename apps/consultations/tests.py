from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.mortgages.models import LoanOption

from .models import Consultation

User = get_user_model()


class ConsultationsTests(TestCase):
    """Verify consultation booking date rules, listing, and ownership cancellation."""

    def test_booking_and_cancellation_flow(self):
        u1 = User.objects.create_user(username='cons_u1', password='Password#123!')
        u2 = User.objects.create_user(username='cons_u2', password='Password#123!')
        loan = LoanOption.objects.first()

        self.client.force_login(u1)

        # Past date should fail form validation
        past_date = (timezone.localdate() - timedelta(days=1)).isoformat()
        bad_resp = self.client.post(
            reverse('consultations:list'),
            {
                'loan_option': loan.pk,
                'consultation_type': 'online_video',
                'preferred_date': past_date,
                'preferred_time_slot': '10:30-11:30',
                'topic': 'Past Consultation',
            },
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertEqual(Consultation.objects.count(), 0)

        # Future date succeeds
        future_date = (timezone.localdate() + timedelta(days=3)).isoformat()
        ok_resp = self.client.post(
            reverse('consultations:list'),
            {
                'loan_option': loan.pk,
                'consultation_type': 'online_video',
                'preferred_date': future_date,
                'preferred_time_slot': '10:30-11:30',
                'topic': 'First-time buyer plan',
                'notes': 'Comparing 15 vs 20 year tenure.',
            },
        )
        self.assertRedirects(ok_resp, reverse('consultations:list'))
        booking = Consultation.objects.get(user=u1)

        # Other user cannot cancel u1's consultation
        self.client.force_login(u2)
        other_cancel = self.client.post(reverse('consultations:cancel', args=[booking.pk]))
        self.assertEqual(other_cancel.status_code, 404)

        # Owner can cancel
        self.client.force_login(u1)
        cancel_resp = self.client.post(reverse('consultations:cancel', args=[booking.pk]))
        self.assertRedirects(cancel_resp, reverse('consultations:list'))
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

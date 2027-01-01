from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.mortgages.models import LoanOption

from .models import Enquiry, LoanRequest

User = get_user_model()


class EnquiriesAndLoanRequestTests(TestCase):
    """Verify loan request submission, ownership isolation, and public/customer enquiries."""

    def setUp(self):
        self.loan = LoanOption.objects.create(
            name='Home Purchase Loan',
            category='home_purchase',
            short_description='Residential purchase loan.',
            description='Loan description.',
            interest_rate=Decimal('6.20'),
            min_amount=Decimal('50000.00'),
            max_amount=Decimal('900000.00'),
            min_tenure_years=5,
            max_tenure_years=30,
            eligibility_summary='Verified income.',
            required_documents_summary='ID and salary proof.',
        )

    def test_loan_request_submission_and_ownership_isolation(self):
        self.assertRedirects(
            self.client.get(reverse('enquiries:loan_request')),
            f"{reverse('accounts:login')}?next={reverse('enquiries:loan_request')}",
        )

        u1 = User.objects.create_user(username='req_u1', password='Password#123!')
        u2 = User.objects.create_user(username='req_u2', password='Password#123!')

        self.client.force_login(u1)
        resp = self.client.post(
            reverse('enquiries:loan_request'),
            {
                'loan_option': self.loan.pk,
                'requested_amount': '350000.00',
                'preferred_tenure_years': 25,
                'monthly_income': '8000.00',
                'employment_status': 'salaried',
                'property_location': 'Seattle, WA',
                'property_value': '450000.00',
                'notes': 'Ready to provide pay slips.',
            },
        )
        loan_req = LoanRequest.objects.get(user=u1)
        self.assertTrue(loan_req.reference_code.startswith('KMV-REQ-'))
        self.assertRedirects(resp, reverse('enquiries:loan_request_detail', args=[loan_req.pk]))

        # Another customer cannot view u1's loan request detail
        self.client.force_login(u2)
        other_resp = self.client.get(reverse('enquiries:loan_request_detail', args=[loan_req.pk]))
        self.assertEqual(other_resp.status_code, 404)

    def test_public_contact_enquiry_submission(self):
        resp = self.client.post(
            reverse('enquiries:contact'),
            {
                'name': 'Visitor One',
                'email': 'visitor@example.com',
                'phone': '555-0188',
                'subject': 'Refinance eligibility question',
                'message': 'Can I refinance after 18 months?',
            },
        )
        self.assertRedirects(resp, reverse('enquiries:contact'))
        self.assertTrue(Enquiry.objects.filter(email='visitor@example.com').exists())

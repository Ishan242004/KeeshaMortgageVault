from decimal import Decimal
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.consultations.models import Consultation
from apps.documents.models import CustomerDocument
from apps.enquiries.models import Enquiry, LoanRequest
from apps.mortgages.models import LoanOption

User = get_user_model()


class DashboardAndStaffPortalTests(TestCase):
    """Verify customer dashboard scoping and staff management access & workflows."""

    def setUp(self):
        self.customer = User.objects.create_user(
            username='dash_cust',
            email='cust@example.com',
            password='Password#123!',
            first_name='Keesha',
            last_name='Client',
        )
        self.staff = User.objects.create_user(
            username='dash_staff',
            email='staff@example.com',
            password='Password#123!',
            is_staff=True,
        )
        self.loan = LoanOption.objects.create(
            name='Fixed Home Loan',
            category='home_purchase',
            short_description='Fixed residential loan.',
            description='Fixed loan description.',
            interest_rate=Decimal('6.10'),
            min_amount=Decimal('50000.00'),
            max_amount=Decimal('800000.00'),
            min_tenure_years=5,
            max_tenure_years=30,
            eligibility_summary='Salaried or self-employed.',
            required_documents_summary='ID and income documents.',
        )

    def test_customer_dashboard_accessible_and_staff_portal_blocked_for_customers(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse('dashboard:home')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:staff_home')).status_code, 403)
        self.assertEqual(self.client.get(reverse('dashboard:staff_customers')).status_code, 403)
        self.assertEqual(self.client.get(reverse('dashboard:staff_mortgages')).status_code, 403)

    def test_staff_management_workflows(self):
        loan_req = LoanRequest.objects.create(
            user=self.customer,
            loan_option=self.loan,
            requested_amount='280000.00',
            preferred_tenure_years=20,
            monthly_income='7500.00',
            property_location='Denver, CO',
        )
        consultation = Consultation.objects.create(
            user=self.customer,
            loan_option=self.loan,
            preferred_date=timezone.localdate(),
            preferred_time_slot='14:00-15:00',
            topic='Rate lock consultation',
        )
        enquiry = Enquiry.objects.create(
            user=self.customer,
            name='Keesha Client',
            email='cust@example.com',
            subject='Closing cost estimate',
            message='What are typical closing fees?',
        )

        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                doc = CustomerDocument.objects.create(
                    user=self.customer,
                    loan_request=loan_req,
                    title='Pay Stub',
                    file=SimpleUploadedFile('stub.pdf', b'%PDF-1.4 stub', content_type='application/pdf'),
                )

                self.client.force_login(self.staff)
                self.assertEqual(self.client.get(reverse('dashboard:staff_home')).status_code, 200)
                self.assertEqual(self.client.get(reverse('dashboard:staff_customers')).status_code, 200)

                # Update loan request
                self.client.post(
                    reverse('dashboard:staff_loan_request_update', args=[loan_req.pk]),
                    {'status': 'pre_approved', 'staff_remarks': 'Income verified.'},
                )
                loan_req.refresh_from_db()
                self.assertEqual(loan_req.status, 'pre_approved')

                # Review document
                self.client.post(
                    reverse('dashboard:staff_document_review', args=[doc.pk]),
                    {'status': 'verified', 'review_notes': 'Clear PDF'},
                )
                doc.refresh_from_db()
                self.assertEqual(doc.status, 'verified')
                self.assertEqual(doc.reviewed_by, self.staff)
                self.assertIsNotNone(doc.reviewed_at)

                # Update consultation
                self.client.post(
                    reverse('dashboard:staff_consultation_update', args=[consultation.pk]),
                    {
                        'status': 'confirmed',
                        'assigned_advisor': self.staff.pk,
                        'preferred_date': timezone.localdate().isoformat(),
                        'preferred_time_slot': '14:00-15:00',
                        'staff_notes': 'Meeting link sent.',
                    },
                )
                consultation.refresh_from_db()
                self.assertEqual(consultation.status, 'confirmed')
                self.assertEqual(consultation.assigned_advisor, self.staff)

                # Reply to enquiry
                self.client.post(
                    reverse('dashboard:staff_enquiry_update', args=[enquiry.pk]),
                    {'status': 'resolved', 'admin_reply': 'Closing fees range around 0.5%.'},
                )
                enquiry.refresh_from_db()
                self.assertEqual(enquiry.status, 'resolved')

                # Create loan option from staff portal
                self.client.post(
                    reverse('dashboard:staff_mortgage_create'),
                    {
                        'name': 'Green Home Efficiency Mortgage',
                        'category': 'home_purchase',
                        'short_description': 'Discounted rate for energy-efficient homes.',
                        'description': 'Full eco-home mortgage package.',
                        'interest_rate': '5.50',
                        'min_amount': '50000.00',
                        'max_amount': '1000000.00',
                        'min_tenure_years': 5,
                        'max_tenure_years': 30,
                        'processing_fee_percent': '0.35',
                        'eligibility_summary': 'Certified energy-efficient property.',
                        'required_documents_summary': 'ID, income proof, energy certificate.',
                        'is_featured': True,
                        'is_active': True,
                    },
                )
                self.assertTrue(LoanOption.objects.filter(name='Green Home Efficiency Mortgage').exists())

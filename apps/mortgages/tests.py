from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import EMICalculation, LoanOption
from .services import calculate_emi

User = get_user_model()


class MortgagesAndEMITests(TestCase):
    """Verify EMI calculation math, dynamic loan catalog, and customer calculation saving."""

    def setUp(self):
        self.loan = LoanOption.objects.create(
            name='Home Purchase Loan',
            category='home_purchase',
            short_description='Fixed rate home purchase product.',
            description='Home purchase loan overview.',
            interest_rate=Decimal('6.00'),
            min_amount=Decimal('50000.00'),
            max_amount=Decimal('500000.00'),
            min_tenure_years=5,
            max_tenure_years=25,
            eligibility_summary='Salaried or business income.',
            required_documents_summary='ID and income proof.',
            is_featured=True,
            is_active=True,
        )
        self.refinance_loan = LoanOption.objects.create(
            name='Refinance Plan',
            category='refinance',
            short_description='Refinance existing mortgage.',
            description='Refinance overview.',
            interest_rate=Decimal('5.75'),
            min_amount=Decimal('40000.00'),
            max_amount=Decimal('400000.00'),
            min_tenure_years=3,
            max_tenure_years=20,
            eligibility_summary='12 months clean repayment.',
            required_documents_summary='Current mortgage statement.',
            is_active=True,
        )

    def test_calculate_emi_standard_and_zero_interest(self):
        breakdown = calculate_emi(Decimal('200000'), Decimal('6.00'), 20)
        self.assertEqual(breakdown.monthly_emi, Decimal('1432.86'))
        self.assertEqual(breakdown.tenure_months, 240)
        self.assertEqual(len(breakdown.yearly_schedule), 20)
        self.assertEqual(breakdown.yearly_schedule[-1].ending_balance, Decimal('0.00'))

        zero_rate = calculate_emi(Decimal('120000'), Decimal('0.00'), 10)
        self.assertEqual(zero_rate.monthly_emi, Decimal('1000.00'))
        self.assertEqual(zero_rate.total_interest, Decimal('0.00'))
        self.assertEqual(zero_rate.total_payable, Decimal('120000.00'))

    def test_public_loan_list_and_detail_views(self):
        resp = self.client.get(reverse('mortgages:list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.loan.name)

        filtered = self.client.get(reverse('mortgages:list'), {'category': 'refinance'})
        self.assertEqual(filtered.status_code, 200)
        self.assertContains(filtered, self.refinance_loan.name)
        self.assertNotContains(filtered, self.loan.name)

        detail = self.client.get(reverse('mortgages:detail', args=[self.loan.slug]))
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, self.loan.name)

    def test_emi_calculator_save_requires_login_and_isolates_records(self):
        anon_save = self.client.post(
            reverse('mortgages:calculator'),
            {
                'loan_option': self.loan.pk,
                'loan_amount': '300000.00',
                'annual_interest_rate': '6.00',
                'tenure_years': 20,
                'action': 'save',
            },
        )
        self.assertEqual(anon_save.status_code, 302)
        self.assertIn(reverse('accounts:login'), anon_save.url)

        u1 = User.objects.create_user(username='calc_u1', password='Password#123!')
        u2 = User.objects.create_user(username='calc_u2', password='Password#123!')
        self.client.force_login(u1)

        save_resp = self.client.post(
            reverse('mortgages:calculator'),
            {
                'loan_option': self.loan.pk,
                'loan_amount': '300000.00',
                'annual_interest_rate': '6.00',
                'tenure_years': 20,
                'action': 'save',
            },
        )
        self.assertEqual(save_resp.status_code, 200)
        calc = EMICalculation.objects.get(user=u1)
        self.assertEqual(calc.monthly_emi, Decimal('2149.29'))

        # User 2 cannot delete User 1's calculation
        self.client.force_login(u2)
        del_resp = self.client.post(reverse('mortgages:delete_calculation', args=[calc.pk]))
        self.assertEqual(del_resp.status_code, 404)
        self.assertTrue(EMICalculation.objects.filter(pk=calc.pk).exists())

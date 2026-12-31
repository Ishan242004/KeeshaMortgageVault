from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import EMICalculation, LoanOption
from .services import calculate_emi

User = get_user_model()


class MortgagesAndEMITests(TestCase):
    """Verify EMI calculation math, public loan catalog, and customer calculation saving."""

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
        self.assertContains(resp, 'Home Purchase Fixed Mortgage')

        filtered = self.client.get(reverse('mortgages:list'), {'category': 'refinance'})
        self.assertEqual(filtered.status_code, 200)
        self.assertContains(filtered, 'Smart Mortgage Refinance Plan')
        self.assertNotContains(filtered, 'Commercial Property Mortgage')

        loan = LoanOption.objects.first()
        detail = self.client.get(reverse('mortgages:detail', args=[loan.slug]))
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, loan.name)

    def test_emi_calculator_save_requires_login_and_isolates_records(self):
        loan = LoanOption.objects.first()
        anon_save = self.client.post(
            reverse('mortgages:calculator'),
            {
                'loan_option': loan.pk,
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
                'loan_option': loan.pk,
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

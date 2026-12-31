from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import CustomerProfile

User = get_user_model()


class AccountsTests(TestCase):
    """Verify customer registration, role defaults, login routing, and profile updates."""

    def test_customer_registration_creates_unprivileged_user_and_profile(self):
        resp = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'keesha_customer',
                'first_name': 'Asha',
                'last_name': 'Patel',
                'email': 'asha@example.com',
                'phone': '+1-555-0142',
                'city': 'Austin',
                'preferred_contact': 'email',
                'password1': 'VaultSecure#2026!',
                'password2': 'VaultSecure#2026!',
            },
        )
        self.assertRedirects(resp, reverse('dashboard:home'))
        user = User.objects.get(username='keesha_customer')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.groups.filter(name='Customer').exists())
        self.assertEqual(user.profile.phone, '+1-555-0142')
        self.assertEqual(user.profile.city, 'Austin')

    def test_profile_requires_login_and_updates_data(self):
        self.assertRedirects(
            self.client.get(reverse('accounts:profile')),
            f"{reverse('accounts:login')}?next={reverse('accounts:profile')}",
        )

        user = User.objects.create_user(
            username='cust1',
            email='cust1@example.com',
            password='VaultSecure#2026!',
            first_name='John',
            last_name='Doe',
        )
        CustomerProfile.objects.create(user=user, phone='555-0100')
        self.client.force_login(user)

        resp = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Johnny',
                'last_name': 'Doe',
                'email': 'cust1@example.com',
                'phone': '555-0199',
                'city': 'Dallas',
                'address': '100 Main St',
                'preferred_contact': 'phone',
                'employment_type': 'salaried',
                'monthly_income': '6500.00',
            },
        )
        self.assertRedirects(resp, reverse('accounts:profile'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Johnny')
        self.assertEqual(user.profile.phone, '555-0199')
        self.assertEqual(user.profile.city, 'Dallas')

    def test_login_routes_staff_to_staff_portal(self):
        User.objects.create_user(
            username='advisor1',
            email='advisor@example.com',
            password='VaultSecure#2026!',
            is_staff=True,
        )
        resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'advisor1', 'password': 'VaultSecure#2026!'},
        )
        self.assertRedirects(resp, reverse('dashboard:staff_home'))

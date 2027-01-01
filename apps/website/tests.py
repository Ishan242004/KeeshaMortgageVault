from decimal import Decimal
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import TestCase
from django.urls import resolve, reverse

from apps.mortgages.models import LoanOption


class WebsiteAndSetupTests(TestCase):
    """Verify project structure, dynamic public pages, static/media config, DB, and admin."""

    EXPECTED_LOCAL_APPS = {
        'website',
        'accounts',
        'mortgages',
        'consultations',
        'documents',
        'enquiries',
        'dashboard',
    }

    def test_all_seven_apps_registered_under_apps_package(self):
        registered = {
            cfg.label: cfg.name
            for cfg in apps.get_app_configs()
            if cfg.name.startswith('apps.')
        }
        self.assertEqual(set(registered.keys()), self.EXPECTED_LOCAL_APPS)

    def test_settings_directories_and_database_configured(self):
        base_dir = Path(settings.BASE_DIR)
        self.assertIn(base_dir / 'templates', settings.TEMPLATES[0]['DIRS'])
        self.assertIn(base_dir / 'static', settings.STATICFILES_DIRS)
        self.assertEqual(Path(settings.MEDIA_ROOT), base_dir / 'media')
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.sqlite3')

    def test_static_assets_are_findable(self):
        self.assertIsNotNone(finders.find('css/style.css'))
        self.assertIsNotNone(finders.find('css/home.css'))
        self.assertIsNotNone(finders.find('js/main.js'))
        self.assertIsNotNone(finders.find('js/home.js'))

    def test_sqlite_database_connection_works(self):
        connection.ensure_connection()
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1;')
            self.assertEqual(cursor.fetchone(), (1,))

    def test_homepage_starts_clean_without_dummy_data_and_renders_created_loans(self):
        home_url = reverse('website:home')
        self.assertEqual(resolve('/').view_name, 'website:home')

        empty_resp = self.client.get(home_url)
        self.assertEqual(empty_resp.status_code, 200)
        self.assertTemplateUsed(empty_resp, 'base.html')
        self.assertTemplateUsed(empty_resp, 'website/home.html')
        self.assertContains(empty_resp, 'No active loan plans have been published yet.')
        self.assertContains(empty_resp, 'css/style.css')
        self.assertContains(empty_resp, 'css/home.css')
        self.assertContains(empty_resp, 'js/main.js')
        self.assertContains(empty_resp, 'js/home.js')

        LoanOption.objects.create(
            name='Standard Residential Mortgage',
            category='home_purchase',
            short_description='Fixed residential home loan.',
            description='Full details for residential purchase.',
            interest_rate=Decimal('6.40'),
            min_amount=Decimal('50000.00'),
            max_amount=Decimal('500000.00'),
            min_tenure_years=5,
            max_tenure_years=25,
            eligibility_summary='Verified income required.',
            required_documents_summary='ID and income proof.',
            is_featured=True,
            is_active=True,
        )

        populated_resp = self.client.get(home_url)
        self.assertEqual(populated_resp.status_code, 200)
        self.assertContains(populated_resp, 'Standard Residential Mortgage')
        self.assertContains(populated_resp, '6.40%')

        about_resp = self.client.get(reverse('website:about'))
        self.assertEqual(about_resp.status_code, 200)
        self.assertTemplateUsed(about_resp, 'website/about.html')

    def test_admin_panel_is_accessible(self):
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertEqual(self.client.get('/admin/login/').status_code, 200)

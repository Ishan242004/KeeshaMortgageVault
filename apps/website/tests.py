from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import TestCase
from django.urls import resolve, reverse


class Week1SetupTests(TestCase):
    """Verify Week 1 project initialization, app registration, templates, static, media, DB, and admin."""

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
        for label, dotted_name in registered.items():
            self.assertEqual(dotted_name, f'apps.{label}')

    def test_settings_directories_and_database_configured(self):
        base_dir = Path(settings.BASE_DIR)
        self.assertIn(base_dir / 'templates', settings.TEMPLATES[0]['DIRS'])
        self.assertIn(base_dir / 'static', settings.STATICFILES_DIRS)
        self.assertEqual(Path(settings.MEDIA_ROOT), base_dir / 'media')
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.sqlite3')

    def test_media_subdirectories_exist(self):
        media_root = Path(settings.MEDIA_ROOT)
        self.assertTrue((media_root / 'documents').is_dir())
        self.assertTrue((media_root / 'profiles').is_dir())

    def test_static_css_asset_is_findable(self):
        located = finders.find('css/style.css')
        self.assertIsNotNone(located)
        self.assertTrue(Path(located).is_file())

    def test_sqlite_database_connection_works(self):
        connection.ensure_connection()
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1;')
            row = cursor.fetchone()
        self.assertEqual(row, (1,))

    def test_homepage_route_and_template_rendering(self):
        url = reverse('website:home')
        self.assertEqual(url, '/')
        self.assertEqual(resolve('/').view_name, 'website:home')

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'base.html')
        self.assertTemplateUsed(response, 'website/home.html')
        self.assertContains(response, 'KeeshaMortgageVault')
        self.assertContains(response, 'css/style.css')

    def test_admin_panel_is_accessible(self):
        admin_redirect = self.client.get('/admin/')
        self.assertEqual(admin_redirect.status_code, 302)

        admin_login = self.client.get('/admin/login/')
        self.assertEqual(admin_login.status_code, 200)

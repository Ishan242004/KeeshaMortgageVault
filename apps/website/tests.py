from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import TestCase
from django.urls import resolve, reverse


class WebsiteAndSetupTests(TestCase):
    """Verify project structure, seeded public pages, static/media config, DB, and admin."""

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

    def test_homepage_and_about_pages_render_featured_loans(self):
        home_url = reverse('website:home')
        self.assertEqual(resolve('/').view_name, 'website:home')
        resp = self.client.get(home_url)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'base.html')
        self.assertTemplateUsed(resp, 'website/home.html')
        self.assertContains(resp, 'Home Purchase Fixed Mortgage')
        self.assertContains(resp, 'css/style.css')
        self.assertContains(resp, 'css/home.css')
        self.assertContains(resp, 'js/main.js')
        self.assertContains(resp, 'js/home.js')

        about_resp = self.client.get(reverse('website:about'))
        self.assertEqual(about_resp.status_code, 200)
        self.assertTemplateUsed(about_resp, 'website/about.html')

    def test_admin_panel_is_accessible(self):
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertEqual(self.client.get('/admin/login/').status_code, 200)

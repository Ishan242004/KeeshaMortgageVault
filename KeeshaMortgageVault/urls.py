"""
URL configuration for KeeshaMortgageVault project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'KeeshaMortgageVault Administration'
admin.site.site_title = 'KeeshaMortgageVault Admin'
admin.site.index_title = 'Administration Portal'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.website.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('mortgages/', include('apps.mortgages.urls')),
    path('consultations/', include('apps.consultations.urls')),
    path('documents/', include('apps.documents.urls')),
    path('enquiries/', include('apps.enquiries.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

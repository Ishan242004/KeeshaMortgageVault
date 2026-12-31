import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import CustomerDocument

User = get_user_model()


class DocumentsTests(TestCase):
    """Verify document upload validation, protected downloads, and ownership checks."""

    def test_upload_validation_and_access_isolation(self):
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                owner = User.objects.create_user(username='doc_owner', password='Password#123!')
                other = User.objects.create_user(username='doc_other', password='Password#123!')
                staff = User.objects.create_user(username='doc_staff', password='Password#123!', is_staff=True)

                self.client.force_login(owner)

                # Invalid extension rejected
                bad_file = SimpleUploadedFile('script.exe', b'bad-content', content_type='application/octet-stream')
                bad_resp = self.client.post(
                    reverse('documents:list'),
                    {
                        'document_type': 'identity_proof',
                        'title': 'Bad File',
                        'file': bad_file,
                    },
                )
                self.assertEqual(bad_resp.status_code, 200)
                self.assertEqual(CustomerDocument.objects.count(), 0)

                # Valid PDF accepted
                good_file = SimpleUploadedFile('passport.pdf', b'%PDF-1.4 test content', content_type='application/pdf')
                ok_resp = self.client.post(
                    reverse('documents:list'),
                    {
                        'document_type': 'identity_proof',
                        'title': 'Passport ID',
                        'file': good_file,
                    },
                )
                self.assertRedirects(ok_resp, reverse('documents:list'))
                doc = CustomerDocument.objects.get(user=owner)

                # Owner can download
                dl_owner = self.client.get(reverse('documents:download', args=[doc.pk]))
                self.assertEqual(dl_owner.status_code, 200)
                dl_owner.close()

                # Other customer gets 403 Forbidden
                self.client.force_login(other)
                dl_other = self.client.get(reverse('documents:download', args=[doc.pk]))
                self.assertEqual(dl_other.status_code, 403)

                # Staff can download for review
                self.client.force_login(staff)
                dl_staff = self.client.get(reverse('documents:download', args=[doc.pk]))
                self.assertEqual(dl_staff.status_code, 200)
                dl_staff.close()

                # Verified document cannot be deleted by customer
                doc.status = 'verified'
                doc.save(update_fields=['status'])
                self.client.force_login(owner)
                del_verified = self.client.post(reverse('documents:delete', args=[doc.pk]))
                self.assertRedirects(del_verified, reverse('documents:list'))
                self.assertTrue(CustomerDocument.objects.filter(pk=doc.pk).exists())

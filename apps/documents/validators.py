from pathlib import Path

from django.core.exceptions import ValidationError

ALLOWED_DOCUMENT_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx'}
MAX_DOCUMENT_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_document_file(uploaded_file) -> None:
    """Validate uploaded customer document extension and maximum file size."""
    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
        allowed = ', '.join(sorted(ALLOWED_DOCUMENT_EXTENSIONS))
        raise ValidationError(f'Unsupported file type "{ext}". Allowed extensions: {allowed}.')

    if uploaded_file.size > MAX_DOCUMENT_SIZE_BYTES:
        raise ValidationError('File size must not exceed 5 MB.')

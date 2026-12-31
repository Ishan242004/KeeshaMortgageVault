from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.enquiries.models import LoanRequest

from .forms import DocumentUploadForm
from .models import CustomerDocument


@login_required
def document_list_upload_view(request):
    """Upload supporting mortgage documents and view customer's own uploaded documents."""
    initial = {}
    loan_request_id = request.GET.get('loan_request', '').strip()
    if loan_request_id.isdigit():
        owned_req = LoanRequest.objects.filter(pk=int(loan_request_id), user=request.user).first()
        if owned_req:
            initial['loan_request'] = owned_req

    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.user = request.user
            doc.save()
            messages.success(request, f'Document "{doc.title}" uploaded for review.')
            return redirect('documents:list')
    else:
        form = DocumentUploadForm(user=request.user, initial=initial)

    documents = CustomerDocument.objects.filter(user=request.user).select_related('loan_request')
    return render(
        request,
        'documents/document_list.html',
        {
            'form': form,
            'documents': documents,
        },
    )


@login_required
def download_document_view(request, pk):
    """Serve an uploaded document only to its owner or authorized staff."""
    doc = get_object_or_404(CustomerDocument, pk=pk)
    if doc.user_id != request.user.id and not request.user.is_staff:
        raise PermissionDenied('You do not have permission to access this document.')

    try:
        file_handle = doc.file.open('rb')
    except FileNotFoundError as exc:
        raise Http404('Document file could not be found.') from exc

    return FileResponse(file_handle, as_attachment=True, filename=doc.filename)


@login_required
@require_POST
def delete_document_view(request, pk):
    """Allow customers to delete their own non-verified uploaded documents."""
    doc = get_object_or_404(CustomerDocument, pk=pk, user=request.user)
    if doc.status == 'verified':
        messages.warning(request, 'Verified documents cannot be deleted.')
        return redirect('documents:list')

    title = doc.title
    if doc.file:
        doc.file.delete(save=False)
    doc.delete()
    messages.info(request, f'Document "{title}" has been removed.')
    return redirect('documents:list')

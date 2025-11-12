from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, Http404
from django.db.models import Q, Sum
from django.template.loader import render_to_string
from django.conf import settings
from django.core.mail import EmailMessage
from decimal import Decimal
import os
from datetime import datetime

from .models import Client, Item, Invoice, InvoiceItem
from .forms import (
    UserRegistrationForm, ClientForm, ItemForm, 
    InvoiceForm, InvoiceItemForm
)


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Raseed.')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'invoices/register.html', {'form': form})


@login_required
def dashboard(request):
    user = request.user
    
    # Statistics
    total_clients = Client.objects.filter(user=user).count()
    total_items = Item.objects.filter(user=user).count()
    total_invoices = Invoice.objects.filter(user=user).count()
    unpaid_invoices = Invoice.objects.filter(user=user, status='Unpaid').count()
    
    # Recent invoices
    recent_invoices = Invoice.objects.filter(user=user)[:5]
    
    # Total revenue
    total_revenue = Invoice.objects.filter(
        user=user, 
        status='Paid'
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    
    context = {
        'total_clients': total_clients,
        'total_items': total_items,
        'total_invoices': total_invoices,
        'unpaid_invoices': unpaid_invoices,
        'total_revenue': total_revenue,
        'recent_invoices': recent_invoices,
    }
    return render(request, 'invoices/dashboard.html', context)


# Client Views
@login_required
def client_list(request):
    clients = Client.objects.filter(user=request.user)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        clients = clients.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(company_name__icontains=search_query)
        )
    
    return render(request, 'invoices/client_list.html', {
        'clients': clients,
        'search_query': search_query
    })


@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.user = request.user
            client.save()
            messages.success(request, f'Client "{client.name}" created successfully!')
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'invoices/client_form.html', {
        'form': form,
        'title': 'Create Client'
    })


@login_required
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'Client "{client.name}" updated successfully!')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'invoices/client_form.html', {
        'form': form,
        'title': 'Update Client',
        'client': client
    })


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    
    if request.method == 'POST':
        client_name = client.name
        client.delete()
        messages.success(request, f'Client "{client_name}" deleted successfully!')
        return redirect('client_list')
    
    return render(request, 'invoices/client_confirm_delete.html', {'client': client})


# Item Views
@login_required
def item_list(request):
    items = Item.objects.filter(user=request.user)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        items = items.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    return render(request, 'invoices/item_list.html', {
        'items': items,
        'search_query': search_query
    })


@login_required
def item_create(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            messages.success(request, f'Item "{item.name}" created successfully!')
            return redirect('item_list')
    else:
        form = ItemForm()
    return render(request, 'invoices/item_form.html', {
        'form': form,
        'title': 'Create Item'
    })


@login_required
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Item "{item.name}" updated successfully!')
            return redirect('item_list')
    else:
        form = ItemForm(instance=item)
    return render(request, 'invoices/item_form.html', {
        'form': form,
        'title': 'Update Item',
        'item': item
    })


@login_required
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, user=request.user)
    
    if request.method == 'POST':
        item_name = item.name
        item.delete()
        messages.success(request, f'Item "{item_name}" deleted successfully!')
        return redirect('item_list')
    
    return render(request, 'invoices/item_confirm_delete.html', {'item': item})


# Invoice Views
@login_required
def invoice_list(request):
    invoices = Invoice.objects.filter(user=request.user)
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search_query) |
            Q(client__name__icontains=search_query) |
            Q(client__email__icontains=search_query)
        )
    
    return render(request, 'invoices/invoice_list.html', {
        'invoices': invoices,
        'status_filter': status_filter,
        'search_query': search_query
    })


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    invoice_items = invoice.invoice_items.all()
    
    return render(request, 'invoices/invoice_detail.html', {
        'invoice': invoice,
        'invoice_items': invoice_items
    })


@login_required
def invoice_create(request):
    if request.method == 'POST':
        form = InvoiceForm(request.POST, user=request.user)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.user = request.user
            invoice.save()
            messages.success(request, f'Invoice "{invoice.invoice_number}" created successfully!')
            return redirect('invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(user=request.user)
    return render(request, 'invoices/invoice_form.html', {
        'form': form,
        'title': 'Create Invoice'
    })


@login_required
def invoice_update(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice, user=request.user)
        if form.is_valid():
            form.save()
            invoice.calculate_totals()
            messages.success(request, f'Invoice "{invoice.invoice_number}" updated successfully!')
            return redirect('invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(instance=invoice, user=request.user)
    
    invoice_items = invoice.invoice_items.all()
    return render(request, 'invoices/invoice_form.html', {
        'form': form,
        'title': 'Update Invoice',
        'invoice': invoice,
        'invoice_items': invoice_items
    })


@login_required
def invoice_delete(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    
    if request.method == 'POST':
        invoice_number = invoice.invoice_number
        invoice.delete()
        messages.success(request, f'Invoice "{invoice_number}" deleted successfully!')
        return redirect('invoice_list')
    
    return render(request, 'invoices/invoice_confirm_delete.html', {'invoice': invoice})


@login_required
def invoice_add_item(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST, user=request.user)
        if form.is_valid():
            invoice_item = form.save(commit=False)
            invoice_item.invoice = invoice
            invoice_item.unit_price = invoice_item.item.unit_price
            invoice_item.save()
            messages.success(request, 'Item added to invoice successfully!')
            return redirect('invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceItemForm(user=request.user)
    
    return render(request, 'invoices/invoice_add_item.html', {
        'form': form,
        'invoice': invoice
    })


@login_required
def invoice_remove_item(request, invoice_pk, item_pk):
    invoice = get_object_or_404(Invoice, pk=invoice_pk, user=request.user)
    invoice_item = get_object_or_404(InvoiceItem, pk=item_pk, invoice=invoice)
    
    if request.method == 'POST':
        invoice_item.delete()
        messages.success(request, 'Item removed from invoice successfully!')
        return redirect('invoice_detail', pk=invoice.pk)
    
    return render(request, 'invoices/invoice_remove_item.html', {
        'invoice': invoice,
        'invoice_item': invoice_item
    })


@login_required
def invoice_update_status(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Invoice.STATUS_CHOICES):
            invoice.status = new_status
            invoice.save()
            messages.success(request, f'Invoice status updated to {new_status}!')
        return redirect('invoice_detail', pk=invoice.pk)
    
    return redirect('invoice_detail', pk=invoice.pk)


@login_required
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    invoice_items = invoice.invoice_items.all()
    
    # Render HTML template
    html_string = render_to_string('invoices/invoice_pdf.html', {
        'invoice': invoice,
        'invoice_items': invoice_items,
        'user': request.user
    })
    
    # Generate PDF - lazy import to avoid errors during migrations
    try:
        from weasyprint import HTML
        html = HTML(string=html_string)
        pdf_file = html.write_pdf()
        response = HttpResponse(pdf_file, content_type='application/pdf')
    except (ImportError, OSError, Exception) as e:
        # WeasyPrint might be installed but missing system dependencies (GTK+ on Windows)
        error_msg = str(e)
        if 'libgobject' in error_msg or 'OSError' in str(type(e).__name__):
            messages.error(
                request, 
                'WeasyPrint requires GTK+ runtime libraries on Windows. '
                'Please install GTK+ from https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases '
                'or use an alternative PDF library like xhtml2pdf.'
            )
        else:
            try:
                import pdfkit
                pdf_file = pdfkit.from_string(html_string, False)
                response = HttpResponse(pdf_file, content_type='application/pdf')
            except (ImportError, Exception):
                messages.error(
                    request, 
                    'PDF generation library not available. WeasyPrint requires system dependencies. '
                    'Install GTK+ runtime or use pdfkit with wkhtmltopdf.'
                )
        if 'response' not in locals():
            return redirect('invoice_detail', pk=invoice.pk)
    
    filename = f'invoice_{invoice.invoice_number}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def invoice_send_email(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk, user=request.user)
    invoice_items = invoice.invoice_items.all()
    
    if request.method == 'POST':
        # Generate PDF - lazy import to avoid errors during migrations
        html_string = render_to_string('invoices/invoice_pdf.html', {
            'invoice': invoice,
            'invoice_items': invoice_items,
            'user': request.user
        })
        
        pdf_file = None
        try:
            from weasyprint import HTML
            html = HTML(string=html_string)
            pdf_file = html.write_pdf()
        except (ImportError, OSError, Exception) as e:
            error_msg = str(e)
            if 'libgobject' in error_msg or 'OSError' in str(type(e).__name__):
                messages.error(
                    request, 
                    'WeasyPrint requires GTK+ runtime libraries on Windows. '
                    'Please install GTK+ from https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases'
                )
            else:
                try:
                    import pdfkit
                    pdf_file = pdfkit.from_string(html_string, False)
                except (ImportError, Exception):
                    messages.error(request, 'PDF generation library not available. Install GTK+ runtime or use pdfkit.')
            if pdf_file is None:
                return redirect('invoice_detail', pk=invoice.pk)
        
        # Send email
        subject = f'Invoice {invoice.invoice_number} from {request.user.get_full_name() or request.user.username}'
        message = f"""
Dear {invoice.client.name},

Please find attached your invoice #{invoice.invoice_number}.

Invoice Date: {invoice.date}
Due Date: {invoice.due_date}
Total Amount: ${invoice.total_amount}

Thank you for your business!

Best regards,
{request.user.get_full_name() or request.user.username}
        """
        
        email = EmailMessage(
            subject=subject,
            body=message,
            from_email=settings.DEFAULT_FROM_EMAIL or request.user.email,
            to=[invoice.client.email],
        )
        
        email.attach(
            f'invoice_{invoice.invoice_number}.pdf',
            pdf_file,
            'application/pdf'
        )
        
        try:
            email.send()
            messages.success(request, f'Invoice sent successfully to {invoice.client.email}!')
        except Exception as e:
            messages.error(request, f'Error sending email: {str(e)}')
        
        return redirect('invoice_detail', pk=invoice.pk)
    
    return render(request, 'invoices/invoice_send_email.html', {
        'invoice': invoice
    })


from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.conf import settings

from .models import Client, Item, Invoice, InvoiceItem
from .serializers import (
    ClientSerializer, ItemSerializer, InvoiceSerializer, InvoiceCreateSerializer
)


class ClientViewSet(viewsets.ModelViewSet):
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Client.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ItemViewSet(viewsets.ModelViewSet):
    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Item.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class InvoiceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return InvoiceCreateSerializer
        return InvoiceSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        invoice = self.get_object()
        invoice_items = invoice.invoice_items.all()
        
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
        except (ImportError, OSError, Exception) as e:
            error_msg = str(e)
            if 'libgobject' in error_msg or 'OSError' in str(type(e).__name__):
                return Response(
                    {'error': 'WeasyPrint requires GTK+ runtime libraries on Windows. Install from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            try:
                import pdfkit
                pdf_file = pdfkit.from_string(html_string, False)
            except (ImportError, Exception):
                return Response(
                    {'error': 'PDF generation library not available. Install GTK+ runtime or use pdfkit.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        from django.http import HttpResponse
        response = HttpResponse(pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
        return response
    
    @action(detail=True, methods=['post'])
    def send_email(self, request, pk=None):
        invoice = self.get_object()
        invoice_items = invoice.invoice_items.all()
        
        html_string = render_to_string('invoices/invoice_pdf.html', {
            'invoice': invoice,
            'invoice_items': invoice_items,
            'user': request.user
        })
        
        # Generate PDF - lazy import to avoid errors during migrations
        pdf_file = None
        try:
            from weasyprint import HTML
            html = HTML(string=html_string)
            pdf_file = html.write_pdf()
        except (ImportError, OSError, Exception) as e:
            error_msg = str(e)
            if 'libgobject' in error_msg or 'OSError' in str(type(e).__name__):
                return Response(
                    {'error': 'WeasyPrint requires GTK+ runtime libraries on Windows. Install from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            try:
                import pdfkit
                pdf_file = pdfkit.from_string(html_string, False)
            except (ImportError, Exception):
                return Response(
                    {'error': 'PDF generation library not available. Install GTK+ runtime or use pdfkit.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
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
            return Response({'message': f'Invoice sent successfully to {invoice.client.email}!'})
        except Exception as e:
            return Response(
                {'error': f'Error sending email: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


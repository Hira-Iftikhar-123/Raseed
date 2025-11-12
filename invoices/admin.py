from django.contrib import admin
from .models import Client, Item, Invoice, InvoiceItem


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'company_name', 'user', 'created_at']
    list_filter = ['created_at', 'user']
    search_fields = ['name', 'email', 'company_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'unit_price', 'user', 'created_at']
    list_filter = ['created_at', 'user']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1
    readonly_fields = ['total']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'client', 'date', 'due_date', 'total_amount', 'status', 'user']
    list_filter = ['status', 'date', 'user']
    search_fields = ['invoice_number', 'client__name', 'client__email']
    readonly_fields = ['invoice_number', 'subtotal', 'tax_amount', 'total_amount', 'created_at', 'updated_at']
    inlines = [InvoiceItemInline]
    date_hierarchy = 'date'
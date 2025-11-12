from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Client, Item, Invoice, InvoiceItem


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'name', 'email', 'phone', 'address', 'company_name', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ['id', 'name', 'description', 'unit_price', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class InvoiceItemSerializer(serializers.ModelSerializer):
    item = ItemSerializer(read_only=True)
    item_id = serializers.PrimaryKeyRelatedField(
        queryset=Item.objects.all(),
        source='item',
        write_only=True
    )
    
    class Meta:
        model = InvoiceItem
        fields = ['id', 'item', 'item_id', 'quantity', 'unit_price', 'total']
        read_only_fields = ['unit_price', 'total']


class InvoiceSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)
    client_id = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(),
        source='client',
        write_only=True
    )
    invoice_items = InvoiceItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'client', 'client_id', 'date', 'due_date',
            'tax_rate', 'subtotal', 'tax_amount', 'total_amount', 'status',
            'notes', 'invoice_items', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'invoice_number', 'subtotal', 'tax_amount', 'total_amount',
            'created_at', 'updated_at'
        ]


class InvoiceCreateSerializer(serializers.ModelSerializer):
    items = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        help_text="List of items with 'item_id' and 'quantity'"
    )
    
    class Meta:
        model = Invoice
        fields = ['client', 'due_date', 'tax_rate', 'notes', 'items']
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user
        
        invoice = Invoice.objects.create(user=user, **validated_data)
        
        for item_data in items_data:
            item = Item.objects.get(id=item_data['item_id'], user=user)
            InvoiceItem.objects.create(
                invoice=invoice,
                item=item,
                quantity=item_data['quantity'],
                unit_price=item.unit_price
            )
        
        invoice.calculate_totals()
        return invoice


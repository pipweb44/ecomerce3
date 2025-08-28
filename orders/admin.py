from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory, OrderTracking, ShippingMethod

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'variant', 'quantity', 'price')

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('status', 'notes', 'created_at', 'created_by')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'payment_status', 'total_amount', 'created_at')
    list_filter = ('status', 'payment_status', 'created_at', 'shipped_at', 'delivered_at')
    search_fields = ('order_number', 'user__username', 'user__email', 'email', 'phone')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'status', 'payment_status', 'created_at', 'updated_at')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone')
        }),
        ('Shipping Address', {
            'fields': ('shipping_name', 'shipping_address', 'shipping_city', 'shipping_postal_code', 'shipping_country')
        }),
        ('Billing Address', {
            'fields': ('billing_name', 'billing_address', 'billing_city', 'billing_postal_code', 'billing_country')
        }),
        ('Order Totals', {
            'fields': ('subtotal', 'shipping_cost', 'tax_amount', 'total_amount')
        }),
        ('Timestamps', {
            'fields': ('shipped_at', 'delivered_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )

@admin.register(OrderTracking)
class OrderTrackingAdmin(admin.ModelAdmin):
    list_display = ('order', 'current_step', 'tracking_number', 'carrier')
    list_filter = ('current_step', 'carrier')
    search_fields = ('order__order_number', 'tracking_number')

@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'estimated_days', 'is_active')
    list_filter = ('is_active',)
    list_editable = ('price', 'estimated_days', 'is_active')

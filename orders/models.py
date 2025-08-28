from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product, ProductVariant
import uuid

User = get_user_model()

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    
    # Contact Information
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Shipping Address
    shipping_name = models.CharField(max_length=100)
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_postal_code = models.CharField(max_length=20)
    shipping_country = models.CharField(max_length=100, default='Egypt')
    
    # Billing Address (optional, can be same as shipping)
    billing_name = models.CharField(max_length=100, blank=True)
    billing_address = models.TextField(blank=True)
    billing_city = models.CharField(max_length=100, blank=True)
    billing_postal_code = models.CharField(max_length=20, blank=True)
    billing_country = models.CharField(max_length=100, blank=True)
    
    # Order totals
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Special instructions
    notes = models.TextField(blank=True, help_text="Special instructions or notes")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)
    
    def generate_order_number(self):
        import random
        import string
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    def __str__(self):
        return f"Order #{self.order_number}"
    
    @property
    def get_status_display_arabic(self):
        status_arabic = {
            'pending': 'في الانتظار',
            'confirmed': 'مؤكد',
            'processing': 'قيد التحضير',
            'shipped': 'تم الشحن',
            'delivered': 'تم التسليم',
            'cancelled': 'ملغي',
            'refunded': 'مسترد',
        }
        return status_arabic.get(self.status, self.get_status_display())

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    @property
    def total_price(self):
        return self.price * self.quantity

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Order Status Histories'
    
    def __str__(self):
        return f"{self.order.order_number} - {self.get_status_display()}"

class OrderTracking(models.Model):
    TRACKING_STEPS = [
        ('order_placed', 'Order Placed'),
        ('order_confirmed', 'Order Confirmed'),
        ('preparing', 'Preparing Your Order'),
        ('quality_check', 'Quality Check'),
        ('packaging', 'Packaging'),
        ('shipped', 'Shipped'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='tracking')
    current_step = models.CharField(max_length=20, choices=TRACKING_STEPS, default='order_placed')
    
    # Step completion timestamps
    order_placed_at = models.DateTimeField(auto_now_add=True)
    order_confirmed_at = models.DateTimeField(null=True, blank=True)
    preparing_at = models.DateTimeField(null=True, blank=True)
    quality_check_at = models.DateTimeField(null=True, blank=True)
    packaging_at = models.DateTimeField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    out_for_delivery_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Tracking information
    tracking_number = models.CharField(max_length=100, blank=True)
    carrier = models.CharField(max_length=100, blank=True)
    estimated_delivery = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Tracking for {self.order.order_number}"
    
    def get_completed_steps(self):
        """Return list of completed steps with timestamps"""
        steps = []
        step_fields = {
            'order_placed': self.order_placed_at,
            'order_confirmed': self.order_confirmed_at,
            'preparing': self.preparing_at,
            'quality_check': self.quality_check_at,
            'packaging': self.packaging_at,
            'shipped': self.shipped_at,
            'out_for_delivery': self.out_for_delivery_at,
            'delivered': self.delivered_at,
        }
        
        for step, timestamp in step_fields.items():
            if timestamp:
                steps.append({
                    'step': step,
                    'display': dict(self.TRACKING_STEPS)[step],
                    'timestamp': timestamp,
                    'completed': True
                })
        
        return steps
    
    def get_progress_percentage(self):
        """Calculate progress percentage based on completed steps"""
        completed_steps = len(self.get_completed_steps())
        total_steps = len(self.TRACKING_STEPS)
        return int((completed_steps / total_steps) * 100)

class ShippingMethod(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_days = models.PositiveIntegerField(help_text="Estimated delivery days")
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - {self.price} EGP"

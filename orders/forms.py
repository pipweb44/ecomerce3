from django import forms
from .models import Order, ShippingMethod

class CheckoutForm(forms.ModelForm):
    shipping_method = forms.ModelChoiceField(
        queryset=ShippingMethod.objects.filter(is_active=True),
        widget=forms.RadioSelect,
        empty_label=None
    )
    
    same_as_shipping = forms.BooleanField(
        required=False,
        initial=True,
        label="Billing address is the same as shipping address"
    )
    
    class Meta:
        model = Order
        fields = [
            'email', 'phone', 'shipping_name', 'shipping_address', 
            'shipping_city', 'shipping_postal_code', 'shipping_country',
            'billing_name', 'billing_address', 'billing_city', 
            'billing_postal_code', 'billing_country', 'notes'
        ]
        widgets = {
            'shipping_address': forms.Textarea(attrs={'rows': 3}),
            'billing_address': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any special instructions...'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill with user data if available
        if user and user.is_authenticated:
            self.fields['email'].initial = user.email
            self.fields['phone'].initial = user.phone
            self.fields['shipping_name'].initial = f"{user.first_name} {user.last_name}".strip()
            self.fields['shipping_address'].initial = user.address
            self.fields['shipping_city'].initial = user.city
            self.fields['shipping_postal_code'].initial = user.postal_code

class OrderStatusUpdateForm(forms.ModelForm):
    notes = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        help_text="Add notes about this status change"
    )
    
    class Meta:
        model = Order
        fields = ['status']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].widget.attrs.update({'class': 'form-select'})

class OrderTrackingUpdateForm(forms.Form):
    step = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    tracking_number = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    carrier = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    estimated_delivery = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'})
    )
    
    def __init__(self, *args, **kwargs):
        from .models import OrderTracking
        super().__init__(*args, **kwargs)
        self.fields['step'].choices = OrderTracking.TRACKING_STEPS

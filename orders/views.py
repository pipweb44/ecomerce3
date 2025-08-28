from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal
from .models import Order, OrderItem, OrderTracking, OrderStatusHistory, ShippingMethod
from .forms import CheckoutForm, OrderStatusUpdateForm, OrderTrackingUpdateForm
from cart.models import Cart

@login_required
def checkout(request):
    """Checkout process with contact form"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart:detail')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            # Create order
            order = form.save(commit=False)
            order.user = request.user
            order.subtotal = cart.total_price
            
            # Get shipping method
            shipping_method = form.cleaned_data['shipping_method']
            order.shipping_cost = shipping_method.price
            order.total_amount = order.subtotal + order.shipping_cost
            
            # Handle billing address
            if form.cleaned_data['same_as_shipping']:
                order.billing_name = order.shipping_name
                order.billing_address = order.shipping_address
                order.billing_city = order.shipping_city
                order.billing_postal_code = order.shipping_postal_code
                order.billing_country = order.shipping_country
            
            order.save()
            
            # Create order items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    variant=cart_item.variant,
                    quantity=cart_item.quantity,
                    price=cart_item.product.get_price
                )
            
            # Create order tracking
            OrderTracking.objects.create(order=order)
            
            # Create status history
            OrderStatusHistory.objects.create(
                order=order,
                status='pending',
                notes='Order placed successfully'
            )
            
            # Clear cart
            cart.clear()
            
            messages.success(request, f'Order #{order.order_number} placed successfully!')
            return redirect('orders:detail', order_number=order.order_number)
    else:
        form = CheckoutForm(user=request.user)
    
    context = {
        'form': form,
        'cart': cart,
        'shipping_methods': ShippingMethod.objects.filter(is_active=True)
    }
    return render(request, 'orders/checkout.html', context)

@login_required
def order_list(request):
    """User's order history"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/list.html', {'orders': orders})

@login_required
def order_detail(request, order_number):
    """Order detail page"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/detail.html', {'order': order})

@login_required
def order_tracking(request, order_number):
    """Order tracking page with step-by-step progress"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    tracking = get_object_or_404(OrderTracking, order=order)
    
    context = {
        'order': order,
        'tracking': tracking,
        'completed_steps': tracking.get_completed_steps(),
        'progress_percentage': tracking.get_progress_percentage(),
    }
    return render(request, 'orders/tracking.html', context)

@staff_member_required
def admin_order_list(request):
    """Admin order management"""
    orders = Order.objects.all().order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    context = {
        'orders': orders,
        'status_choices': Order.STATUS_CHOICES,
        'selected_status': status,
    }
    return render(request, 'orders/admin_list.html', context)

@staff_member_required
def admin_order_detail(request, order_number):
    """Admin order detail with management options"""
    order = get_object_or_404(Order, order_number=order_number)
    status_history = order.status_history.all()
    
    context = {
        'order': order,
        'status_history': status_history,
    }
    return render(request, 'orders/admin_detail.html', context)

@staff_member_required
def admin_update_order(request, order_number):
    """Admin order status update"""
    order = get_object_or_404(Order, order_number=order_number)
    
    if request.method == 'POST':
        status_form = OrderStatusUpdateForm(request.POST, instance=order)
        tracking_form = OrderTrackingUpdateForm(request.POST)
        
        if status_form.is_valid():
            old_status = order.status
            order = status_form.save()
            
            # Create status history entry
            OrderStatusHistory.objects.create(
                order=order,
                status=order.status,
                notes=status_form.cleaned_data.get('notes', ''),
                created_by=request.user
            )
            
            # Update tracking if form is valid
            if tracking_form.is_valid():
                tracking, created = OrderTracking.objects.get_or_create(order=order)
                step = tracking_form.cleaned_data['step']
                
                # Update tracking timestamps
                if step and hasattr(tracking, f"{step}_at"):
                    setattr(tracking, f"{step}_at", timezone.now())
                    tracking.current_step = step
                
                if tracking_form.cleaned_data['tracking_number']:
                    tracking.tracking_number = tracking_form.cleaned_data['tracking_number']
                
                if tracking_form.cleaned_data['carrier']:
                    tracking.carrier = tracking_form.cleaned_data['carrier']
                
                if tracking_form.cleaned_data['estimated_delivery']:
                    tracking.estimated_delivery = tracking_form.cleaned_data['estimated_delivery']
                
                tracking.save()
            
            # Update order timestamps based on status
            if order.status == 'shipped' and not order.shipped_at:
                order.shipped_at = timezone.now()
                order.save()
            elif order.status == 'delivered' and not order.delivered_at:
                order.delivered_at = timezone.now()
                order.save()
            
            messages.success(request, f'Order #{order.order_number} updated successfully!')
            return redirect('orders:admin_detail', order_number=order.order_number)
    else:
        status_form = OrderStatusUpdateForm(instance=order)
        tracking_form = OrderTrackingUpdateForm()
    
    context = {
        'order': order,
        'status_form': status_form,
        'tracking_form': tracking_form,
    }
    return render(request, 'orders/admin_update.html', context)

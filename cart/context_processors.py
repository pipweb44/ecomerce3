from .models import Cart

def cart(request):
    """Add cart information to all templates"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        return {
            'cart': cart,
            'cart_items_count': cart.total_items,
            'cart_total': cart.total_price,
        }
    return {
        'cart': None,
        'cart_items_count': 0,
        'cart_total': 0,
    }

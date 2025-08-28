from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.http import JsonResponse
from .models import Product, Category, Brand, Wishlist, Review
from .filters import ProductFilter
from cart.models import Cart, CartItem

def home_view(request):
    """Homepage with featured products and categories"""
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    categories = Category.objects.filter(is_active=True)[:6]
    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'new_arrivals': new_arrivals,
    }
    return render(request, 'products/home.html', context)

def product_list_view(request):
    """Product listing with advanced filtering"""
    products = Product.objects.filter(is_active=True).select_related('category', 'brand').prefetch_related('images')
    
    # Apply filters
    product_filter = ProductFilter(request.GET, queryset=products)
    filtered_products = product_filter.qs
    
    # Handle ordering
    ordering = request.GET.get('ordering', '')
    if ordering:
        filtered_products = filtered_products.order_by(ordering)
    
    # Pagination
    paginator = Paginator(filtered_products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'filter': product_filter,
        'page_obj': page_obj,
        'products': page_obj,
        'total_products': filtered_products.count(),
    }
    return render(request, 'products/list.html', context)

def product_detail_view(request, slug):
    """Product detail page with reviews and recommendations"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    # Get product images
    images = product.images.all().order_by('order')
    
    # Get product reviews
    reviews = product.reviews.filter(is_verified=True).order_by('-created_at')
    avg_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating']
    
    # Get related products
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id)[:4]
    
    # Check if product is in user's wishlist
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
    
    context = {
        'product': product,
        'images': images,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'related_products': related_products,
        'in_wishlist': in_wishlist,
    }
    return render(request, 'products/detail.html', context)

def category_view(request, slug):
    """Category page showing products in specific category"""
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True)
    
    # Apply filters
    product_filter = ProductFilter(request.GET, queryset=products)
    filtered_products = product_filter.qs
    
    # Pagination
    paginator = Paginator(filtered_products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'filter': product_filter,
        'page_obj': page_obj,
        'products': page_obj,
    }
    return render(request, 'products/category.html', context)

@login_required
def add_to_wishlist(request, product_id):
    """Add/remove product from wishlist"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )
        
        if created:
            messages.success(request, f'{product.name} added to wishlist!')
            in_wishlist = True
        else:
            wishlist_item.delete()
            messages.info(request, f'{product.name} removed from wishlist!')
            in_wishlist = False
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'in_wishlist': in_wishlist})
        
        return redirect('products:detail', slug=product.slug)
    
    return redirect('products:list')

@login_required
def wishlist_view(request):
    """User's wishlist page"""
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'products/wishlist.html', context)

def search_view(request):
    """Search products"""
    query = request.GET.get('q', '')
    products = Product.objects.none()
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query),
            is_active=True
        ).distinct()
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'query': query,
        'page_obj': page_obj,
        'products': page_obj,
        'total_results': products.count(),
    }
    return render(request, 'products/search.html', context)

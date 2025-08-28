import django_filters
from django import forms
from .models import Product, Category, Brand, Color, Size

class ProductFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search products...'
        })
    )
    
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="All Categories"
    )
    
    brand = django_filters.ModelChoiceFilter(
        queryset=Brand.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="All Brands"
    )
    
    gender = django_filters.ChoiceFilter(
        choices=Product.GENDER_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label="All Genders"
    )
    
    price_min = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min Price'
        })
    )
    
    price_max = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max Price'
        })
    )
    
    is_featured = django_filters.BooleanFilter(
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    has_discount = django_filters.BooleanFilter(
        field_name='discount_price',
        lookup_expr='isnull',
        exclude=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    in_stock = django_filters.BooleanFilter(
        field_name='stock_quantity',
        lookup_expr='gt',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Product
        fields = ['name', 'category', 'brand', 'gender', 'is_featured']

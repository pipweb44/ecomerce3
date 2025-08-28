from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Category, Brand, Color, Size, Product, ProductImage, ProductVariant
import requests
import os
from django.core.files.base import ContentFile
from django.conf import settings

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate the database with sample products and images'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate products...'))
        
        # Create categories
        categories_data = [
            ('Mens Clothing', 'mens-clothing', 'Stylish clothing for men'),
            ('Womens Clothing', 'womens-clothing', 'Elegant clothing for women'),
            ('Accessories', 'accessories', 'Fashion accessories'),
            ('Shoes', 'shoes', 'Comfortable and stylish footwear'),
            ('Sportswear', 'sportswear', 'Athletic and casual wear'),
        ]
        
        for name, slug, desc in categories_data:
            category, created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc}
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Create brands
        brands_data = [
            ('Elegant Fashion', 'elegant-fashion', 'Premium fashion brand'),
            ('Urban Style', 'urban-style', 'Modern urban clothing'),
            ('Classic Wear', 'classic-wear', 'Timeless fashion pieces'),
            ('Sport Elite', 'sport-elite', 'High-performance sportswear'),
        ]
        
        for name, slug, desc in brands_data:
            brand, created = Brand.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc}
            )
            if created:
                self.stdout.write(f'Created brand: {brand.name}')

        # Create colors
        colors = [
            ('Black', '#000000'),
            ('White', '#FFFFFF'),
            ('Navy Blue', '#000080'),
            ('Gray', '#808080'),
            ('Red', '#FF0000'),
            ('Blue', '#0000FF'),
        ]
        
        for name, hex_code in colors:
            color, created = Color.objects.get_or_create(
                name=name,
                defaults={'hex_code': hex_code}
            )
            if created:
                self.stdout.write(f'Created color: {color.name}')

        # Create sizes
        sizes = ['XS', 'S', 'M', 'L', 'XL', 'XXL']
        
        for size_name in sizes:
            size, created = Size.objects.get_or_create(name=size_name)
            if created:
                self.stdout.write(f'Created size: {size.name}')

        # Sample products with real image URLs
        products = [
            {
                'name': 'Classic White T-Shirt',
                'slug': 'classic-white-t-shirt',
                'sku': 'CWT-001',
                'description': 'A comfortable and versatile white t-shirt made from premium cotton.',
                'price': 29.99,
                'category': 'mens-clothing',
                'brand': 'elegant-fashion',
                'gender': 'male',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&h=600&fit=crop'
            },
            {
                'name': 'Elegant Black Dress',
                'slug': 'elegant-black-dress',
                'sku': 'EBD-002',
                'description': 'A sophisticated black dress perfect for evening events.',
                'price': 89.99,
                'category': 'womens-clothing',
                'brand': 'elegant-fashion',
                'gender': 'female',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?w=500&h=600&fit=crop'
            },
            {
                'name': 'Denim Jacket',
                'slug': 'denim-jacket',
                'sku': 'DJ-003',
                'description': 'Classic denim jacket with a modern fit.',
                'price': 79.99,
                'category': 'mens-clothing',
                'brand': 'urban-style',
                'gender': 'unisex',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1544966503-7cc5ac882d5f?w=500&h=600&fit=crop'
            },
            {
                'name': 'Casual Sneakers',
                'slug': 'casual-sneakers',
                'sku': 'CS-004',
                'description': 'Comfortable white sneakers perfect for everyday wear.',
                'price': 69.99,
                'category': 'shoes',
                'brand': 'sport-elite',
                'gender': 'unisex',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500&h=600&fit=crop'
            },
            {
                'name': 'Wool Sweater',
                'slug': 'wool-sweater',
                'sku': 'WS-005',
                'description': 'Cozy wool sweater perfect for cold weather.',
                'price': 59.99,
                'category': 'womens-clothing',
                'brand': 'classic-wear',
                'gender': 'female',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&h=600&fit=crop'
            },
            {
                'name': 'Leather Handbag',
                'slug': 'leather-handbag',
                'sku': 'LH-006',
                'description': 'Premium leather handbag with elegant design.',
                'price': 129.99,
                'category': 'accessories',
                'brand': 'elegant-fashion',
                'gender': 'female',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=600&fit=crop'
            },
        ]

        # Create products
        for product_data in products:
            try:
                category = Category.objects.get(slug=product_data['category'])
                brand = Brand.objects.get(slug=product_data['brand'])
                
                product, created = Product.objects.get_or_create(
                    slug=product_data['slug'],
                    defaults={
                        'name': product_data['name'],
                        'sku': product_data['sku'],
                        'description': product_data['description'],
                        'price': product_data['price'],
                        'category': category,
                        'brand': brand,
                        'gender': product_data['gender'],
                        'is_featured': product_data['is_featured'],
                        'stock_quantity': 50,
                    }
                )
                
                if created:
                    self.stdout.write(f'Created product: {product.name}')
                    
                    # Download and save image
                    try:
                        response = requests.get(product_data['image_url'], timeout=10)
                        if response.status_code == 200:
                            image_name = f"{product.slug}_main.jpg"
                            product_image = ProductImage.objects.create(
                                product=product,
                                is_main=True
                            )
                            product_image.image.save(
                                image_name,
                                ContentFile(response.content),
                                save=True
                            )
                            self.stdout.write(f'Added image for: {product.name}')
                    except Exception as e:
                        self.stdout.write(
                            self.style.WARNING(f'Could not download image for {product.name}: {e}')
                        )
                    
                    # Create product variants
                    colors = Color.objects.all()[:3]  # Get first 3 colors
                    sizes = Size.objects.filter(name__in=['S', 'M', 'L', 'XL'])
                    
                    for i, color in enumerate(colors):
                        for j, size in enumerate(sizes):
                            variant_sku = f"{product.sku}-{color.name[:3].upper()}-{size.name}"
                            variant, variant_created = ProductVariant.objects.get_or_create(
                                product=product,
                                color=color,
                                size=size,
                                defaults={
                                    'stock_quantity': 10,
                                    'additional_price': 0.00,
                                    'sku': variant_sku
                                }
                            )
                            if variant_created:
                                self.stdout.write(f'Created variant: {product.name} - {color.name} - {size.name}')
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error creating product {product_data["name"]}: {e}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated products!')
        )

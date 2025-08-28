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
        categories = [
            {'name': 'Mens Clothing', 'description': 'Stylish clothing for men'},
            {'name': 'Womens Clothing', 'description': 'Elegant clothing for women'},
            {'name': 'Accessories', 'description': 'Fashion accessories'},
            {'name': 'Shoes', 'description': 'Comfortable and stylish footwear'},
            {'name': 'Sportswear', 'description': 'Athletic and casual wear'},
        ]
        
        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'slug': cat_data['name'].lower().replace(' ', '-').replace("'", "")
                }
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Create brands
        brands = [
            {'name': 'Elegant Fashion', 'description': 'Premium fashion brand'},
            {'name': 'Urban Style', 'description': 'Modern urban clothing'},
            {'name': 'Classic Wear', 'description': 'Timeless fashion pieces'},
            {'name': 'Sport Elite', 'description': 'High-performance sportswear'},
        ]
        
        for brand_data in brands:
            brand, created = Brand.objects.get_or_create(
                name=brand_data['name'],
                defaults={
                    'description': brand_data['description'],
                    'slug': brand_data['name'].lower().replace(' ', '-').replace("'", "")
                }
            )
            if created:
                self.stdout.write(f'Created brand: {brand.name}')

        # Create colors
        colors = [
            {'name': 'Black', 'hex_code': '#000000'},
            {'name': 'White', 'hex_code': '#FFFFFF'},
            {'name': 'Navy Blue', 'hex_code': '#000080'},
            {'name': 'Gray', 'hex_code': '#808080'},
            {'name': 'Red', 'hex_code': '#FF0000'},
            {'name': 'Blue', 'hex_code': '#0000FF'},
            {'name': 'Green', 'hex_code': '#008000'},
            {'name': 'Brown', 'hex_code': '#A52A2A'},
        ]
        
        for color_data in colors:
            color, created = Color.objects.get_or_create(
                name=color_data['name'],
                defaults={'hex_code': color_data['hex_code']}
            )
            if created:
                self.stdout.write(f'Created color: {color.name}')

        # Create sizes
        sizes = ['XS', 'S', 'M', 'L', 'XL', 'XXL', '38', '39', '40', '41', '42', '43', '44']
        
        for size_name in sizes:
            size, created = Size.objects.get_or_create(name=size_name)
            if created:
                self.stdout.write(f'Created size: {size.name}')

        # Sample products with real image URLs and unique slugs
        products = [
            {
                'name': 'Classic White T-Shirt',
                'description': 'A comfortable and versatile white t-shirt made from premium cotton. Perfect for casual wear or layering.',
                'price': 29.99,
                'category': 'Mens Clothing',
                'brand': 'Elegant Fashion',
                'gender': 'male',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&h=600&fit=crop',
                'slug': 'classic-white-t-shirt'
            },
            {
                'name': 'Elegant Black Dress',
                'description': 'A sophisticated black dress perfect for evening events and special occasions. Flattering fit and premium fabric.',
                'price': 89.99,
                'category': 'Womens Clothing',
                'brand': 'Elegant Fashion',
                'gender': 'female',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?w=500&h=600&fit=crop',
                'slug': 'elegant-black-dress'
            },
            {
                'name': 'Denim Jacket',
                'description': 'Classic denim jacket with a modern fit. Perfect for layering and adding style to any outfit.',
                'price': 79.99,
                'category': 'Mens Clothing',
                'brand': 'Urban Style',
                'gender': 'unisex',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1544966503-7cc5ac882d5f?w=500&h=600&fit=crop',
                'slug': 'denim-jacket'
            },
            {
                'name': 'Casual Sneakers',
                'description': 'Comfortable white sneakers perfect for everyday wear. Durable construction and stylish design.',
                'price': 69.99,
                'category': 'Shoes',
                'brand': 'Sport Elite',
                'gender': 'unisex',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500&h=600&fit=crop'
            },
            {
                'name': 'Wool Sweater',
                'description': 'Cozy wool sweater perfect for cold weather. Soft texture and classic design.',
                'price': 59.99,
                'category': 'Womens Clothing',
                'brand': 'Classic Wear',
                'gender': 'female',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&h=600&fit=crop'
            },
            {
                'name': 'Leather Handbag',
                'description': 'Premium leather handbag with elegant design. Spacious interior and durable construction.',
                'price': 129.99,
                'category': 'Accessories',
                'brand': 'Elegant Fashion',
                'gender': 'female',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=600&fit=crop'
            },
            {
                'name': 'Running Shorts',
                'description': 'Lightweight running shorts with moisture-wicking fabric. Perfect for workouts and sports.',
                'price': 34.99,
                'category': 'Sportswear',
                'brand': 'Sport Elite',
                'gender': 'unisex',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1506629905607-d9d36b17cb8f?w=500&h=600&fit=crop'
            },
            {
                'name': 'Formal Shirt',
                'description': 'Crisp white formal shirt perfect for business and formal occasions. Premium cotton blend.',
                'price': 49.99,
                'category': 'Mens Clothing',
                'brand': 'Classic Wear',
                'gender': 'male',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=500&h=600&fit=crop'
            },
            {
                'name': 'Summer Sundress',
                'description': 'Light and airy sundress perfect for summer days. Floral pattern and comfortable fit.',
                'price': 64.99,
                'category': 'Womens Clothing',
                'brand': 'Urban Style',
                'gender': 'female',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=500&h=600&fit=crop'
            },
            {
                'name': 'Baseball Cap',
                'description': 'Classic baseball cap with adjustable strap. Perfect for casual wear and sun protection.',
                'price': 24.99,
                'category': 'Accessories',
                'brand': 'Urban Style',
                'gender': 'unisex',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=500&h=600&fit=crop'
            },
            {
                'name': 'Yoga Leggings',
                'description': 'High-performance yoga leggings with four-way stretch. Comfortable and supportive for all activities.',
                'price': 44.99,
                'category': 'Sportswear',
                'brand': 'Sport Elite',
                'gender': 'female',
                'is_featured': False,
                'image_url': 'https://images.unsplash.com/photo-1506629905607-d9d36b17cb8f?w=500&h=600&fit=crop'
            },
            {
                'name': 'Leather Boots',
                'description': 'Durable leather boots with classic design. Perfect for both casual and semi-formal occasions.',
                'price': 149.99,
                'category': 'Shoes',
                'brand': 'Classic Wear',
                'gender': 'male',
                'is_featured': True,
                'image_url': 'https://images.unsplash.com/photo-1608256246200-53e8b47b2dc5?w=500&h=600&fit=crop'
            },
        ]

        # Create products
        for product_data in products:
            try:
                category = Category.objects.get(name=product_data['category'])
                brand = Brand.objects.get(name=product_data['brand'])
                
                product, created = Product.objects.get_or_create(
                    name=product_data['name'],
                    defaults={
                        'description': product_data['description'],
                        'price': product_data['price'],
                        'category': category,
                        'brand': brand,
                        'gender': product_data['gender'],
                        'is_featured': product_data['is_featured'],
                        'stock_quantity': 50,
                        'sku': product_data['name'].replace(' ', '-').upper()[:20],
                        'slug': product_data.get('slug', product_data['name'].lower().replace(' ', '-'))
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
                    
                    for color in colors:
                        for size in sizes:
                            variant, variant_created = ProductVariant.objects.get_or_create(
                                product=product,
                                color=color,
                                size=size,
                                defaults={
                                    'stock_quantity': 10,
                                    'additional_price': 0.00,
                                    'sku': f"{product.sku}-{color.name[:3].upper()}-{size.name}"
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

"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from products.views import home_view
from accounts.views import profile_view, register_view, login_view, logout_view
from dashboard_views import (
    tables_view, billing_view, virtual_reality_view, rtl_view, notifications_view,
    dashboard_view, sign_in_view, sign_up_view, user_profile_view, user_management_view,
    map_view, pricing_view, charts_view, calendar_view, widgets_view, icons_view, typography_view
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='index'),  # Add named index URL for material dashboard
    path('dashboard/', dashboard_view, name='dashboard'),  # Dashboard page
    path('profile/', profile_view, name='profile'),  # Global profile URL for material dashboard
    path('register/', register_view, name='register'),  # Global register URL for material dashboard
    path('login/', login_view, name='login'),  # Global login URL for material dashboard
    path('logout/', logout_view, name='logout'),  # Global logout URL for material dashboard
    path('sign-in/', sign_in_view, name='sign_in'),  # Sign in page
    path('sign-up/', sign_up_view, name='sign_up'),  # Sign up page
    path('user-profile/', user_profile_view, name='user_profile'),  # User profile page
    path('user-management/', user_management_view, name='user_management'),  # User management page
    path('tables/', tables_view, name='tables'),  # Material dashboard sidebar URL
    path('billing/', billing_view, name='billing'),  # Material dashboard sidebar URL
    path('virtual-reality/', virtual_reality_view, name='virtual_reality'),  # Material dashboard sidebar URL
    path('rtl/', rtl_view, name='rtl'),  # Material dashboard sidebar URL
    path('notifications/', notifications_view, name='notifications'),  # Material dashboard sidebar URL
    path('map/', map_view, name='map'),  # Map page
    path('pricing/', pricing_view, name='pricing'),  # Pricing page
    path('charts/', charts_view, name='charts'),  # Charts page
    path('calendar/', calendar_view, name='calendar'),  # Calendar page
    path('widgets/', widgets_view, name='widgets'),  # Widgets page
    path('icons/', icons_view, name='icons'),  # Icons page
    path('typography/', typography_view, name='typography'),  # Typography page
    path('', include('products.urls')),
    path('accounts/', include('accounts.urls')),
    path('cart/', include('cart.urls')),
    path('orders/', include('orders.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

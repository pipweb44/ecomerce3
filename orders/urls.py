from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_list, name='list'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<str:order_number>/', views.order_detail, name='detail'),
    path('order/<str:order_number>/track/', views.order_tracking, name='tracking'),
    path('admin/orders/', views.admin_order_list, name='admin_list'),
    path('admin/order/<str:order_number>/', views.admin_order_detail, name='admin_detail'),
    path('admin/order/<str:order_number>/update/', views.admin_update_order, name='admin_update'),
]

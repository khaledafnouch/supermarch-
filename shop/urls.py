from django.urls import path
from . import views

urlpatterns = [
    # Public Shop
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('lang/<str:lang_code>/', views.switch_language, name='switch_language'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/', views.cart_add, name='cart_add'),
    path('cart/update/', views.cart_update, name='cart_update'),

    # Admin Dashboard Auth
    path('dashboard/login/', views.admin_login, name='admin_login'),
    path('dashboard/logout/', views.admin_logout, name='admin_logout'),

    # Admin Dashboard
    path('dashboard/', views.dashboard_home, name='dashboard_home'),

    # Dashboard Products (Articles)
    path('dashboard/products/', views.dashboard_products, name='dashboard_products'),
    path('dashboard/products/<int:pk>/edit/', views.dashboard_product_edit, name='dashboard_product_edit'),
    path('dashboard/products/<int:pk>/delete/', views.dashboard_product_delete, name='dashboard_product_delete'),

    # Dashboard Categories
    path('dashboard/categories/', views.dashboard_categories, name='dashboard_categories'),
    path('dashboard/categories/<int:pk>/edit/', views.dashboard_category_edit, name='dashboard_category_edit'),
    path('dashboard/categories/<int:pk>/delete/', views.dashboard_category_delete, name='dashboard_category_delete'),

    # Dashboard Banners / Ads
    path('dashboard/banners/', views.dashboard_banners, name='dashboard_banners'),
    path('dashboard/banners/<int:pk>/edit/', views.dashboard_banner_edit, name='dashboard_banner_edit'),
    path('dashboard/banners/<int:pk>/delete/', views.dashboard_banner_delete, name='dashboard_banner_delete'),

    # Dashboard Orders
    path('dashboard/orders/', views.dashboard_orders, name='dashboard_orders'),
    path('dashboard/orders/<int:pk>/status/', views.dashboard_order_status, name='dashboard_order_status'),
    path('dashboard/orders/<int:pk>/delete/', views.dashboard_order_delete, name='dashboard_order_delete'),

    # Dashboard Visitors
    path('dashboard/visitors/', views.dashboard_visitors, name='dashboard_visitors'),
]

from django.contrib import admin
from .models import Category, Product, BannerAd, Order, OrderItem, VisitorLog

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(BannerAd)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(VisitorLog)

from django import forms
from .models import Category, Product, BannerAd, Order


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name_fr', 'name_ar', 'slug', 'icon', 'order']
        widgets = {
            'name_fr': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ex: Fruits & Légumes'}),
            'name_ar': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'مثال: خضر وغلال', 'dir': 'rtl'}),
            'slug': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'fruits-legumes'}),
            'icon': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '🥦'}),
            'order': forms.NumberInput(attrs={'class': 'form-input'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category', 'name_fr', 'name_ar', 'description_fr', 'description_ar',
            'price', 'promo_price', 'unit', 'stock', 'image', 'is_promo', 'is_new', 'is_active'
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-input'}),
            'name_fr': forms.TextInput(attrs={'class': 'form-input'}),
            'name_ar': forms.TextInput(attrs={'class': 'form-input', 'dir': 'rtl'}),
            'description_fr': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'description_ar': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'dir': 'rtl'}),
            'price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.001'}),
            'promo_price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.001'}),
            'unit': forms.Select(attrs={'class': 'form-input'}),
            'stock': forms.NumberInput(attrs={'class': 'form-input'}),
            'image': forms.FileInput(attrs={'class': 'form-input'}),
        }


class BannerAdForm(forms.ModelForm):
    class Meta:
        model = BannerAd
        fields = [
            'title_fr', 'title_ar', 'subtitle_fr', 'subtitle_ar',
            'badge_type', 'image', 'link_category', 'bg_color', 'is_active', 'order'
        ]
        widgets = {
            'title_fr': forms.TextInput(attrs={'class': 'form-input'}),
            'title_ar': forms.TextInput(attrs={'class': 'form-input', 'dir': 'rtl'}),
            'subtitle_fr': forms.TextInput(attrs={'class': 'form-input'}),
            'subtitle_ar': forms.TextInput(attrs={'class': 'form-input', 'dir': 'rtl'}),
            'badge_type': forms.Select(attrs={'class': 'form-input'}),
            'image': forms.FileInput(attrs={'class': 'form-input'}),
            'link_category': forms.Select(attrs={'class': 'form-input'}),
            'bg_color': forms.TextInput(attrs={'class': 'form-input', 'type': 'color'}),
            'order': forms.NumberInput(attrs={'class': 'form-input'}),
        }


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'phone', 'address', 'notes']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-input', 'required': True}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'required': True}),
            'address': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'required': True}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }

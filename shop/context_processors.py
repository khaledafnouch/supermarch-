from .models import Category


def site_context(request):
    lang = request.session.get('lang', 'fr')
    cart = request.session.get('cart', {})
    cart_count = sum(item['qty'] for item in cart.values())
    categories = Category.objects.all()
    return {
        'lang': lang,
        'is_rtl': lang == 'ar',
        'cart_count': cart_count,
        'nav_categories': categories,
    }

import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Category, Product, BannerAd, Order, OrderItem, VisitorLog
from .forms import CategoryForm, ProductForm, BannerAdForm, CheckoutForm


def is_admin(user):
    return user.is_authenticated and user.is_staff


# ========================
# LANGUAGE SWITCHER
# ========================
def switch_language(request, lang_code):
    if lang_code in ['fr', 'ar']:
        request.session['lang'] = lang_code
    return redirect(request.META.get('HTTP_REFERER', '/'))


# ========================
# PUBLIC SHOP VIEWS
# ========================
def home(request):
    banners = BannerAd.objects.filter(is_active=True)
    categories = Category.objects.all()
    promo_products = Product.objects.filter(is_active=True, is_promo=True)[:8]
    new_products = Product.objects.filter(is_active=True, is_new=True)[:8]
    all_products = Product.objects.filter(is_active=True)[:12]

    context = {
        'banners': banners,
        'categories': categories,
        'promo_products': promo_products,
        'new_products': new_products,
        'all_products': all_products,
    }
    return render(request, 'shop/home.html', context)


def catalog(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True)

    cat_slug = request.GET.get('category')
    filter_type = request.GET.get('filter')
    query = request.GET.get('q', '').strip()

    active_category = None
    if cat_slug:
        active_category = get_object_or_404(Category, slug=cat_slug)
        products = products.filter(category=active_category)

    if filter_type == 'promo':
        products = products.filter(is_promo=True)
    elif filter_type == 'new':
        products = products.filter(is_new=True)

    if query:
        products = products.filter(
            Q(name_fr__icontains=query) |
            Q(name_ar__icontains=query) |
            Q(description_fr__icontains=query) |
            Q(description_ar__icontains=query)
        )

    context = {
        'categories': categories,
        'products': products,
        'active_category': active_category,
        'filter_type': filter_type,
        'query': query,
    }
    return render(request, 'shop/catalog.html', context)


# ========================
# CART & CHECKOUT
# ========================
@require_POST
def cart_add(request):
    data = json.loads(request.body)
    product_id = str(data.get('product_id'))
    qty = int(data.get('qty', 1))

    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = request.session.get('cart', {})

    if product_id in cart:
        cart[product_id]['qty'] += qty
    else:
        cart[product_id] = {
            'qty': qty,
            'price': str(product.current_price),
        }

    if cart[product_id]['qty'] <= 0:
        del cart[product_id]

    request.session['cart'] = cart
    total_items = sum(item['qty'] for item in cart.values())
    return JsonResponse({'status': 'ok', 'cart_count': total_items})


def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = Decimal('0.000')

    for pid, item in list(cart.items()):
        product = Product.objects.filter(id=pid, is_active=True).first()
        if product:
            qty = item['qty']
            subtotal = product.current_price * qty
            total += subtotal
            cart_items.append({
                'product': product,
                'qty': qty,
                'subtotal': subtotal,
            })
        else:
            del cart[pid]
            request.session['cart'] = cart

    form = CheckoutForm()
    if request.method == 'POST' and cart_items:
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total_amount = total
            order.save()

            lang = request.session.get('lang', 'fr')
            for entry in cart_items:
                p = entry['product']
                OrderItem.objects.create(
                    order=order,
                    product=p,
                    product_name=p.name_ar if lang == 'ar' else p.name_fr,
                    quantity=entry['qty'],
                    unit_price=p.current_price,
                )
                if p.stock >= entry['qty']:
                    p.stock -= entry['qty']
                    p.save()

            request.session['cart'] = {}
            return render(request, 'shop/order_success.html', {'order': order})

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
        'form': form,
    })


@require_POST
def cart_update(request):
    data = json.loads(request.body)
    product_id = str(data.get('product_id'))
    action = data.get('action')
    cart = request.session.get('cart', {})

    if product_id in cart:
        if action == 'inc':
            cart[product_id]['qty'] += 1
        elif action == 'dec':
            cart[product_id]['qty'] -= 1
            if cart[product_id]['qty'] <= 0:
                del cart[product_id]
        elif action == 'remove':
            del cart[product_id]

    request.session['cart'] = cart
    return JsonResponse({'status': 'ok'})


# ========================
# ADMIN DASHBOARD AUTH
# ========================
def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard_home')

    error = False
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('dashboard_home')
        error = True

    return render(request, 'dashboard/login.html', {'error': error})


def admin_logout(request):
    logout(request)
    return redirect('home')


# ========================
# ADMIN DASHBOARD VIEWS
# ========================
@login_required
@user_passes_test(is_admin)
def dashboard_home(request):
    today = timezone.now().date()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    revenue = Order.objects.exclude(status='cancelled').aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0.000')

    today_visitors = VisitorLog.objects.filter(visit_date=today).values('session_key').distinct().count()
    total_visitors = VisitorLog.objects.values('session_key', 'visit_date').distinct().count()

    recent_orders = Order.objects.all()[:6]
    recent_visitors = VisitorLog.objects.all()[:8]

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'revenue': revenue,
        'today_visitors': today_visitors,
        'total_visitors': total_visitors,
        'recent_orders': recent_orders,
        'recent_visitors': recent_visitors,
    }
    return render(request, 'dashboard/index.html', context)


# --- Products CRUD ---
@login_required
@user_passes_test(is_admin)
def dashboard_products(request):
    products = Product.objects.select_related('category').all()
    form = ProductForm()
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Article ajouté avec succès / تمت إضافة المنتج بنجاح")
            return redirect('dashboard_products')
    return render(request, 'dashboard/products.html', {'products': products, 'form': form})


@login_required
@user_passes_test(is_admin)
def dashboard_product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Article modifié / تم تعديل المنتج")
            return redirect('dashboard_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'dashboard/edit_item.html', {
        'form': form,
        'title_fr': f"Modifier : {product.name_fr}",
        'title_ar': f"تعديل : {product.name_ar}",
        'back_url': 'dashboard_products',
    })


@login_required
@user_passes_test(is_admin)
@require_POST
def dashboard_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, "Article supprimé / تم حذف المنتج")
    return redirect('dashboard_products')


# --- Categories CRUD ---
@login_required
@user_passes_test(is_admin)
def dashboard_categories(request):
    categories = Category.objects.annotate(product_count=Count('products'))
    form = CategoryForm()
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie ajoutée / تمت إضافة الصنف")
            return redirect('dashboard_categories')
    return render(request, 'dashboard/categories.html', {'categories': categories, 'form': form})


@login_required
@user_passes_test(is_admin)
def dashboard_category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie modifiée / تم تعديل الصنف")
            return redirect('dashboard_categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'dashboard/edit_item.html', {
        'form': form,
        'title_fr': f"Modifier Catégorie : {category.name_fr}",
        'title_ar': f"تعديل الصنف : {category.name_ar}",
        'back_url': 'dashboard_categories',
    })


@login_required
@user_passes_test(is_admin)
@require_POST
def dashboard_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, "Catégorie supprimée / تم حذف الصنف")
    return redirect('dashboard_categories')


# --- Banners / Ads CRUD ---
@login_required
@user_passes_test(is_admin)
def dashboard_banners(request):
    banners = BannerAd.objects.all()
    form = BannerAdForm()
    if request.method == 'POST':
        form = BannerAdForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Publicité ajoutée / تمت إضافة الإشهار")
            return redirect('dashboard_banners')
    return render(request, 'dashboard/banners.html', {'banners': banners, 'form': form})


@login_required
@user_passes_test(is_admin)
def dashboard_banner_edit(request, pk):
    banner = get_object_or_404(BannerAd, pk=pk)
    if request.method == 'POST':
        form = BannerAdForm(request.POST, request.FILES, instance=banner)
        if form.is_valid():
            form.save()
            messages.success(request, "Publicité modifiée / تم تعديل الإشهار")
            return redirect('dashboard_banners')
    else:
        form = BannerAdForm(instance=banner)
    return render(request, 'dashboard/edit_item.html', {
        'form': form,
        'title_fr': f"Modifier Publicité : {banner.title_fr}",
        'title_ar': f"تعديل الإشهار : {banner.title_ar}",
        'back_url': 'dashboard_banners',
    })


@login_required
@user_passes_test(is_admin)
@require_POST
def dashboard_banner_delete(request, pk):
    banner = get_object_or_404(BannerAd, pk=pk)
    banner.delete()
    messages.success(request, "Publicité supprimée / تم حذف الإشهار")
    return redirect('dashboard_banners')


# --- Orders Management ---
@login_required
@user_passes_test(is_admin)
def dashboard_orders(request):
    orders = Order.objects.prefetch_related('items').all()
    return render(request, 'dashboard/orders.html', {'orders': orders})


@login_required
@user_passes_test(is_admin)
@require_POST
def dashboard_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, "Statut de commande mis à jour / تم تحديث حالة الطلب")
    return redirect('dashboard_orders')


@login_required
@user_passes_test(is_admin)
@require_POST
def dashboard_order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    order.delete()
    messages.success(request, "Commande supprimée / تم حذف الطلب")
    return redirect('dashboard_orders')


# --- Visitors Analytics ---
@login_required
@user_passes_test(is_admin)
def dashboard_visitors(request):
    logs = VisitorLog.objects.all()[:100]
    daily_stats = (
        VisitorLog.objects.values('visit_date')
        .annotate(unique_visitors=Count('session_key', distinct=True), page_views=Count('id'))
        .order_by('-visit_date')[:14]
    )
    return render(request, 'dashboard/visitors.html', {
        'logs': logs,
        'daily_stats': daily_stats,
    })

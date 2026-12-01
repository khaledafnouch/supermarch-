function showToast(text) {
    const toast = document.getElementById('toast-msg');
    if (!toast) return;
    toast.textContent = text;
    toast.style.display = 'block';
    setTimeout(() => {
        toast.style.display = 'none';
    }, 2500);
}

function addToCart(productId) {
    fetch('/cart/add/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        body: JSON.stringify({ product_id: productId, qty: 1 })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'ok') {
            const badge = document.getElementById('cart-badge');
            if (badge) badge.textContent = data.cart_count;
            showToast(LANG === 'ar' ? '✅ تمت إضافة المنتج إلى السلة' : '✅ Article ajouté au panier');
        }
    });
}

function updateCart(productId, action) {
    fetch('/cart/update/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        body: JSON.stringify({ product_id: productId, action: action })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'ok') {
            location.reload();
        }
    });
}

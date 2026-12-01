from django.db import models
from django.utils import timezone


class Category(models.Model):
    name_fr = models.CharField("Nom (FR)", max_length=120)
    name_ar = models.CharField("الاسم (AR)", max_length=120)
    slug = models.SlugField(unique=True)
    icon = models.CharField("Icône / Emoji", max_length=20, default="🛒")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

    def __str__(self):
        return f"{self.name_fr} / {self.name_ar}"


class Product(models.Model):
    UNIT_CHOICES = [
        ('kg', 'Kg / كغ'),
        ('piece', 'Pièce / قطعة'),
        ('litre', 'Litre / لتر'),
        ('pack', 'Pack / علبة'),
    ]
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name_fr = models.CharField("Nom (FR)", max_length=200)
    name_ar = models.CharField("الاسم (AR)", max_length=200)
    description_fr = models.TextField("Description (FR)", blank=True)
    description_ar = models.TextField("الوصف (AR)", blank=True)
    price = models.DecimalField("Prix", max_digits=10, decimal_places=3)
    promo_price = models.DecimalField("Prix Promo", max_digits=10, decimal_places=3, null=True, blank=True)
    unit = models.CharField("Unité", max_length=20, choices=UNIT_CHOICES, default='piece')
    stock = models.PositiveIntegerField("Stock", default=50)
    image = models.ImageField("Image", upload_to='products/', blank=True, null=True)
    is_promo = models.BooleanField("En promotion (العروض)", default=False)
    is_new = models.BooleanField("Nouvel arrivage (سلعة جديدة)", default=False)
    is_active = models.BooleanField("Actif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name_fr

    @property
    def current_price(self):
        if self.is_promo and self.promo_price:
            return self.promo_price
        return self.price

    @property
    def discount_percent(self):
        if self.is_promo and self.promo_price and self.price > 0:
            return int(round((1 - (self.promo_price / self.price)) * 100))
        return 0


class BannerAd(models.Model):
    BADGE_CHOICES = [
        ('new', 'Nouveau / جديد'),
        ('promo', 'Offre Spéciale / عرض خاص'),
        ('ad', 'Publicité / إشهار'),
    ]
    title_fr = models.CharField("Titre (FR)", max_length=200)
    title_ar = models.CharField("العنوان (AR)", max_length=200)
    subtitle_fr = models.CharField("Sous-titre (FR)", max_length=300, blank=True)
    subtitle_ar = models.CharField("العنوان الفرعي (AR)", max_length=300, blank=True)
    badge_type = models.CharField(max_length=20, choices=BADGE_CHOICES, default='new')
    image = models.ImageField("Bannière Image", upload_to='banners/', blank=True, null=True)
    link_category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    bg_color = models.CharField("Couleur de fond (Hex)", max_length=20, default="#16a34a")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-id']

    def __str__(self):
        return self.title_fr


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente / قيد الانتظار'),
        ('confirmed', 'Confirmée / مؤكدة'),
        ('delivering', 'En livraison / قيد التوصيل'),
        ('delivered', 'Livrée / تم التوصيل'),
        ('cancelled', 'Annulée / ملغاة'),
    ]
    customer_name = models.CharField("Nom complet", max_length=150)
    phone = models.CharField("Téléphone", max_length=30)
    address = models.TextField("Adresse de livraison")
    notes = models.TextField("Notes", blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Commande #{self.id} - {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=3)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class VisitorLog(models.Model):
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    session_key = models.CharField(max_length=100, db_index=True)
    path = models.CharField(max_length=255)
    user_agent = models.CharField(max_length=300, blank=True)
    visit_date = models.DateField(default=timezone.now, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

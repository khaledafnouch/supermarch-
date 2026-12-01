from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from shop.models import Category, Product, BannerAd


class Command(BaseCommand):
    help = "Remplit la base de données avec des catégories, articles et publicités de supermarché"

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@supermarket.com', 'admin123')
            self.stdout.write(self.style.SUCCESS("Admin créé : user=admin | pass=admin123"))

        cats_data = [
            ("Produits Alimentaires", "مواد غذائية", "produits-alimentaires", "🥫", 1),
            ("Fruits & Légumes", "خضر وغلال", "fruits-legumes", "🥦", 2),
            ("Produits de Nettoyage", "مواد تنظيف", "produits-nettoyage", "🧴", 3),
            ("Épices & Condiments", "توابل وبهارات", "epices-condiments", "🌶️", 4),
            ("Boissons & Jus", "مشروبات وعصائر", "boissons-jus", "🧃", 5),
            ("Boulangerie & Pâtisserie", "مخبوزات وحلويات", "boulangerie", "🥖", 6),
        ]

        cat_objs = {}
        for fr, ar, slug, icon, order in cats_data:
            obj, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={'name_fr': fr, 'name_ar': ar, 'icon': icon, 'order': order}
            )
            cat_objs[slug] = obj

        products_data = [
            ("produits-alimentaires", "Huile d'Olive Extra Vierge 1L", "زيت زيتون بكر ممتاز 1 لتر", "Huile d'olive pure pressée à froid", "زيت زيتون طبيعي معصور على البارد", "18.500", "15.900", "litre", True, True),
            ("produits-alimentaires", "Couscous Fin 1kg", "كسكسي رقيق 1 كغ", "Semoule de blé dur de haute qualité", "سميد قمح صلب عالي الجودة", "2.400", None, "kg", False, False),
            ("fruits-legumes", "Tomates Fraîches Bio", "طماطم طازجة بيو", "Récolte locale du jour", "محصول اليوم طازج", "2.800", "1.950", "kg", True, False),
            ("fruits-legumes", "Pommes Rouges", "تفاح أحمر", "Pommes croquantes et sucrées", "تفاح مقرمش وحلو", "5.500", None, "kg", False, True),
            ("produits-nettoyage", "Lessive Liquide 3L", "سائل غسيل الملابس 3 لتر", "Efficace dès 30°C parfum lavande", "فعال برائحة الخزامى", "22.000", "17.500", "litre", True, False),
            ("produits-nettoyage", "Liquide Vaisselle Citron 1L", "سائل غسيل الأواني بالليمون", "Dégraissant puissant doux pour les mains", "مزيل دهون قوي وناعم على اليدين", "4.200", None, "litre", False, True),
            ("epices-condiments", "Curcuma Moulu Pur 250g", "كركم مرحي صافي 250 غ", "Épice naturelle fraîchement moulue", "توابل طبيعية مرحية طازجة", "6.500", "5.200", "pack", True, False),
            ("epices-condiments", "Paprika Doux 250g", "فلفل زينة حلو 250 غ", "Arôme riche et couleur intense", "نكهة غنية ولون طبيعي", "5.800", None, "pack", False, True),
        ]

        for slug, n_fr, n_ar, d_fr, d_ar, price, promo, unit, is_promo, is_new in products_data:
            Product.objects.get_or_create(
                name_fr=n_fr,
                defaults={
                    'category': cat_objs[slug],
                    'name_ar': n_ar,
                    'description_fr': d_fr,
                    'description_ar': d_ar,
                    'price': price,
                    'promo_price': promo,
                    'unit': unit,
                    'is_promo': is_promo,
                    'is_new': is_new,
                }
            )

        BannerAd.objects.get_or_create(
            title_fr="Grandes Promotions de la Semaine !",
            defaults={
                'title_ar': "تخفيضات كبرى طيلة هذا الأسبوع!",
                'subtitle_fr': "Jusqu'à -30% sur les produits alimentaires et de nettoyage",
                'subtitle_ar': "تخفيضات تصل إلى 30% على المواد الغذائية ومواد التنظيف",
                'badge_type': 'promo',
                'bg_color': '#15803d',
                'order': 1,
            }
        )
        BannerAd.objects.get_or_create(
            title_fr="Nouveaux Arrivages : Épices & Fruits Frais",
            defaults={
                'title_ar': "وصل حديثاً: توابل طازجة وخضر وغلال الموسم",
                'subtitle_fr': "Découvrez notre sélection fraîcheur livrée chez vous",
                'subtitle_ar': "اكتشفوا تشكيلتنا الطازجة مع التوصيل إلى باب المنزل",
                'badge_type': 'new',
                'bg_color': '#ea580c',
                'order': 2,
            }
        )
        self.stdout.write(self.style.SUCCESS("Données initiales du supermarché générées avec succès !"))

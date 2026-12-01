# Boutique SuperMarché (Django - FR / AR)

## طريقة التشغيل (Installation & Lancement)

1. فك الضغط عن الملف والدخول إلى المجلد:
```bash
cd supermarket_store
```

2. تثبيت المتطلبات:
```bash
pip install -r requirements.txt
```

3. إنشاء قاعدة البيانات وتعبئة البيانات التجريبية وحساب الأدمن:
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_supermarket
```

4. تشغيل السيرفر:
```bash
python manage.py runserver
```

## بيانات الدخول للوحة التحكم (Admin Dashboard)
- الرابط: `http://127.0.0.1:8000/dashboard/`
- اسم المستخدم: `admin`
- كلمة المرور: `admin123`
# supermarch-

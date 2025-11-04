# 🚀 راه‌اندازی سریع Dandesk

## 📋 مراحل راه‌اندازی

### 1. نصب وابستگی‌ها
```bash
cd backend
pip install -r requirements.txt
```

### 2. اجرای migrations
```bash
cd backend
python manage.py migrate
```

### 3. ایجاد superuser (اختیاری)
```bash
cd backend
python manage.py createsuperuser
```

### 4. اجرای سرور
```bash
# روش 1: استفاده از فایل batch
run_backend.bat

# روش 2: دستی
cd backend
python manage.py runserver
```

### 5. دسترسی به سیستم
- **صفحه اصلی:** http://127.0.0.1:8000/
- **پنل ادمین:** http://127.0.0.1:8000/admin/

## 🔧 حل مشکلات رایج

### خطای "no such table"
```bash
cd backend
python manage.py migrate
```

### خطای "manage.py not found"
```bash
# اطمینان حاصل کنید که در پوشه backend هستید
cd backend
python manage.py runserver
```

### خطای templates not found
- اطمینان حاصل کنید که پوشه `frontend/templates/` وجود دارد
- تنظیمات در `backend/dandosk/settings.py` درست است

## 📁 ساختار پروژه

```
dandesk_web_phyton/
├── backend/          # فایل‌های Django
├── frontend/         # فایل‌های HTML/CSS/JS
├── docs/            # مستندات
└── run_backend.bat  # اجرای سرور
```

## ✅ تست عملکرد

1. سرور را اجرا کنید
2. به http://127.0.0.1:8000/ بروید
3. صفحه dashboard باید نمایش داده شود
4. منوها و لینک‌ها باید کار کنند

## 🆘 پشتیبانی

در صورت بروز مشکل:
1. لاگ‌های سرور را بررسی کنید
2. فایل‌های تنظیمات را چک کنید
3. ساختار پوشه‌ها را بررسی کنید






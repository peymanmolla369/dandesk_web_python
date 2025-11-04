# Dandesk - سیستم مدیریت مالیاتی

## 📁 ساختار پروژه

```
dandesk_web_phyton/
├── backend/                 # فایل‌های بک‌اند (Django)
│   ├── core/               # Django app اصلی
│   ├── dandosk/            # تنظیمات Django
│   ├── manage.py           # مدیریت Django
│   ├── db.sqlite3          # پایگاه داده
│   ├── requirements.txt    # وابستگی‌های Python
│   └── run_server.bat      # اجرای سرور
├── frontend/               # فایل‌های فرانت‌اند
│   ├── static/            # فایل‌های استاتیک (CSS, JS, Images)
│   └── templates/         # قالب‌های HTML
└── docs/                  # مستندات پروژه
    ├── README.md
    ├── QUICKSTART.md
    └── ...
```

## 🚀 راه‌اندازی سریع

### 1. نصب وابستگی‌ها
```bash
cd backend
pip install -r requirements.txt
```

### 2. اجرای سرور
```bash
# روش 1: استفاده از فایل batch
run_backend.bat

# روش 2: دستی
cd backend
python manage.py runserver
```

### 3. دسترسی به سیستم
- آدرس: http://127.0.0.1:8000/
- پنل ادمین: http://127.0.0.1:8000/admin/

## 📋 ویژگی‌ها

- ✅ مدیریت مودیان مالیاتی
- ✅ اظهارنامه عملکرد
- ✅ اظهارنامه ارزش افزوده
- ✅ ثبت خدمات
- ✅ مدیریت حساب‌های بانکی
- ✅ سیستم پرداخت
- ✅ گزارش‌گیری
- ✅ تقویم شمسی
- ✅ طراحی ریسپانسیو

## 🛠️ توسعه

### Backend (Django)
- فایل‌های Python در پوشه `backend/`
- مدل‌ها: `backend/core/models.py`
- ویوها: `backend/core/views.py`
- فرم‌ها: `backend/core/forms.py`

### Frontend (Templates)
- قالب‌های HTML در پوشه `frontend/templates/`
- فایل‌های استاتیک در پوشه `frontend/static/`
- استفاده از Tailwind CSS

## 📚 مستندات

برای اطلاعات بیشتر به پوشه `docs/` مراجعه کنید.

## 🔧 تنظیمات

- تنظیمات Django: `backend/dandosk/settings.py`
- URL ها: `backend/dandosk/urls.py`
- URL های app: `backend/core/urls.py`






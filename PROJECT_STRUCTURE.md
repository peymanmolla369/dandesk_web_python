# 📁 ساختار پروژه Dandesk

## 🎯 نمای کلی

پروژه Dandesk یک سیستم مدیریت مالیاتی است که با Django 5.2.7 ساخته شده و به صورت کامل به فارسی است.

## 📂 ساختار پوشه‌ها

```
dandesk_web_phyton/
│
├── backend/                          # بک‌اند Django
│   ├── core/                         # اپلیکیشن اصلی
│   │   ├── migrations/              # فایل‌های migration
│   │   ├── templatetags/            # تگ‌های سفارشی (تقویم شمسی، فیلترها)
│   │   ├── __init__.py
│   │   ├── admin.py                 # پنل ادمین
│   │   ├── api_views.py             # API views
│   │   ├── apps.py                  # تنظیمات app
│   │   ├── forms.py                 # فرم‌های Django
│   │   ├── models.py                # مدل‌های دیتابیس
│   │   ├── urls.py                  # URL های app
│   │   └── views.py                 # view های اصلی
│   │
│   ├── dandosk/                     # تنظیمات پروژه
│   │   ├── __init__.py
│   │   ├── asgi.py                  # تنظیمات ASGI
│   │   ├── settings.py              # تنظیمات اصلی
│   │   ├── urls.py                  # URL های اصلی
│   │   └── wsgi.py                  # تنظیمات WSGI
│   │
│   ├── db.sqlite3                   # پایگاه داده SQLite
│   ├── manage.py                    # مدیریت Django
│   ├── requirements.txt             # وابستگی‌های Python
│   └── run_server.bat              # اجرای سرور
│
├── frontend/                        # فرانت‌اند
│   ├── static/                      # فایل‌های استاتیک
│   │   ├── css/                    # فایل‌های CSS
│   │   ├── js/                     # فایل‌های JavaScript
│   │   └── images/                 # تصاویر
│   │
│   └── templates/                   # قالب‌های HTML
│       ├── base.html               # قالب پایه
│       └── core/                   # قالب‌های app
│           ├── dashboard.html
│           ├── taxpayer_list.html
│           ├── taxpayer_form.html
│           ├── performance_declaration_list.html
│           ├── performance_declaration_form.html
│           ├── vat_declaration_list.html
│           ├── vat_declaration_form.html
│           ├── service_registration_list.html
│           ├── service_registration_form.html
│           ├── bank_account_list.html
│           ├── bank_account_form.html
│           └── ...
│
├── docs/                           # مستندات
│   ├── PROJECT_SUMMARY.md         # خلاصه پروژه
│   ├── QUICKSTART.md              # راهنمای سریع
│   ├── README.md                  # راهنمای اصلی
│   ├── START_HERE.md              # شروع کار
│   └── URLS_REFERENCE.md          # مرجع URL ها
│
├── README.md                      # راهنمای پروژه
├── QUICKSTART.md                  # راهنمای سریع
├── PROJECT_STRUCTURE.md           # این فایل
├── run_backend.bat               # اجرای سرور (ساده)
└── start_project.bat             # راه‌اندازی کامل پروژه

```

## 🔧 فایل‌های مهم

### Backend

- **`backend/dandosk/settings.py`**: تنظیمات اصلی پروژه
- **`backend/core/models.py`**: مدل‌های دیتابیس (Taxpayer, PerformanceDeclaration, VATDeclaration, etc.)
- **`backend/core/views.py`**: لاجیک اصلی برنامه
- **`backend/core/forms.py`**: فرم‌های Django
- **`backend/core/urls.py`**: مسیریابی URL ها

### Frontend

- **`frontend/templates/base.html`**: قالب پایه با منوی سایدبار
- **`frontend/templates/core/`**: تمام صفحات HTML
- **`frontend/static/`**: فایل‌های CSS, JS, Images

### مستندات

- **`docs/`**: تمام مستندات پروژه
- **`README.md`**: راهنمای کامل
- **`QUICKSTART.md`**: راهنمای سریع

## 🚀 نحوه اجرا

```bash
# روش 1: راه‌اندازی کامل
start_project.bat

# روش 2: اجرای ساده
run_backend.bat

# روش 3: دستی
cd backend
python manage.py runserver
```

## 📊 مدل‌های دیتابیس

1. **Taxpayer**: مودیان مالیاتی
2. **PerformanceDeclaration**: اظهارنامه عملکرد
3. **PerformancePayment**: پرداخت‌های اظهارنامه عملکرد
4. **VATDeclaration**: اظهارنامه ارزش افزوده
5. **VATPayment**: پرداخت‌های ارزش افزوده
6. **ServiceRegistration**: ثبت خدمات
7. **ServicePayment**: پرداخت‌های خدمات
8. **BankAccount**: حساب‌های بانکی
9. **BaseInfo**: اطلاعات پایه خدمات
10. **CostBaseInfo**: اطلاعات پایه هزینه‌ها
11. **CostRegistration**: ثبت هزینه‌ها
12. **CostPayment**: پرداخت‌های هزینه

## 🎨 ویژگی‌های Frontend

- **Tailwind CSS**: برای استایل‌دهی
- **Dark Mode**: حالت تاریک/روشن
- **Responsive Design**: طراحی ریسپانسیو
- **Persian Calendar**: تقویم شمسی
- **Animations**: انیمیشن‌ها و افکت‌ها
- **Chart.js**: نمودارها و گزارش‌ها

## 🔐 امنیت

- استفاده از Django's built-in security features
- CSRF protection
- Password hashing
- Session management

## 📱 صفحات اصلی

1. Dashboard - داشبورد
2. Taxpayer Management - مدیریت مودیان
3. Performance Declarations - اظهارنامه‌های عملکرد
4. VAT Declarations - اظهارنامه‌های ارزش افزوده
5. Service Registration - ثبت خدمات
6. Bank Accounts - حساب‌های بانکی
7. Cost Management - مدیریت هزینه‌ها
8. Reports - گزارش‌گیری

## 🆘 پشتیبانی

در صورت بروز مشکل:
1. فایل‌های راهنما در پوشه `docs/` را مطالعه کنید
2. لاگ‌های سرور را بررسی کنید
3. ساختار پوشه‌ها را با این فایل مقایسه کنید






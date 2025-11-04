# 🔗 راهنمای URL های سیستم دندسک

## 📍 آدرس‌های اصلی

### داشبورد
```
http://127.0.0.1:8000/
```

### پنل مدیریت Django
```
http://127.0.0.1:8000/admin/
```

---

## 👥 مودیان مالیاتی (Taxpayers)

### لیست مودیان
```
http://127.0.0.1:8000/taxpayers/
```

### جزئیات مودی (id = شناسه مودی)
```
http://127.0.0.1:8000/taxpayers/{id}/
```

### افزودن مودی جدید
```
http://127.0.0.1:8000/taxpayers/create/
```

### ویرایش مودی
```
http://127.0.0.1:8000/taxpayers/{id}/update/
```

### حذف مودی
```
http://127.0.0.1:8000/taxpayers/{id}/delete/
```

### جستجو در مودیان
```
http://127.0.0.1:8000/taxpayers/?search=نام_یا_شناسه
```

---

## 📋 اظهارنامه‌های عملکرد (Performance Declarations)

### لیست اظهارنامه‌ها
```
http://127.0.0.1:8000/performance-declarations/
```

### افزودن اظهارنامه
```
http://127.0.0.1:8000/performance-declarations/create/
```

### فیلتر بر اساس وضعیت
```
http://127.0.0.1:8000/performance-declarations/?status=draft
http://127.0.0.1:8000/performance-declarations/?status=submitted
http://127.0.0.1:8000/performance-declarations/?status=accepted
http://127.0.0.1:8000/performance-declarations/?status=rejected
```

---

## 📑 اظهارنامه‌های ارزش افزوده (VAT Declarations)

### لیست اظهارنامه‌ها
```
http://127.0.0.1:8000/vat-declarations/
```

### افزودن اظهارنامه
```
http://127.0.0.1:8000/vat-declarations/create/
```

### فیلتر بر اساس وضعیت
```
http://127.0.0.1:8000/vat-declarations/?status=draft
http://127.0.0.1:8000/vat-declarations/?status=submitted
http://127.0.0.1:8000/vat-declarations/?status=accepted
http://127.0.0.1:8000/vat-declarations/?status=rejected
```

---

## ⚖️ اعتراضات (Objections)

### لیست اعتراضات
```
http://127.0.0.1:8000/objections/
```

### افزودن اعتراض
```
http://127.0.0.1:8000/objections/create/
```

### فیلتر بر اساس وضعیت
```
http://127.0.0.1:8000/objections/?status=pending
http://127.0.0.1:8000/objections/?status=reviewing
http://127.0.0.1:8000/objections/?status=accepted
http://127.0.0.1:8000/objections/?status=rejected
```

---

## 📅 نوبت‌دهی (Appointments)

### لیست نوبت‌ها
```
http://127.0.0.1:8000/appointments/
```

### افزودن نوبت
```
http://127.0.0.1:8000/appointments/create/
```

### فیلتر بر اساس وضعیت
```
http://127.0.0.1:8000/appointments/?status=scheduled
http://127.0.0.1:8000/appointments/?status=completed
http://127.0.0.1:8000/appointments/?status=cancelled
```

---

## 💾 اطلاعات پایه (Base Info)

### لیست اطلاعات پایه
```
http://127.0.0.1:8000/baseinfo/
```

### افزودن اطلاعات پایه
```
http://127.0.0.1:8000/baseinfo/create/
```

---

## 🌐 ثبت خدمات (Service Registration)

### لیست خدمات
```
http://127.0.0.1:8000/services/
```

### افزودن خدمت
```
http://127.0.0.1:8000/services/create/
```

### فیلتر خدمات فعال
```
http://127.0.0.1:8000/services/?active=true
http://127.0.0.1:8000/services/?active=false
```

---

## 📊 گزارشات (Reports)

### گزارش اظهارنامه‌های عملکرد
```
http://127.0.0.1:8000/reports/performance/
```

### گزارش اظهارنامه‌های ارزش افزوده
```
http://127.0.0.1:8000/reports/vat/
```

---

## ⚙️ تنظیمات (Settings)

### صفحه تنظیمات
```
http://127.0.0.1:8000/settings/
```

---

## 📝 نام‌های URL برای استفاده در کد

در templates و views می‌توانید از این نام‌ها استفاده کنید:

```python
# Dashboard
{% url 'dashboard' %}

# Taxpayers
{% url 'taxpayer_list' %}
{% url 'taxpayer_detail' pk=1 %}
{% url 'taxpayer_create' %}
{% url 'taxpayer_update' pk=1 %}
{% url 'taxpayer_delete' pk=1 %}

# Performance Declarations
{% url 'performance_declaration_list' %}
{% url 'performance_declaration_create' %}

# VAT Declarations
{% url 'vat_declaration_list' %}
{% url 'vat_declaration_create' %}

# Objections
{% url 'objection_list' %}
{% url 'objection_create' %}

# Appointments
{% url 'appointment_list' %}
{% url 'appointment_create' %}

# Base Info
{% url 'baseinfo_list' %}
{% url 'baseinfo_create' %}

# Services
{% url 'service_registration_list' %}
{% url 'service_registration_create' %}

# Reports
{% url 'report_performance' %}
{% url 'report_vat' %}

# Settings
{% url 'settings' %}
```

---

## 🔧 پنل مدیریت - بخش‌ها

پس از ورود به پنل ادمین (`/admin/`):

### مدیریت مودیان
```
http://127.0.0.1:8000/admin/core/taxpayer/
```

### مدیریت اظهارنامه‌های عملکرد
```
http://127.0.0.1:8000/admin/core/performancedeclaration/
```

### مدیریت اظهارنامه‌های ارزش افزوده
```
http://127.0.0.1:8000/admin/core/vatdeclaration/
```

### مدیریت اعتراضات
```
http://127.0.0.1:8000/admin/core/objection/
```

### مدیریت نوبت‌دهی
```
http://127.0.0.1:8000/admin/core/declarationappointment/
```

### مدیریت اطلاعات پایه
```
http://127.0.0.1:8000/admin/core/baseinfo/
```

### مدیریت خدمات
```
http://127.0.0.1:8000/admin/core/serviceregistration/
```

### مدیریت کاربران
```
http://127.0.0.1:8000/admin/auth/user/
```

---

## 💡 نکات مهم

### پورت پیش‌فرض
پورت پیش‌فرض `8000` است. برای تغییر پورت:
```bash
python manage.py runserver 8080
```

### دسترسی از شبکه محلی
برای دسترسی از دستگاه‌های دیگر در شبکه:
```bash
python manage.py runserver 0.0.0.0:8000
```

سپس از IP کامپیوتر استفاده کنید:
```
http://192.168.1.x:8000/
```

---

## 🐝 دندسک (زنبور زرد)
سیستم مدیریت مالیات و خدمات اینترنتی


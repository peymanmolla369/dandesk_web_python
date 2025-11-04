# 🚀 نحوه اجرای پروژه Dandesk

## ⚠️ نکته مهم

فایل `manage.py` در پوشه `backend/` قرار دارد، نه در root پروژه!

## 📝 روش‌های اجرا

### روش 1: استفاده از فایل batch (توصیه می‌شود)
```batch
# کلیک روی فایل یا در terminal:
run.bat
```

### روش 2: دستی
```batch
cd backend
python manage.py runserver
```

### روش 3: از root
```batch
python backend/manage.py runserver
```

## ❌ خطای رایج

اگر این خطا را دریافت می‌کنید:
```
can't open file 'E:\\...\\manage.py': [Errno 2] No such file or directory
```

**علت:** شما در پوشه اشتباه هستید!

**راه‌حل:**
```batch
cd backend
python manage.py runserver
```

## 🌐 دسترسی به سیستم

بعد از اجرای موفق سرور:
- **صفحه اصلی:** http://127.0.0.1:8000/
- **پنل ادمین:** http://127.0.0.1:8000/admin/

## 📁 ساختار پروژه

```
dandesk_web_phyton/          # شما اینجا هستید ❌
├── backend/                 # manage.py اینجاست ✅
│   ├── manage.py           
│   └── ...
├── frontend/
├── docs/
└── run.bat                  # از این استفاده کنید ✅
```

## 🔧 نصب وابستگی‌ها

اگر اولین بار است:
```batch
cd backend
pip install -r requirements.txt
python manage.py migrate
```

## 🆘 پشتیبانی

- مستندات کامل در پوشه `docs/`
- راهنمای سریع: `QUICKSTART.md`
- ساختار پروژه: `PROJECT_STRUCTURE.md`






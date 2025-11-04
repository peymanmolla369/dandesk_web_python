# راهنمای رفع مشکل HTTPS در Development

## مشکل
خطای زیر رخ می‌دهد:
```
ERROR: You're accessing the development server over HTTPS, but it only supports HTTP.
```

## علت
سرور Django development server فقط از HTTP پشتیبانی می‌کند، نه HTTPS. اگر از `https://localhost:8000` استفاده کنید، این خطا رخ می‌دهد.

## راه‌حل

### 1. استفاده از HTTP به جای HTTPS
به جای `https://localhost:8000` از `http://localhost:8000` استفاده کنید:

✅ **صحیح:**
```
http://127.0.0.1:8000
http://localhost:8000
```

❌ **اشتباه:**
```
https://127.0.0.1:8000
https://localhost:8000
```

### 2. پاک کردن Cache مرورگر
اگر مرورگر به صورت خودکار HTTPS را امتحان می‌کند:

1. Cache مرورگر را پاک کنید
2. یا از حالت Incognito/Private استفاده کنید
3. یا URL را به صورت دستی تایپ کنید: `http://127.0.0.1:8000`

### 3. بررسی تنظیمات DEBUG
اطمینان حاصل کنید که DEBUG=True است (برای development):

```bash
# در PowerShell
$env:DJANGO_DEBUG="True"

# سپس سرور را اجرا کنید
python manage.py runserver
```

### 4. راه‌اندازی مجدد سرور
اگر سرور در حال اجرا است:

1. آن را متوقف کنید (Ctrl+C)
2. دوباره اجرا کنید:
```bash
python manage.py runserver
```

### 5. استفاده از پورت دیگر (اختیاری)
اگر مشکل ادامه دارد:

```bash
python manage.py runserver 8001
```

سپس از `http://localhost:8001` استفاده کنید.

## نکته مهم
- ✅ در **Development**: از HTTP استفاده کنید (`http://`)
- ✅ در **Production**: از HTTPS استفاده کنید (`https://`) - تنظیمات خودکار فعال می‌شود

## تنظیمات امنیتی
تنظیمات امنیتی که اعمال شده‌اند:
- در Development: تنظیمات کمتر محدودکننده
- در Production: تنظیمات امنیتی کامل با HTTPS

اطمینان حاصل کنید که در Development از HTTP استفاده می‌کنید!


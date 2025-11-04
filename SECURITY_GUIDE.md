# راهنمای امنیتی سیستم دندسک

این سند شامل راهنمای امنیتی و تنظیمات امنیتی اعمال شده در سیستم است.

## 🔒 پروتکل‌های امنیتی اعمال شده

### 1. **تنظیمات SECRET_KEY و DEBUG**
- ✅ SECRET_KEY اکنون از متغیر محیطی `DJANGO_SECRET_KEY` خوانده می‌شود
- ✅ DEBUG فقط در محیط development فعال است
- ✅ در production، DEBUG به صورت خودکار False می‌شود

**برای استفاده:**
```bash
# در Linux/Mac
export DJANGO_SECRET_KEY="your-secret-key-here"
export DJANGO_DEBUG="False"

# در Windows PowerShell
$env:DJANGO_SECRET_KEY="your-secret-key-here"
$env:DJANGO_DEBUG="False"
```

**تولید SECRET_KEY جدید:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 2. **ALLOWED_HOSTS**
- ✅ در production باید محدود به دامنه‌های واقعی شود
- ✅ از طریق متغیر محیطی `ALLOWED_HOSTS` تنظیم می‌شود

```bash
export ALLOWED_HOSTS="example.com,www.example.com"
```

### 3. **HTTPS و Security Headers**
- ✅ در production به صورت خودکار HTTPS فعال می‌شود
- ✅ HSTS (HTTP Strict Transport Security) فعال است
- ✅ X-Frame-Options: DENY
- ✅ Content-Security-Policy
- ✅ X-Content-Type-Options: nosniff

### 4. **رمزنگاری داده‌های حساس**
- ✅ تمام رمزهای عبور (mytax, economic, vat) رمزنگاری می‌شوند
- ✅ اطلاعات بانکی حساس (PIN, CVV2, رمز دوم) رمزنگاری می‌شوند
- ✅ استفاده از Fernet (symmetric encryption) برای رمزنگاری

**کلید رمزنگاری:**
کلید به صورت خودکار در فایل `.encryption_key` تولید و ذخیره می‌شود. برای production، بهتر است از متغیر محیطی استفاده شود:

```bash
export ENCRYPTION_KEY="your-encryption-key-base64"
```

### 5. **حذف Plain Text Passwords**
- ✅ فیلد `plain_password` از UserProfile حذف شده
- ✅ رمزهای عبور کاربران دیگر به صورت plain text ذخیره نمی‌شوند

### 6. **CSRF Protection**
- ✅ تمام فرم‌ها از CSRF Protection استفاده می‌کنند
- ✅ API endpoints اکنون نیاز به احراز هویت دارند
- ✅ `@csrf_exempt` از API views حذف شده

### 7. **Rate Limiting**
- ✅ محدودیت 5 تلاش لاگین در 15 دقیقه
- ✅ محدودیت 100 درخواست API در ساعت
- ✅ جلوگیری از حملات Brute Force

### 8. **Session Security**
- ✅ Session timeout: 30 دقیقه
- ✅ HttpOnly cookies
- ✅ Secure cookies در production
- ✅ SameSite: Strict

### 9. **Password Validation**
- ✅ حداقل طول رمز عبور: 12 کاراکتر
- ✅ اعتبارسنجی قدرت رمز عبور فعال است

### 10. **Security Logging**
- ✅ تمام تلاش‌های لاگین لاگ می‌شوند
- ✅ درخواست‌های مشکوک شناسایی و لاگ می‌شوند
- ✅ لاگ‌های امنیتی در `backend/logs/security.log` ذخیره می‌شوند

## 🛡️ Middleware های امنیتی

### SecurityHeadersMiddleware
افزودن هدرهای امنیتی HTTP به تمام پاسخ‌ها

### RateLimitMiddleware
محدودسازی نرخ درخواست‌ها برای جلوگیری از حملات

### SecurityLoggingMiddleware
لاگ کردن رویدادهای امنیتی و درخواست‌های مشکوک

## 📝 دستورالعمل‌های استفاده

### برای Development:
```bash
export DJANGO_DEBUG="True"
export ALLOWED_HOSTS="*"
```

### برای Production:
```bash
export DJANGO_SECRET_KEY="your-production-secret-key"
export DJANGO_DEBUG="False"
export ALLOWED_HOSTS="yourdomain.com,www.yourdomain.com"
export CSRF_TRUSTED_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"
export ENCRYPTION_KEY="your-encryption-key"
```

### استفاده از رمزنگاری در کد:
```python
from core.security_utils import get_encryption_service

# رمزنگاری
encrypted = get_encryption_service().encrypt_string("plain_text_password")

# رمزگشایی
decrypted = get_encryption_service().decrypt_string(encrypted)
```

### استفاده در مدل‌ها:
```python
# ذخیره (رمزنگاری خودکار)
taxpayer.mytax_password_decrypted = "password123"
taxpayer.save()

# خواندن (رمزگشایی خودکار)
password = taxpayer.mytax_password_decrypted
```

## ⚠️ نکات مهم امنیتی

1. **هرگز SECRET_KEY را در Git commit نکنید**
   - از `.gitignore` استفاده کنید
   - از متغیرهای محیطی استفاده کنید

2. **فایل‌های حساس را در `.gitignore` قرار دهید:**
   ```
   .secret_key
   .encryption_key
   logs/
   *.log
   ```

3. **در production:**
   - از PostgreSQL یا MySQL به جای SQLite استفاده کنید
   - از reverse proxy (Nginx/Apache) استفاده کنید
   - SSL/TLS certificate نصب کنید
   - فایروال را پیکربندی کنید

4. **بکاپ‌گیری منظم:**
   - از پایگاه داده بکاپ بگیرید
   - کلیدهای رمزنگاری را در جای امن نگهداری کنید

5. **نظارت مستمر:**
   - لاگ‌های امنیتی را بررسی کنید
   - تلاش‌های مشکوک را پیگیری کنید

## 🔍 بررسی امنیتی

برای بررسی وضعیت امنیتی سیستم:

```bash
# اجرای بررسی Django security
python manage.py check --deploy

# بررسی تنظیمات امنیتی
python manage.py check
```

## 📚 منابع بیشتر

- [Django Security Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Django Security Best Practices](https://docs.djangoproject.com/en/stable/topics/security/)

## 📞 پشتیبانی

در صورت بروز مشکل یا سوال امنیتی، با تیم توسعه تماس بگیرید.


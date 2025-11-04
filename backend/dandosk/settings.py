"""
Django settings for dandosk project.
"""

from pathlib import Path
import os
from cryptography.fernet import Fernet
import secrets

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ===========================================
# SECURITY SETTINGS - امنیت
# ===========================================

# SECRET_KEY: استفاده از متغیر محیطی برای امنیت بیشتر
# برای تولید یک SECRET_KEY جدید: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    # اگر SECRET_KEY در محیط تعریف نشده، از فایل محلی بخوان یا تولید کن
    secret_file = BASE_DIR / '.secret_key'
    if secret_file.exists():
        with open(secret_file, 'r') as f:
            SECRET_KEY = f.read().strip()
    else:
        # در production حتماً باید از متغیر محیطی استفاده شود!
        import warnings
        warnings.warn(
            "SECRET_KEY در حال استفاده از مقدار پیش‌فرض است! این برای production امن نیست!",
            UserWarning
        )
        SECRET_KEY = 'django-insecure-bee-yellow-dandosk-tax-management-system-key-CHANGE-IN-PRODUCTION'

# DEBUG: فقط در محیط development فعال باشد
# برای development، پیش‌فرض True است
DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() in ('true', '1', 'yes')

# ALLOWED_HOSTS: در production باید محدود شود
if DEBUG:
    ALLOWED_HOSTS = ['*']  # فقط در development
else:
    # در production باید دامنه‌های واقعی را مشخص کنید
    allowed_hosts_str = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1')
    ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_str.split(',')]


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # اضافه کردن middleware برای امنیت بیشتر
    'core.middleware.SecurityHeadersMiddleware',
    'core.middleware.RateLimitMiddleware',
    'core.middleware.SecurityLoggingMiddleware',
]

ROOT_URLCONF = 'dandosk.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR.parent / 'frontend' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'dandosk.wsgi.application'


# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/4.2/topics/i18n/

LANGUAGE_CODE = 'fa-ir'

TIME_ZONE = 'Asia/Tehran'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/4.2/howto/static-files/

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR.parent / 'frontend' / 'static']

# Default primary key field type
# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ===========================================
# SECURITY HEADERS & SETTINGS
# ===========================================

# HTTPS Settings - در production باید HTTPS فعال باشد
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# CSRF Settings
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Strict'
# در development، SameSite را Lax می‌کنیم تا مشکلات رفع شود
if DEBUG:
    CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if os.environ.get('CSRF_TRUSTED_ORIGINS') else []

# Session Security
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Strict'
# در development، SameSite را Lax می‌کنیم
if DEBUG:
    SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_AGE = 1800  # 30 minutes
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# Password Security - تقویت اعتبارسنجی رمز عبور
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 12,  # افزایش حداقل طول رمز عبور
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# ===========================================
# ENCRYPTION SETTINGS برای داده‌های حساس
# ===========================================

# کلید رمزنگاری برای داده‌های حساس (رمزهای عبور mytax، اقتصادی و...)
# در production باید از متغیر محیطی استفاده شود
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
if not ENCRYPTION_KEY:
    encryption_key_file = BASE_DIR / '.encryption_key'
    if encryption_key_file.exists():
        with open(encryption_key_file, 'rb') as f:
            ENCRYPTION_KEY = f.read()
    else:
        # تولید کلید جدید و ذخیره آن
        key = Fernet.generate_key()
        with open(encryption_key_file, 'wb') as f:
            f.write(key)
        ENCRYPTION_KEY = key

# ===========================================
# LOGGING برای امنیت
# ===========================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'security': {
            'format': '[SECURITY] {levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'security_file': {
            'level': 'WARNING',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'security.log',
            'formatter': 'security',
        },
        'console': {
            'level': 'DEBUG' if DEBUG else 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.security': {
            'handlers': ['security_file', 'console'],
            'level': 'WARNING',
            'propagate': True,
        },
        'core.security': {
            'handlers': ['security_file', 'console'],
            'level': 'WARNING',
            'propagate': True,
        },
    },
}

# ایجاد دایرکتوری logs
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# ===========================================
# RATE LIMITING SETTINGS
# ===========================================

RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'

# تنظیمات Rate Limiting
RATE_LIMIT_LOGIN_ATTEMPTS = 5  # حداکثر 5 تلاش لاگین در 15 دقیقه
RATE_LIMIT_LOGIN_WINDOW = 900  # 15 دقیقه (ثانیه)
RATE_LIMIT_API_REQUESTS = 100  # حداکثر 100 درخواست API در ساعت
RATE_LIMIT_API_WINDOW = 3600  # 1 ساعت (ثانیه)

# ===========================================
# FILE UPLOAD SECURITY
# ===========================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10 MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10 MB
DATA_UPLOAD_MAX_NUMBER_FIELDS = 1000

# ===========================================
# ADMIN SECURITY
# ===========================================

# تغییر URL admin برای امنیت بیشتر
ADMIN_URL = os.environ.get('ADMIN_URL', 'admin/')  # بهتر است یک URL تصادفی انتخاب شود

# ===========================================
# DATABASE SECURITY
# ===========================================

# برای production، استفاده از PostgreSQL یا MySQL توصیه می‌شود
# SQLite فقط برای development مناسب است


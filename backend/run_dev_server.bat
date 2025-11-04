@echo off
echo ============================================
echo   Dandesk Development Server
echo   با تنظیمات امنیتی
echo ============================================
echo.

cd /d "%~dp0"

REM تنظیم متغیرهای محیطی برای Development
set DJANGO_DEBUG=True
set DJANGO_SETTINGS_MODULE=dandosk.settings

echo [*] بررسی وضعیت...
python manage.py check

if %errorlevel% neq 0 (
    echo [!] خطا در بررسی سیستم!
    pause
    exit /b 1
)

echo.
echo [*] راه‌اندازی سرور Django...
echo.
echo ============================================
echo   سرور در حال اجرا است روی:
echo   http://127.0.0.1:8000
echo   یا
echo   http://localhost:8000
echo.
echo   توجه: از HTTP استفاده کنید (نه HTTPS)
echo ============================================
echo.
echo برای توقف سرور: Ctrl+C
echo.

python manage.py runserver 8000

pause



@echo off
echo ========================================
echo    Dandesk - سیستم مدیریت مالیاتی
echo ========================================
echo.

echo [1/4] بررسی وابستگی‌ها...
cd backend
if not exist "requirements.txt" (
    echo خطا: فایل requirements.txt یافت نشد!
    pause
    exit /b 1
)

echo [2/4] اجرای migrations...
python manage.py migrate
if %errorlevel% neq 0 (
    echo خطا در اجرای migrations!
    pause
    exit /b 1
)

echo [3/4] جمع‌آوری فایل‌های استاتیک...
python manage.py collectstatic --noinput
if %errorlevel% neq 0 (
    echo هشدار: خطا در جمع‌آوری فایل‌های استاتیک
)

echo [4/4] راه‌اندازی سرور...
echo.
echo ✅ سرور در حال راه‌اندازی...
echo 🌐 آدرس: http://127.0.0.1:8000/
echo 🔧 پنل ادمین: http://127.0.0.1:8000/admin/
echo.
echo برای توقف سرور، Ctrl+C را فشار دهید
echo.

python manage.py runserver
pause






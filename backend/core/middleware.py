"""
Security Middleware for Enhanced Protection
Middleware های امنیتی برای محافظت بیشتر
"""
import logging
import time
from django.core.cache import cache
from django.http import HttpResponseForbidden, JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
from django.urls import resolve
from django.core.exceptions import PermissionDenied

logger = logging.getLogger('core.security')


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware برای اضافه کردن هدرهای امنیتی HTTP
    """
    
    def process_response(self, request, response):
        # فقط در production هدرهای امنیتی سخت را اضافه کن
        # در development، هدرهای کمتر محدودکننده
        if not getattr(settings, 'DEBUG', False):
            # Content Security Policy - فقط در production - با اجازه منابع خارجی برای CDN
            response['Content-Security-Policy'] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.tailwindcss.com https://unpkg.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; "
                "img-src 'self' data: https:; "
                "font-src 'self' data: https://fonts.gstatic.com; "
                "connect-src 'self' https://fonts.googleapis.com https://fonts.gstatic.com; "
                "frame-ancestors 'none';"
            )
        else:
            # در development، CSP کمتر محدودکننده - اجازه منابع خارجی برای CDN
            response['Content-Security-Policy'] = (
                "default-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.tailwindcss.com https://unpkg.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; "
                "img-src 'self' data: https: http:; "
                "font-src 'self' data: https://fonts.gstatic.com; "
                "connect-src 'self' https://fonts.googleapis.com https://fonts.gstatic.com;"
            )
        
        # X-Content-Type-Options
        response['X-Content-Type-Options'] = 'nosniff'
        
        # X-Frame-Options (اضافی برای compatibility)
        if 'X-Frame-Options' not in response:
            if getattr(settings, 'DEBUG', False):
                response['X-Frame-Options'] = 'SAMEORIGIN'  # در development کمتر محدودکننده
            else:
                response['X-Frame-Options'] = 'DENY'
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy (قبلاً Feature-Policy)
        response['Permissions-Policy'] = (
            'geolocation=(), '
            'microphone=(), '
            'camera=(), '
            'payment=(), '
            'usb=()'
        )
        
        # Remove server information
        if 'Server' in response:
            del response['Server']
        
        return response


class RateLimitMiddleware(MiddlewareMixin):
    """
    Middleware برای Rate Limiting و جلوگیری از حملات Brute Force
    """
    
    def process_request(self, request):
        # فقط اگر Rate Limiting فعال باشد
        if not getattr(settings, 'RATELIMIT_ENABLE', True):
            return None
        
        # شناسایی IP کاربر
        ip_address = self.get_client_ip(request)
        
        # Rate Limiting برای صفحه لاگین
        if request.path in ['/login/', '/core/login/'] and request.method == 'POST':
            if self.is_rate_limited(ip_address, 'login', 
                                   getattr(settings, 'RATE_LIMIT_LOGIN_ATTEMPTS', 5),
                                   getattr(settings, 'RATE_LIMIT_LOGIN_WINDOW', 900)):
                logger.warning(f"Rate limit exceeded for login from IP: {ip_address}")
                return HttpResponseForbidden(
                    "تعداد تلاش‌های ناموفق بیش از حد مجاز است. لطفاً 15 دقیقه صبر کنید."
                )
        
        # Rate Limiting برای API endpoints
        if request.path.startswith('/api/'):
            if self.is_rate_limited(ip_address, 'api',
                                   getattr(settings, 'RATE_LIMIT_API_REQUESTS', 100),
                                   getattr(settings, 'RATE_LIMIT_API_WINDOW', 3600)):
                logger.warning(f"Rate limit exceeded for API from IP: {ip_address}")
                return JsonResponse({
                    'error': 'تعداد درخواست‌های API بیش از حد مجاز است. لطفاً یک ساعت صبر کنید.'
                }, status=429)
        
        return None
    
    def get_client_ip(self, request):
        """
        دریافت IP واقعی کاربر با در نظر گیری proxy headers
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        return ip
    
    def is_rate_limited(self, identifier, action, max_requests, window_seconds):
        """
        بررسی اینکه آیا درخواست Rate Limited شده است یا نه
        
        Args:
            identifier: شناسه (IP یا username)
            action: نوع عمل (login, api, etc.)
            max_requests: حداکثر تعداد درخواست‌ها
            window_seconds: بازه زمانی (ثانیه)
        
        Returns:
            bool: True اگر Rate Limited شده باشد
        """
        cache_key = f'ratelimit:{action}:{identifier}'
        
        # دریافت تعداد درخواست‌های فعلی
        current_requests = cache.get(cache_key, 0)
        
        if current_requests >= max_requests:
            return True
        
        # افزایش تعداد درخواست‌ها
        cache.set(cache_key, current_requests + 1, window_seconds)
        
        return False


class SecurityLoggingMiddleware(MiddlewareMixin):
    """
    Middleware برای لاگ کردن رویدادهای امنیتی
    """
    
    def process_request(self, request):
        # لاگ کردن درخواست‌های مشکوک
        if self.is_suspicious_request(request):
            logger.warning(
                f"Suspicious request detected: {request.method} {request.path} "
                f"from IP {self.get_client_ip(request)}"
            )
        
        return None
    
    def process_response(self, request, response):
        # لاگ کردن پاسخ‌های خطا
        if response.status_code >= 400:
            logger.warning(
                f"Error response: {response.status_code} for {request.method} {request.path} "
                f"from IP {self.get_client_ip(request)}"
            )
        
        return response
    
    def is_suspicious_request(self, request):
        """
        تشخیص درخواست‌های مشکوک
        """
        # بررسی وجود payload های مشکوک
        suspicious_patterns = [
            '<script',
            'javascript:',
            'onerror=',
            'onclick=',
            '../',
            'union select',
            'drop table',
            'exec(',
            'eval(',
        ]
        
        # بررسی GET parameters
        query_string = str(request.GET)
        for pattern in suspicious_patterns:
            if pattern.lower() in query_string.lower():
                return True
        
        # بررسی POST data
        if request.method == 'POST':
            post_data = str(request.POST)
            for pattern in suspicious_patterns:
                if pattern.lower() in post_data.lower():
                    return True
        
        return False
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        return ip


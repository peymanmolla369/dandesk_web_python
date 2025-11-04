from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from .models import Taxpayer
import json
import logging

logger = logging.getLogger('core.security')

@csrf_protect
@login_required
@require_http_methods(["GET"])
def taxpayers_api(request):
    """
    API endpoint for fetching taxpayers list
    اکنون نیاز به احراز هویت دارد و از CSRF Protection استفاده می‌کند
    """
    try:
        # بررسی دسترسی کاربر
        if not request.user.is_authenticated:
            logger.warning(f"Unauthorized API access attempt from {request.META.get('REMOTE_ADDR')}")
            return JsonResponse({'error': 'احراز هویت لازم است'}, status=401)
        
        # فقط اطلاعات عمومی را برگردان (بدون رمزهای عبور)
        taxpayers = Taxpayer.objects.all().values('id', 'name', 'national_id', 'registration_no')
        return JsonResponse(list(taxpayers), safe=False)
    except Exception as e:
        logger.error(f"API error: {e}", exc_info=True)
        return JsonResponse({'error': 'خطای سرور'}, status=500)



from django import template
from django.utils import timezone
import jdatetime

register = template.Library()


@register.filter
def jalali_date(value, fmt="%Y/%m/%d"):
    if not value:
        return ""
    # Ensure aware datetime converted to local date
    if hasattr(value, 'tzinfo') and value.tzinfo is not None:
        value = timezone.localtime(value)
    try:
        if hasattr(value, 'date'):
            gdate = value.date()
        else:
            gdate = value
        jdate = jdatetime.date.fromgregorian(date=gdate)
        return jdate.strftime(fmt)
    except Exception:
        return ""

@register.filter
def jalali_datetime(value, fmt="%Y/%m/%d %H:%M"):
    if not value:
        return ""
    if hasattr(value, 'tzinfo') and value.tzinfo is not None:
        value = timezone.localtime(value)
    try:
        jdt = jdatetime.datetime.fromgregorian(datetime=value)
        return jdt.strftime(fmt)
    except Exception:
        return ""



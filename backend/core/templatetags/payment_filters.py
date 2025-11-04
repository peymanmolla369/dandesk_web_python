from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def total_payments(payments):
    """محاسبه مجموع پرداخت‌ها"""
    total = 0
    for payment in payments:
        total += float(payment.amount)
    return total

@register.filter
def remaining_due(declaration):
    """محاسبه بدهی باقی‌مانده"""
    total_paid = 0
    for payment in declaration.payments.all():
        total_paid += float(payment.amount)
    remaining = float(declaration.submission_cost) - total_paid
    return max(remaining, 0)

@register.filter
def service_remaining_due(service):
    """محاسبه بدهی باقی‌مانده برای خدمات"""
    total_paid = 0
    for payment in service.payments.all():
        total_paid += float(payment.amount)
    remaining = float(service.service_amount) - total_paid
    return max(remaining, 0)

@register.filter
def format_amount(value):
    """Format decimal amount without trailing zeros"""
    if value is None:
        return '0'
    # Convert to float and then to int if it's a whole number
    float_value = float(value)
    if float_value == int(float_value):
        return str(int(float_value))
    return str(float_value)

@register.filter
def format_number_with_commas(value):
    """Format number with comma separators (every 3 digits)"""
    if value is None:
        return '0'
    
    # Handle different types of input
    try:
        if hasattr(value, 'amount'):  # If it's a payment object
            value = value.amount
        elif hasattr(value, 'submission_cost'):  # If it's a declaration object
            value = value.submission_cost
            
        # Convert to float first
        float_value = float(value)
        
        # Convert to int if it's a whole number, otherwise keep as float
        if float_value == int(float_value):
            int_value = int(float_value)
            return f"{int_value:,}"
        else:
            return f"{float_value:,.2f}"
    except (ValueError, TypeError):
        return str(value)

@register.filter
def get_method_display(payment):
    """Get display name for payment method"""
    if not payment or not hasattr(payment, 'method'):
        return ''
    
    method_choices = {
        'cash': 'نقدی',
        'card': 'کارت‌به‌کارت',
        'pos': 'دستگاه کارتخوان',
        'bank': 'واریز بانکی',
        'online': 'درگاه آنلاین',
        'other': 'سایر'
    }
    
    return method_choices.get(payment.method, payment.method)

@register.filter
def add_commas(value):
    """Add commas to number for better readability"""
    if value is None:
        return '0'
    
    try:
        # Convert to string and remove any existing commas
        value_str = str(value).replace(',', '')
        # Convert to integer
        num = int(float(value_str))
        # Format with commas
        return f"{num:,}"
    except (ValueError, TypeError):
        return str(value)

@register.filter
def waybill_remaining_due(waybill):
    """محاسبه بدهی باقی‌مانده برای باربرگ"""
    total_paid = 0
    for payment in waybill.payments.all():
        total_paid += float(payment.amount)
    remaining = float(waybill.service_amount) - total_paid
    return max(remaining, 0)

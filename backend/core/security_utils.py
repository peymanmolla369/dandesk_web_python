"""
Security Utilities - ابزارهای امنیتی
شامل توابع رمزنگاری و رمزگشایی برای داده‌های حساس
"""
from cryptography.fernet import Fernet
from django.conf import settings
import base64
import logging

logger = logging.getLogger('core.security')


class EncryptionService:
    """
    سرویس رمزنگاری برای داده‌های حساس
    """
    
    def __init__(self):
        encryption_key = getattr(settings, 'ENCRYPTION_KEY', None)
        if not encryption_key:
            raise ValueError("ENCRYPTION_KEY باید در settings تعریف شود")
        
        # اگر کلید به صورت string است، تبدیل به bytes
        if isinstance(encryption_key, str):
            encryption_key = encryption_key.encode()
        
        try:
            self.cipher = Fernet(encryption_key)
        except Exception as e:
            logger.error(f"Error initializing encryption: {e}")
            raise
    
    def encrypt(self, plaintext):
        """
        رمزنگاری متن
        
        Args:
            plaintext: متن اصلی (string یا bytes)
        
        Returns:
            bytes: متن رمزنگاری شده
        """
        if plaintext is None or plaintext == '':
            return b''
        
        try:
            if isinstance(plaintext, str):
                plaintext = plaintext.encode('utf-8')
            
            encrypted = self.cipher.encrypt(plaintext)
            return encrypted
        except Exception as e:
            logger.error(f"Error encrypting data: {e}")
            raise
    
    def decrypt(self, ciphertext):
        """
        رمزگشایی متن
        
        Args:
            ciphertext: متن رمزنگاری شده (bytes یا string)
        
        Returns:
            str: متن اصلی
        """
        if not ciphertext:
            return ''
        
        try:
            # اگر ciphertext به صورت string است، تبدیل به bytes
            if isinstance(ciphertext, str):
                ciphertext = ciphertext.encode('utf-8')
            
            # اگر به صورت base64 encoded است، decode کن
            try:
                ciphertext = base64.b64decode(ciphertext)
            except:
                pass  # اگر base64 نیست، به همان صورت استفاده کن
            
            decrypted = self.cipher.decrypt(ciphertext)
            return decrypted.decode('utf-8')
        except Exception as e:
            logger.error(f"Error decrypting data: {e}")
            # در صورت خطا، رشته خالی برگردان به جای crash
            return ''
    
    def encrypt_string(self, plaintext):
        """
        رمزنگاری و تبدیل به string base64
        برای ذخیره در database
        """
        encrypted = self.encrypt(plaintext)
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt_string(self, encrypted_string):
        """
        رمزگشایی از string base64
        """
        if not encrypted_string:
            return ''
        try:
            encrypted_bytes = base64.b64decode(encrypted_string.encode('utf-8'))
            return self.decrypt(encrypted_bytes)
        except Exception as e:
            logger.error(f"Error decrypting string: {e}")
            return ''


# Singleton instance
_encryption_service = None

def get_encryption_service():
    """
    دریافت instance سرویس رمزنگاری
    """
    global _encryption_service
    if _encryption_service is None:
        _encryption_service = EncryptionService()
    return _encryption_service


def mask_sensitive_data(data, mask_char='*', visible_chars=3):
    """
    ماسک کردن داده‌های حساس برای نمایش
    
    Args:
        data: داده اصلی
        mask_char: کاراکتر برای ماسک
        visible_chars: تعداد کاراکترهای قابل مشاهده
    
    Returns:
        str: داده ماسک شده
    """
    if not data or len(data) <= visible_chars:
        return mask_char * len(str(data)) if data else ''
    
    data_str = str(data)
    return data_str[:visible_chars] + mask_char * (len(data_str) - visible_chars)


def validate_input(input_str, max_length=None, allowed_chars=None):
    """
    اعتبارسنجی ورودی کاربر
    
    Args:
        input_str: ورودی
        max_length: حداکثر طول مجاز
        allowed_chars: کاراکترهای مجاز (regex pattern)
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not input_str:
        return True, None
    
    if max_length and len(input_str) > max_length:
        return False, f"طول ورودی نمی‌تواند بیشتر از {max_length} کاراکتر باشد"
    
    # بررسی کاراکترهای خطرناک
    dangerous_patterns = ['<', '>', 'script', 'javascript:', 'onerror=', 'onclick=']
    input_lower = input_str.lower()
    for pattern in dangerous_patterns:
        if pattern in input_lower:
            return False, "ورودی شامل کاراکترهای خطرناک است"
    
    return True, None


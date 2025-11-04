from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User, Group, Permission
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver
from .security_utils import get_encryption_service, mask_sensitive_data


class Taxpayer(models.Model):
    """مودی مالیاتی"""
    name = models.CharField(max_length=255, verbose_name="نام")
    national_id = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="شناسه ملی")
    registration_no = models.CharField(max_length=100, verbose_name="شماره ثبت", blank=True, default="")
    phone = models.CharField(max_length=20, verbose_name="تلفن")
    email = models.EmailField(blank=True, verbose_name="ایمیل")
    address = models.TextField(verbose_name="آدرس", blank=True, default="")
    guild = models.CharField(max_length=100, verbose_name="صنف", blank=True, default="")
    mytax_username = models.CharField(max_length=150, verbose_name="نام کاربری mytax", blank=True, default="")
    mytax_password = models.CharField(max_length=150, verbose_name="رمز عبور mytax", blank=True, default="")
    economic_username = models.CharField(max_length=150, verbose_name="نام کاربری اقتصادی", blank=True, default="")
    economic_password = models.CharField(max_length=150, verbose_name="رمز عبور اقتصادی", blank=True, default="")
    economic_code = models.CharField(max_length=50, verbose_name="کد اقتصادی", blank=True, default="")
    vat_username = models.CharField(max_length=150, verbose_name="نام کاربری ارزش افزوده", blank=True, default="")
    vat_password = models.CharField(max_length=150, verbose_name="رمز عبور ارزش افزوده", blank=True, default="")
    PERSON_TYPE_CHOICES = [
        ('real', 'حقیقی'),
        ('legal', 'حقوقی'),
    ]
    person_type = models.CharField(max_length=10, choices=PERSON_TYPE_CHOICES, verbose_name="نوع شخص", default='real')
    is_vat_subject = models.BooleanField(default=False, verbose_name="مشمول ارزش افزوده")
    is_payroll_subject = models.BooleanField(default=False, verbose_name="مشمول لیست حقوق")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "مودی مالیاتی"
        verbose_name_plural = "مودیان مالیاتی"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.national_id})"

    def get_absolute_url(self):
        return reverse('taxpayer_detail', kwargs={'pk': self.pk})
    
    # متدهای رمزنگاری برای رمزهای عبور
    @property
    def mytax_password_decrypted(self):
        """رمزگشایی رمز عبور mytax"""
        if not self.mytax_password:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.mytax_password)
        except:
            # برای backward compatibility با داده‌های قدیمی که رمزنگاری نشده‌اند
            return self.mytax_password
    
    @mytax_password_decrypted.setter
    def mytax_password_decrypted(self, value):
        """رمزنگاری و ذخیره رمز عبور mytax"""
        if value:
            self.mytax_password = get_encryption_service().encrypt_string(value)
        else:
            self.mytax_password = ''
    
    @property
    def economic_password_decrypted(self):
        """رمزگشایی رمز عبور اقتصادی"""
        if not self.economic_password:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.economic_password)
        except:
            return self.economic_password
    
    @economic_password_decrypted.setter
    def economic_password_decrypted(self, value):
        """رمزنگاری و ذخیره رمز عبور اقتصادی"""
        if value:
            self.economic_password = get_encryption_service().encrypt_string(value)
        else:
            self.economic_password = ''
    
    @property
    def vat_password_decrypted(self):
        """رمزگشایی رمز عبور ارزش افزوده"""
        if not self.vat_password:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.vat_password)
        except:
            return self.vat_password
    
    @vat_password_decrypted.setter
    def vat_password_decrypted(self, value):
        """رمزنگاری و ذخیره رمز عبور ارزش افزوده"""
        if value:
            self.vat_password = get_encryption_service().encrypt_string(value)
        else:
            self.vat_password = ''


class PerformanceDeclaration(models.Model):
    """اظهارنامه عملکرد"""
    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('submitted', 'ارسال شده'),
    ]
    
    DECLARATION_TYPE_CHOICES = [
        ('normal', 'اظهارنامه عادی'),
        ('note100', 'تبصره 100'),
    ]

    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    declaration_type = models.CharField(max_length=20, choices=DECLARATION_TYPE_CHOICES, default='normal', verbose_name="نوع اظهارنامه")
    fiscal_year = models.PositiveIntegerField(verbose_name="سال مالی", default=1403)
    submitted_at = models.DateTimeField(verbose_name="تاریخ ارسال")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', verbose_name="وضعیت")
    submission_cost = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="هزینه ارسال اظهارنامه", default=0)
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='حساب بانکی', related_name='performance_declarations')
    notes = models.TextField(blank=True, verbose_name="یادداشت‌ها")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ثبت‌کننده", related_name='performance_declarations_created')

    class Meta:
        verbose_name = "اظهارنامه عملکرد"
        verbose_name_plural = "اظهارنامه‌های عملکرد"
        ordering = ['-submitted_at']
        permissions = (
            ("export_performance", "امکان خروجی گرفتن از اظهارنامه‌های عملکرد"),
        )

    def __str__(self):
        return f"{self.taxpayer.name} - {self.fiscal_year}"


class PerformancePayment(models.Model):
    """پرداخت‌های مرتبط با اظهارنامه عملکرد"""
    METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card', 'کارت‌به‌کارت'),
        ('pos', 'دستگاه کارتخوان'),
        ('bank', 'واریز بانکی'),
        ('online', 'درگاه آنلاین'),
        ('other', 'سایر'),
    ]

    declaration = models.ForeignKey(PerformanceDeclaration, on_delete=models.CASCADE, related_name='payments', verbose_name='اظهارنامه')
    amount = models.DecimalField(max_digits=14, decimal_places=2, verbose_name='مبلغ')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, verbose_name='روش پرداخت')
    paid_at = models.DateTimeField(verbose_name='تاریخ پرداخت')
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='از حساب')
    reference = models.CharField(max_length=120, blank=True, verbose_name='شماره پیگیری/مرجع')
    note = models.CharField(max_length=200, blank=True, verbose_name='توضیحات')

    class Meta:
        verbose_name = 'پرداخت اظهارنامه'
        verbose_name_plural = 'پرداخت‌های اظهارنامه'
        ordering = ['-paid_at']

    def __str__(self):
        return f"{self.declaration_id} - {self.amount}"


class VATDeclaration(models.Model):
    """اظهارنامه ارزش افزوده"""
    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('submitted', 'ارسال شده'),
    ]

    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    fiscal_year = models.IntegerField(verbose_name="سال مالی", default=1403)
    period = models.CharField(max_length=20, verbose_name="دوره")
    submitted_at = models.DateTimeField(verbose_name="تاریخ و زمان ارسال")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='draft', verbose_name="وضعیت")
    submission_cost = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="هزینه ارسال اظهارنامه")
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='حساب بانکی', related_name='vat_declarations')
    total_vat = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="مجموع ارزش افزوده")
    notes = models.TextField(blank=True, verbose_name="یادداشت‌ها")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ثبت‌کننده", related_name='vat_declarations_created')

    class Meta:
        verbose_name = "اظهارنامه ارزش افزوده"
        verbose_name_plural = "اظهارنامه‌های ارزش افزوده"
        ordering = ['-submitted_at']
        permissions = (
            ("export_vat", "امکان خروجی گرفتن از اظهارنامه‌های ارزش افزوده"),
        )

    def __str__(self):
        return f"{self.taxpayer.name} - دوره {self.period}"


class VATPayment(models.Model):
    """پرداخت‌های اظهارنامه ارزش افزوده"""
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card', 'کارت‌به‌کارت'),
        ('pos', 'دستگاه کارتخوان'),
        ('bank', 'واریز بانکی'),
        ('online', 'درگاه آنلاین'),
        ('other', 'سایر'),
    ]

    declaration = models.ForeignKey(VATDeclaration, on_delete=models.CASCADE, related_name='payments', verbose_name="اظهارنامه")
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="مبلغ پرداخت")
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="روش پرداخت")
    paid_at = models.DateTimeField(verbose_name="تاریخ پرداخت")
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='از حساب')

    class Meta:
        verbose_name = "پرداخت اظهارنامه ارزش افزوده"
        verbose_name_plural = "پرداخت‌های اظهارنامه ارزش افزوده"
        ordering = ['-paid_at']

    def __str__(self):
        return f"{self.declaration_id} - {self.amount}"


class Objection(models.Model):
    """اعتراضات"""
    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('reviewing', 'در حال بررسی'),
        ('accepted', 'پذیرفته شده'),
        ('rejected', 'رد شده'),
    ]

    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    declaration_type = models.CharField(max_length=50, verbose_name="نوع اظهارنامه")
    declaration_id = models.PositiveIntegerField(verbose_name="شناسه اظهارنامه")
    filed_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    text = models.TextField(verbose_name="متن اعتراض")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")

    class Meta:
        verbose_name = "اعتراض"
        verbose_name_plural = "اعتراضات"
        ordering = ['-filed_at']

    def __str__(self):
        return f"اعتراض {self.taxpayer.name} - {self.declaration_type}"


class DeclarationAppointment(models.Model):
    """نوبت‌دهی اظهارنامه"""
    STATUS_CHOICES = [
        ('scheduled', 'زمان‌بندی شده'),
        ('completed', 'انجام شده'),
        ('cancelled', 'لغو شده'),
    ]

    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    date = models.DateField(verbose_name="تاریخ")
    time_slot = models.CharField(max_length=50, verbose_name="بازه زمانی")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='scheduled', verbose_name="وضعیت")

    class Meta:
        verbose_name = "نوبت اظهارنامه"
        verbose_name_plural = "نوبت‌های اظهارنامه"
        ordering = ['-date', 'time_slot']

    def __str__(self):
        return f"{self.taxpayer.name} - {self.date} {self.time_slot}"


class BaseInfo(models.Model):
    """اطلاعات پایه"""
    service_type = models.CharField(max_length=150, blank=True, default='', verbose_name="نوع خدمت")
    tariff = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="تعرفه")
    description = models.TextField(blank=True, default='', verbose_name="توضیحات")

    class Meta:
        verbose_name = "اطلاعات پایه"
        verbose_name_plural = "اطلاعات پایه"

    def __str__(self):
        return self.service_type


class ServiceDefinition(models.Model):
    """تعریف خدمات اینترنتی"""
    name = models.CharField(max_length=200, verbose_name="نام خدمت")
    description = models.TextField(blank=True, verbose_name="توضیحات")
    base_price = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="قیمت پایه")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")

    class Meta:
        verbose_name = "تعریف خدمت"
        verbose_name_plural = "تعریف خدمات"
        ordering = ['name']

    def __str__(self):
        return self.name


class ServiceRegistration(models.Model):
    """ثبت خدمات اینترنتی"""
    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    service_definition = models.ForeignKey(ServiceDefinition, on_delete=models.CASCADE, verbose_name="تعریف خدمت", null=True, blank=True)
    service_name = models.CharField(max_length=200, verbose_name="نام خدمت")
    service_amount = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="مبلغ خدمت")
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='حساب بانکی', related_name='services')
    details = models.TextField(verbose_name="جزئیات", blank=True, null=True)
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    active = models.BooleanField(default=True, verbose_name="فعال")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ثبت‌کننده", related_name='service_registrations_created')

    class Meta:
        verbose_name = "ثبت خدمت"
        verbose_name_plural = "ثبت خدمات"
        permissions = (
            ("approve_service", "تأیید ثبت خدمت"),
        )


class CostBaseInfo(models.Model):
    """اطلاعات پایه هزینه ها"""
    SERVICE_TYPES = (
        ("general", "عمومی"),
        ("other", "سایر"),
    )

    cost_type = models.CharField(max_length=100, choices=SERVICE_TYPES, default="general", verbose_name="نوع هزینه")
    title = models.CharField(max_length=255, verbose_name="عنوان هزینه")
    tariff = models.DecimalField(max_digits=18, decimal_places=2, default=0, verbose_name="تعرفه")
    description = models.TextField(blank=True, null=True, verbose_name="توضیحات")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "اطلاعات پایه هزینه"
        verbose_name_plural = "اطلاعات پایه هزینه ها"
        ordering = ["-created_at"]

    def __str__(self) -> str:  # noqa: D401
        return self.title


class CostRegistration(models.Model):
    """ثبت هزینه ها"""
    taxpayer = models.ForeignKey('Taxpayer', on_delete=models.CASCADE, related_name='costs', verbose_name='مودی', null=True, blank=True)
    cost_name = models.CharField(max_length=255, verbose_name='عنوان هزینه')
    cost_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0, verbose_name='مبلغ هزینه')
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='حساب بانکی', related_name='costs')
    details = models.TextField(blank=True, null=True, verbose_name='جزئیات')
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'ثبت هزینه'
        verbose_name_plural = 'ثبت هزینه ها'
        ordering = ['-registered_at']
        permissions = (
            ("approve_cost", "تأیید ثبت هزینه"),
        )

    def __str__(self):
        return f"{self.cost_name} - {self.taxpayer.name}"


class CostPayment(models.Model):
    """پرداخت هزینه"""
    METHOD_CHOICES = (
        ('cash', 'نقدی'),
        ('pos', 'POS'),
        ('card', 'کارت به کارت'),
        ('online', 'آنلاین'),
        ('other', 'سایر'),
    )

    cost = models.ForeignKey(CostRegistration, on_delete=models.CASCADE, related_name='payments', verbose_name='هزینه')
    amount = models.DecimalField(max_digits=18, decimal_places=2, default=0, verbose_name='مبلغ')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cash', verbose_name='روش پرداخت')
    paid_at = models.DateTimeField(verbose_name='تاریخ پرداخت')

    class Meta:
        verbose_name = 'پرداخت هزینه'
        verbose_name_plural = 'پرداخت‌های هزینه'
        ordering = ['-paid_at']

    def __str__(self):
        return f"{self.cost_id} - {self.amount}"


class ServicePayment(models.Model):
    """پرداخت‌های خدمات"""
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card', 'کارت‌به‌کارت'),
        ('pos', 'دستگاه کارتخوان'),
        ('bank', 'واریز بانکی'),
        ('online', 'درگاه آنلاین'),
        ('other', 'سایر'),
    ]
    
    service = models.ForeignKey(ServiceRegistration, on_delete=models.CASCADE, related_name='payments', verbose_name="خدمت")
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="مبلغ پرداخت")
    method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="روش پرداخت")
    paid_at = models.DateTimeField(verbose_name="تاریخ پرداخت")
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='از حساب')
    notes = models.TextField(blank=True, verbose_name="یادداشت‌ها")

    class Meta:
        verbose_name = "پرداخت خدمت"
        verbose_name_plural = "پرداخت‌های خدمات"
        ordering = ['-paid_at']

    def __str__(self):
        return f"{self.service.taxpayer.name} - {self.amount} ریال"


class BankAccount(models.Model):
    """حساب بانکی"""
    bank_name = models.CharField(max_length=120, verbose_name='نام بانک')
    account_name = models.CharField(max_length=150, verbose_name='نام صاحب حساب')
    account_number = models.CharField(max_length=50, verbose_name='شماره حساب')
    iban = models.CharField(max_length=26, verbose_name='شماره شبا', blank=True)
    card_number = models.CharField(max_length=16, verbose_name='شماره کارت', blank=True)
    # اطلاعات امنیتی کارت
    card_pin = models.CharField(max_length=12, verbose_name='رمز کارت', blank=True)
    card_cvv2 = models.CharField(max_length=4, verbose_name='CVV2', blank=True)
    card_expiry = models.CharField(max_length=7, verbose_name='تاریخ انقضا (MM/YY)', blank=True)
    card_second_password = models.CharField(max_length=32, verbose_name='رمز دوم', blank=True)
    # همراه بانک / اینترنت بانک
    ebank_username = models.CharField(max_length=120, verbose_name='نام کاربری', blank=True)
    ebank_password = models.CharField(max_length=120, verbose_name='رمز عبور', blank=True)
    sms_phone = models.CharField(max_length=20, verbose_name='شماره همراه پیامک', blank=True)
    initial_balance = models.DecimalField(max_digits=18, decimal_places=2, default=0, verbose_name='موجودی اولیه')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'حساب بانکی'
        verbose_name_plural = 'حساب‌های بانکی'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.bank_name} - {self.account_name}"
    
    # متدهای رمزنگاری برای داده‌های حساس بانکی
    @property
    def card_pin_decrypted(self):
        """رمزگشایی PIN کارت"""
        if not self.card_pin:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.card_pin)
        except:
            return self.card_pin
    
    @card_pin_decrypted.setter
    def card_pin_decrypted(self, value):
        """رمزنگاری و ذخیره PIN کارت"""
        if value:
            self.card_pin = get_encryption_service().encrypt_string(value)
        else:
            self.card_pin = ''
    
    @property
    def card_cvv2_decrypted(self):
        """رمزگشایی CVV2"""
        if not self.card_cvv2:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.card_cvv2)
        except:
            return self.card_cvv2
    
    @card_cvv2_decrypted.setter
    def card_cvv2_decrypted(self, value):
        """رمزنگاری و ذخیره CVV2"""
        if value:
            self.card_cvv2 = get_encryption_service().encrypt_string(value)
        else:
            self.card_cvv2 = ''
    
    @property
    def card_second_password_decrypted(self):
        """رمزگشایی رمز دوم"""
        if not self.card_second_password:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.card_second_password)
        except:
            return self.card_second_password
    
    @card_second_password_decrypted.setter
    def card_second_password_decrypted(self, value):
        """رمزنگاری و ذخیره رمز دوم"""
        if value:
            self.card_second_password = get_encryption_service().encrypt_string(value)
        else:
            self.card_second_password = ''
    
    @property
    def ebank_password_decrypted(self):
        """رمزگشایی رمز عبور اینترنت بانک"""
        if not self.ebank_password:
            return ''
        try:
            return get_encryption_service().decrypt_string(self.ebank_password)
        except:
            return self.ebank_password
    
    @ebank_password_decrypted.setter
    def ebank_password_decrypted(self, value):
        """رمزنگاری و ذخیره رمز عبور اینترنت بانک"""
        if value:
            self.ebank_password = get_encryption_service().encrypt_string(value)
        else:
            self.ebank_password = ''
    
    def calculate_balance(self):
        """
        محاسبه موجودی فعلی حساب بر اساس تراکنش‌ها
        موجودی = موجودی اولیه + واریزها (درآمدها) - برداشت‌ها (هزینه‌ها)
        
        واریزها: پرداخت‌های دریافتی از خدمات، اظهارنامه‌ها و باربرگ‌ها
        برداشت‌ها: پرداخت‌های هزینه‌ها و حقوق
        
        Returns:
            dict: شامل موجودی فعلی، واریزها و برداشت‌ها
        """
        from django.db.models import Sum
        
        initial = self.initial_balance or 0
        
        # واریزها به حساب (درآمدها) - این پرداخت‌ها به حساب واریز می‌شوند
        # پرداخت‌های اظهارنامه عملکرد (واریز به حساب)
        performance_payments = PerformancePayment.objects.filter(
            bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # پرداخت‌های اظهارنامه ارزش افزوده (واریز به حساب)
        vat_payments = VATPayment.objects.filter(
            bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # پرداخت‌های خدمات اینترنتی (واریز به حساب)
        service_payments = ServicePayment.objects.filter(
            bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # پرداخت‌های باربرگ (واریز به حساب)
        waybill_payments = WaybillPayment.objects.filter(
            bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        total_deposits = (
            performance_payments +
            vat_payments +
            service_payments +
            waybill_payments
        )
        
        # برداشت‌ها از حساب (هزینه‌ها) - این پرداخت‌ها از حساب برداشت می‌شوند
        # پرداخت‌های هزینه‌ها (برداشت از حساب)
        # از طریق CostRegistration که bank_account دارد
        cost_payments = CostPayment.objects.filter(
            cost__bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # پرداخت‌های حقوق (برداشت از حساب)
        salary_payments = SalaryPayment.objects.filter(
            bank_account=self
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        total_withdrawals = (
            cost_payments +
            salary_payments
        )
        
        # محاسبه موجودی نهایی
        current_balance = initial + total_deposits - total_withdrawals
        
        return {
            'initial_balance': initial,
            'total_deposits': total_deposits,
            'total_withdrawals': total_withdrawals,
            'current_balance': current_balance,
        }


class UserProfile(models.Model):
    """پروفایل کاربر"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="کاربر", related_name='profile')
    phone = models.CharField(max_length=20, blank=True, verbose_name="شماره تماس")
    national_id = models.CharField(max_length=10, blank=True, verbose_name="کد ملی")
    address = models.TextField(blank=True, verbose_name="آدرس")
    # حذف فیلد plain_password - دیگر رمز عبور به صورت plain text ذخیره نمی‌شود
    # plain_password حذف شده - برای امنیت بیشتر
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "پروفایل کاربر"
        verbose_name_plural = "پروفایل کاربران"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.user.get_full_name() or self.user.username}"
    
    @receiver(post_save, sender=User)
    def create_user_profile(sender, instance, created, **kwargs):
        if created:
            UserProfile.objects.create(user=instance)
    
    @receiver(post_save, sender=User)
    def save_user_profile(sender, instance, **kwargs):
        if hasattr(instance, 'profile'):
            instance.profile.save()


class AlertSettings(models.Model):
    """تنظیمات اعلان اظهارنامه عملکرد و ارزش افزوده"""
    # اظهارنامه عملکرد
    declaration_deadline = models.CharField(
        max_length=10, 
        verbose_name="آخرین مهلت ارسال اظهارنامه عملکرد",
        help_text="مثال: 1404/07/29",
        default="1404/07/29"
    )
    
    alert_days_before = models.IntegerField(
        default=7,
        verbose_name="تعداد روز قبل از مهلت (عملکرد)",
        help_text="چند روز قبل از مهلت، اعلان نمایش داده شود"
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="فعال (عملکرد)"
    )
    
    # اظهارنامه ارزش افزوده
    vat_declaration_deadline = models.CharField(
        max_length=10,
        verbose_name="آخرین مهلت ارسال اظهارنامه ارزش افزوده",
        help_text="مثال: 1404/07/29",
        default="1404/07/29",
        blank=True
    )
    
    vat_alert_days_before = models.IntegerField(
        default=7,
        verbose_name="تعداد روز قبل از مهلت (ارزش افزوده)",
        help_text="چند روز قبل از مهلت، اعلان نمایش داده شود"
    )
    
    vat_is_active = models.BooleanField(
        default=True,
        verbose_name="فعال (ارزش افزوده)"
    )
    
    # تاریخ ایجاد و به‌روزرسانی
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "تنظیمات اعلان"
        verbose_name_plural = "تنظیمات اعلان‌ها"
    
    def __str__(self):
        return f"تنظیمات اعلان - مهلت عملکرد: {self.declaration_deadline}, مهلت ارزش افزوده: {self.vat_declaration_deadline}"
    
    @classmethod
    def get_settings(cls):
        """دریافت تنظیمات (ایجاد در صورت عدم وجود)"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings


class WaybillCustomer(models.Model):
    """اطلاعات مشتریان باربرگ (مالک و راننده)"""
    # اطلاعات مالک
    owner_full_name = models.CharField(max_length=200, verbose_name="نام و نام خانوادگی مالک")
    owner_national_id = models.CharField(max_length=10, verbose_name="کد ملی مالک")
    
    # اطلاعات راننده
    driver_full_name = models.CharField(max_length=200, verbose_name="نام و نام خانوادگی راننده")
    driver_national_id = models.CharField(max_length=10, verbose_name="کد ملی راننده")
    driver_phone = models.CharField(max_length=11, verbose_name="شماره تماس راننده")
    driver_password = models.CharField(max_length=128, verbose_name="رمز عبور")
    
    # اطلاعات عملکرد
    first_performance_liters = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="لیتراژ عملکرد اول", default=0)
    second_performance_liters = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="لیتراژ عملکرد دوم", default=0)
    
    # تاریخ‌ها
    start_date = models.DateTimeField(verbose_name="تاریخ شروع کار")
    end_date = models.DateTimeField(verbose_name="تاریخ قطع همکاری", null=True, blank=True)
    
    # اطلاعات تکمیلی
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "مشتری باربرگ"
        verbose_name_plural = "مشتریان باربرگ"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.owner_full_name} - {self.driver_full_name}"


class Waybill(models.Model):
    """باربرگ"""
    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('in_transit', 'در حال حمل'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    ]
    
    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.CASCADE, verbose_name="مودی")
    waybill_number = models.CharField(max_length=100, unique=True, verbose_name="شماره باربرگ")
    origin = models.CharField(max_length=200, verbose_name="مبدأ")
    destination = models.CharField(max_length=200, verbose_name="مقصد")
    cargo_description = models.TextField(verbose_name="شرح محموله")
    weight = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="وزن (کیلوگرم)", null=True, blank=True)
    service_amount = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="مبلغ خدمت", default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")
    issue_date = models.DateTimeField(verbose_name="تاریخ صدور")
    delivery_date = models.DateTimeField(verbose_name="تاریخ تحویل", null=True, blank=True)
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='حساب بانکی', related_name='waybills')
    driver_name = models.CharField(max_length=200, verbose_name="نام راننده", blank=True)
    vehicle_plate = models.CharField(max_length=50, verbose_name="پلاک خودرو", blank=True)
    notes = models.TextField(blank=True, verbose_name="یادداشت‌ها")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='ثبت‌کننده', related_name='waybills_created')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "باربرگ"
        verbose_name_plural = "باربرگ‌ها"
        ordering = ['-created_at']
        permissions = (
            ("deliver_waybill", "علامت‌گذاری باربرگ به عنوان تحویل شده"),
        )
    
    def __str__(self):
        return f"{self.waybill_number} - {self.taxpayer.name}"


class WaybillPayment(models.Model):
    """پرداخت‌های مرتبط با باربرگ"""
    METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card', 'کارت‌به‌کارت'),
        ('pos', 'دستگاه کارتخوان'),
        ('bank', 'واریز بانکی'),
        ('online', 'درگاه آنلاین'),
        ('other', 'سایر'),
    ]
    
    waybill = models.ForeignKey(Waybill, on_delete=models.CASCADE, related_name='payments', verbose_name='باربرگ')
    amount = models.DecimalField(max_digits=14, decimal_places=2, verbose_name='مبلغ')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, verbose_name='روش پرداخت')
    paid_at = models.DateTimeField(verbose_name='تاریخ پرداخت')
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='از حساب')
    reference = models.CharField(max_length=120, blank=True, verbose_name='شماره پیگیری/مرجع')
    note = models.CharField(max_length=200, blank=True, verbose_name='توضیحات')
    
    class Meta:
        verbose_name = 'پرداخت باربرگ'
        verbose_name_plural = 'پرداخت‌های باربرگ'
        ordering = ['-paid_at']
    
    def __str__(self):
        return f"{self.waybill.waybill_number} - {self.amount} ریال"


# ===== مدل‌های سیستم کمیسیون و حقوق =====

class ServiceType(models.Model):
    """انواع خدمات برای محاسبه کمیسیون"""
    CATEGORY_CHOICES = [
        ('performance', 'اظهارنامه عملکرد'),
        ('vat', 'اظهارنامه ارزش افزوده'),
        ('internet_service', 'خدمات اینترنتی'),
        ('waybill', 'باربرگ'),
        ('cost', 'هزینه'),
        ('other', 'سایر'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="نام نوع خدمت")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name="دسته‌بندی")
    
    # فیلدهای انتخابی بر اساس دسته‌بندی
    taxpayer = models.ForeignKey(Taxpayer, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="مودی خاص", help_text="برای اظهارنامه‌ها - خالی بگذارید برای همه مودیان")
    service_definition = models.ForeignKey(ServiceDefinition, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="خدمت خاص", help_text="برای خدمات اینترنتی - خالی بگذارید برای همه خدمات")
    
    description = models.TextField(blank=True, verbose_name="توضیح")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "نوع خدمت"
        verbose_name_plural = "انواع خدمات"
        ordering = ['name']
    
    def __str__(self):
        result = f"{self.name} ({self.get_category_display()})"
        if self.taxpayer:
            result += f" - {self.taxpayer.name}"
        elif self.service_definition:
            result += f" - {self.service_definition.name}"
        else:
            result += " - همه"
        return result


class UserCommission(models.Model):
    """تعریف درصد کمیسیون برای هر کاربر و هر نوع خدمت"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر", related_name='commissions')
    service_type = models.ForeignKey(ServiceType, on_delete=models.CASCADE, verbose_name="نوع خدمت", related_name='user_commissions')
    commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="درصد کمیسیون", help_text="درصد کمیسیون (0-100)")
    effective_from = models.DateField(verbose_name="تاریخ شروع اثر")
    effective_to = models.DateField(null=True, blank=True, verbose_name="تاریخ پایان اثر")
    notes = models.TextField(blank=True, verbose_name="یادداشت")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "کمیسیون کاربر"
        verbose_name_plural = "کمیسیون‌های کاربران"
        unique_together = ('user', 'service_type', 'effective_from')
        ordering = ['-effective_from']
        permissions = (
            ("manage_commissions", "مدیریت سراسری کمیسیون‌ها"),
        )
    
    def __str__(self):
        return f"{self.user.username} - {self.service_type.name} - {self.commission_percentage}%"
    
    def is_active_on(self, date=None):
        """بررسی فعال بودن کمیسیون در تاریخ معین"""
        from datetime import date as date_class
        if date is None:
            date = date_class.today()
        
        if self.effective_from > date:
            return False
        if self.effective_to and self.effective_to < date:
            return False
        return self.is_active


class UserSalary(models.Model):
    """محاسبه و ذخیره حقوق ماهانه/دوره‌ای"""
    STATUS_CHOICES = [
        ('calculated', 'محاسبه‌شده'),
        ('approved', 'تأیید‌شده'),
        ('paid', 'پرداخت‌شده'),
        ('pending', 'در انتظار'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر", related_name='salaries')
    period_start = models.DateField(verbose_name="شروع دوره")
    period_end = models.DateField(verbose_name="پایان دوره")
    total_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="کل درآمد")
    total_commission = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="کل کمیسیون")
    deductions = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="کسورات")
    net_salary = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="حقوق خالص")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='calculated', verbose_name="وضعیت")
    notes = models.TextField(blank=True, verbose_name="یادداشت")
    calculated_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ محاسبه")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "حقوق کاربر"
        verbose_name_plural = "حقوق‌های کاربران"
        unique_together = ('user', 'period_start', 'period_end')
        ordering = ['-period_end']
        permissions = (
            ("calculate_salary", "محاسبه حقوق"),
            ("approve_salary", "تأیید حقوق"),
            ("pay_salary", "پرداخت حقوق"),
            ("recalculate_salary", "بازمحاسبه حقوق"),
        )
    
    def __str__(self):
        return f"{self.user.username} - {self.period_start} to {self.period_end} - {self.net_salary} ریال"
    
    def calculate_net_salary(self):
        """محاسبه خالص حقوق"""
        self.net_salary = self.total_commission - self.deductions
        return self.net_salary


class SalaryPaymentDetail(models.Model):
    """جزئیات درآمد حقوق (تفکیک بر اساس نوع خدمت)"""
    salary = models.ForeignKey(UserSalary, on_delete=models.CASCADE, verbose_name="حقوق", related_name='payment_details')
    service_type = models.ForeignKey(ServiceType, on_delete=models.SET_NULL, null=True, verbose_name="نوع خدمت")
    income_amount = models.DecimalField(max_digits=16, decimal_places=2, verbose_name="مبلغ درآمد")
    commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="درصد کمیسیون")
    commission_amount = models.DecimalField(max_digits=16, decimal_places=2, verbose_name="مبلغ کمیسیون")
    count = models.IntegerField(default=0, verbose_name="تعداد موارد")
    
    class Meta:
        verbose_name = "جزئیات پرداخت حقوق"
        verbose_name_plural = "جزئیات پرداخت‌های حقوق"
        ordering = ['-id']
    
    def __str__(self):
        return f"{self.salary.user.username} - {self.service_type.name} - {self.commission_amount} ریال"


class SalaryPayment(models.Model):
    """ثبت پرداخت حقوق"""
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'نقدی'),
        ('card_to_card', 'کارت‌به‌کارت'),
        ('bank_transfer', 'واریز بانکی'),
        ('cheque', 'چک'),
        ('other', 'سایر'),
    ]
    
    salary = models.ForeignKey(UserSalary, on_delete=models.CASCADE, verbose_name="حقوق", related_name='payments')
    amount = models.DecimalField(max_digits=16, decimal_places=2, verbose_name="مبلغ پرداخت‌شده")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="روش پرداخت")
    payment_date = models.DateField(verbose_name="تاریخ پرداخت")
    reference = models.CharField(max_length=200, blank=True, verbose_name="شماره مرجع/چک")
    bank_account = models.ForeignKey('BankAccount', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="حساب بانکی")
    notes = models.TextField(blank=True, verbose_name="یادداشت")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    
    class Meta:
        verbose_name = "پرداخت حقوق"
        verbose_name_plural = "پرداخت‌های حقوق"
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"{self.salary.user.username} - {self.payment_date} - {self.amount} ریال"


class ProfitLossReport(models.Model):
    """گزارش سود و زیان"""
    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('final', 'نهایی'),
    ]
    
    title = models.CharField(max_length=255, verbose_name="عنوان گزارش")
    period_start = models.DateField(verbose_name="شروع دوره")
    period_end = models.DateField(verbose_name="پایان دوره")
    
    # درآمدها
    performance_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="درآمد اظهارنامه عملکرد")
    vat_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="درآمد اظهارنامه ارزش افزوده")
    service_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="درآمد خدمات اینترنتی")
    waybill_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="درآمد باربرگ")
    total_income = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="کل درآمد")
    
    # هزینه‌ها
    cost_expenses = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="هزینه‌های ثبت شده")
    salary_expenses = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="هزینه‌های حقوق")
    total_expenses = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="کل هزینه‌ها")
    
    # سود/زیان
    profit_loss = models.DecimalField(max_digits=16, decimal_places=2, default=0, verbose_name="سود/زیان خالص")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="وضعیت")
    notes = models.TextField(blank=True, verbose_name="یادداشت")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ایجادکننده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    
    class Meta:
        verbose_name = "گزارش سود و زیان"
        verbose_name_plural = "گزارش‌های سود و زیان"
        ordering = ['-period_end', '-created_at']
        permissions = (
            ("create_profitlossreport", "ایجاد گزارش سود و زیان"),
            ("export_profitloss", "خروجی گرفتن از گزارش سود و زیان"),
        )
    
    def __str__(self):
        return f"{self.title} - {self.period_start} تا {self.period_end}"
    
    def calculate_totals(self):
        """محاسبه خودکار کل درآمد، کل هزینه و سود/زیان"""
        self.total_income = (
            self.performance_income +
            self.vat_income +
            self.service_income +
            self.waybill_income
        )
        self.total_expenses = (
            self.cost_expenses +
            self.salary_expenses
        )
        self.profit_loss = self.total_income - self.total_expenses
        self.save()


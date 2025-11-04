from django import forms
from django.contrib.auth.models import User, Group, Permission
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import Taxpayer, PerformanceDeclaration, VATDeclaration, Objection, DeclarationAppointment, ServiceRegistration, BaseInfo, ServicePayment, CostBaseInfo, CostRegistration, BankAccount, AlertSettings, Waybill, WaybillCustomer, UserProfile, ServiceType, UserCommission


class IntegerDecimalField(forms.DecimalField):
    """Custom field that accepts comma-separated numerals and displays whole numbers without .00"""
    def to_python(self, value):
        # Accept values like '100,000,000' by stripping commas before parsing
        if value in self.empty_values:
            return None
        if isinstance(value, str):
            value = value.replace(',', '').strip()
        return super().to_python(value)

    def prepare_value(self, value):
        # Avoid casting strings with commas to int; only format numeric types
        if value is None:
            return value
        try:
            from decimal import Decimal
            # Normalize string values for display logic (keep user's commas if present)
            if isinstance(value, str):
                # Return as-is so the user sees what they typed
                return value
            decimal_value = Decimal(value)
            if decimal_value == decimal_value.to_integral():
                return int(decimal_value)
            return str(decimal_value)
        except Exception:
            # Fallback to the original value if any conversion fails
            return value


class TaxpayerForm(forms.ModelForm):
    class Meta:
        model = Taxpayer
        fields = ['name', 'national_id', 'registration_no', 'phone', 'email', 'address', 'guild', 'mytax_username', 'mytax_password', 'economic_username', 'economic_password', 'economic_code', 'vat_username', 'vat_password', 'person_type', 'is_vat_subject', 'is_payroll_subject']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'national_id': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'registration_no': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'address': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100',
                'rows': 3
            }),
            'guild': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'mytax_username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'mytax_password': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'economic_username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'economic_password': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'economic_code': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'vat_username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'vat_password': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'person_type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100'
            }),
            'is_vat_subject': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary bg-gray-100 border-gray-300 rounded focus:ring-primary dark:focus:ring-primary dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'is_payroll_subject': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-primary bg-gray-100 border-gray-300 rounded focus:ring-primary dark:focus:ring-primary dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
        }


class PerformanceDeclarationForm(forms.ModelForm):
    submission_cost = IntegerDecimalField(
        label='هزینه ارسال اظهارنامه (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'submission_cost',
            'placeholder': '0'
        })
    )
    
    class Meta:
        model = PerformanceDeclaration
        fields = ['taxpayer', 'declaration_type', 'fiscal_year', 'status', 'submission_cost', 'bank_account', 'notes']
        widgets = {
            'taxpayer': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'declaration_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'fiscal_year': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'bank_account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'یادداشت‌ها و توضیحات اضافی...'
            }),
        }


class VATDeclarationForm(forms.ModelForm):
    SEASON_CHOICES = [
        ('بهار', 'بهار'),
        ('تابستان', 'تابستان'),
        ('پاییز', 'پاییز'),
        ('زمستان', 'زمستان'),
    ]

    period = forms.ChoiceField(
        label='دوره (فصل)',
        choices=SEASON_CHOICES,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
        })
    )

    submission_cost = IntegerDecimalField(
        label='هزینه ارسال اظهارنامه (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'submission_cost',
            'placeholder': '0'
        })
    )
    
    class Meta:
        model = VATDeclaration
        fields = ['taxpayer', 'fiscal_year', 'period', 'submission_cost', 'bank_account', 'total_vat', 'notes']
        widgets = {
            'taxpayer': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'fiscal_year': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'bank_account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'total_vat': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'step': '0.01'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'یادداشت‌ها و توضیحات اضافی...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        period_field = self.fields.get('period')
        if period_field:
            if not self.initial.get('period') and not getattr(self.instance, 'pk', None):
                period_field.initial = period_field.initial or 'بهار'

            current_value = self.initial.get('period') or getattr(self.instance, 'period', None)
            if current_value and all(choice_value != current_value for choice_value, _ in period_field.choices):
                period_field.choices = list(period_field.choices) + [(current_value, current_value)]


class BaseInfoForm(forms.ModelForm):
    tariff = IntegerDecimalField(
        label='تعرفه (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '0'
        })
    )

    class Meta:
        model = BaseInfo
        fields = ['service_type', 'tariff', 'description']
        widgets = {
            'service_type': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نوع خدمت'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'توضیحات...'
            }),
        }


class ServiceRegistrationForm(forms.ModelForm):
    service_amount = IntegerDecimalField(
        label='مبلغ خدمت (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'service_amount',
            'placeholder': '0'
        })
    )
    
    taxpayer_name = forms.CharField(
        label='نام و نام خانوادگی',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'id_taxpayer_name',
            'placeholder': 'نام و نام خانوادگی'
        })
    )
    
    taxpayer_national_id = forms.CharField(
        label='کد ملی',
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'id_taxpayer_national_id',
            'placeholder': 'کد ملی'
        })
    )
    
    taxpayer_phone = forms.CharField(
        label='تلفن',
        max_length=11,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'id_taxpayer_phone',
            'placeholder': 'تلفن'
        })
    )

    class Meta:
        model = ServiceRegistration
        fields = ['service_name', 'service_amount', 'bank_account', 'details']
        widgets = {
            'service_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'id': 'id_service_name',
                'readonly': True
            }),
            'bank_account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'details': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'جزئیات خدمت... (اختیاری)'
            }),
        }


class CostBaseInfoForm(forms.ModelForm):
    class Meta:
        model = CostBaseInfo
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
            }),
        }


class CostRegistrationForm(forms.ModelForm):
    cost_amount = IntegerDecimalField(
        label='مبلغ هزینه (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '0',
            'id': 'cost_amount',
            'oninput': r"this.value=this.value.replace(/[^\d]/g,'');this.value=this.value.replace(/\B(?=(\d{3})+(?!\d))/g,',');"
        })
    )

    class Meta:
        model = CostRegistration
        fields = ['cost_name', 'cost_amount', 'bank_account', 'details']
        widgets = {
            'cost_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'عنوان هزینه'
            }),
            'bank_account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'details': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'توضیحات (اختیاری)'
            }),
        }


class BankAccountForm(forms.ModelForm):
    BANK_CHOICES = [
        ('بانک ملی ایران', 'بانک ملی ایران'),
        ('بانک صادرات ایران', 'بانک صادرات ایران'),
        ('بانک ملت', 'بانک ملت'),
        ('بانک تجارت', 'بانک تجارت'),
        ('بانک سپه', 'بانک سپه'),
        ('بانک کشاورزی', 'بانک کشاورزی'),
        ('بانک مسکن', 'بانک مسکن'),
        ('بانک رفاه کارگران', 'بانک رفاه کارگران'),
        ('بانک توسعه تعاون', 'بانک توسعه تعاون'),
        ('بانک صنعت و معدن', 'بانک صنعت و معدن'),
        ('بانک توسعه صادرات ایران', 'بانک توسعه صادرات ایران'),
        ('بانک پاسارگاد', 'بانک پاسارگاد'),
        ('بانک پارسیان', 'بانک پارسیان'),
        ('بانک اقتصاد نوین', 'بانک اقتصاد نوین'),
        ('بانک سامان', 'بانک سامان'),
        ('بانک کارآفرین', 'بانک کارآفرین'),
        ('بانک سینا', 'بانک سینا'),
        ('بانک شهری', 'بانک شهر'),
        ('بانک دی', 'بانک دی'),
        ('بانک مهر اقتصاد', 'بانک مهر اقتصاد'),
        ('بانک ایران زمین', 'بانک ایران زمین'),
        ('بانک گردشگری', 'بانک گردشگری'),
        ('بانک خاورمیانه', 'بانک خاورمیانه'),
        ('بانک قرض‌الحسنه مهر ایران', 'بانک قرض‌الحسنه مهر ایران'),
        ('بانک قرض‌الحسنه رسالت', 'بانک قرض‌الحسنه رسالت'),
        ('مؤسسه اعتباری ملل', 'مؤسسه اعتباری ملل'),
        ('مؤسسه اعتباری نور', 'مؤسسه اعتباری نور'),
        ('مؤسسه اعتباری کوثر', 'مؤسسه اعتباری کوثر'),
        ('صندوق قرض‌الحسنه امید', 'صندوق قرض‌الحسنه امید'),
        ('صندوق قرض‌الحسنه امام رضا', 'صندوق قرض‌الحسنه امام رضا'),
        ('صندوق قرض‌الحسنه قرآن و عترت', 'صندوق قرض‌الحسنه قرآن و عترت'),
        ('سایر', 'سایر'),
    ]

    bank_name = forms.ChoiceField(
        choices=BANK_CHOICES,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
        })
    )
    initial_balance = IntegerDecimalField(
        label='موجودی اولیه (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '0',
            'oninput': "this.value=this.value.replace(/[^\\d]/g,'');this.value=this.value.replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');"
        })
    )

    class Meta:
        model = BankAccount
        fields = ['bank_name','account_name','account_number','card_number','iban','card_pin','card_cvv2','card_expiry','card_second_password','ebank_username','ebank_password','sms_phone','initial_balance','is_active']
        widgets = {
            # bank_name is overridden by ChoiceField widget in form definition
            'account_name': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl'}),
            'account_number': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','inputmode':'numeric'}),
            'card_number': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','maxlength':'19','inputmode':'numeric'}),
            'iban': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','maxlength':'26'}),
            'card_pin': forms.PasswordInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','autocomplete':'new-password'}),
            'card_cvv2': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','maxlength':'4','inputmode':'numeric'}),
            'card_expiry': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','placeholder':'MM/YY','maxlength':'5','inputmode':'numeric'}),
            'card_second_password': forms.PasswordInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','autocomplete':'new-password'}),
            'ebank_username': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl'}),
            'ebank_password': forms.PasswordInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','autocomplete':'new-password'}),
            'sms_phone': forms.TextInput(attrs={'class':'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl','inputmode':'numeric','maxlength':'11'}),
            'is_active': forms.CheckboxInput(attrs={'class':'w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded'})
        }

    # Server-side validations and normalizations
    def clean_card_number(self):
        value = (self.cleaned_data.get('card_number') or '').replace(' ', '').replace('-', '')
        if value and (not value.isdigit() or len(value) != 16):
            raise forms.ValidationError('شماره کارت باید 16 رقم باشد.')
        return value

    def clean_card_cvv2(self):
        value = (self.cleaned_data.get('card_cvv2') or '').strip()
        if value and (not value.isdigit() or len(value) not in (3, 4)):
            raise forms.ValidationError('CVV2 باید 3 یا 4 رقم باشد.')
        return value

    def clean_card_expiry(self):
        value = (self.cleaned_data.get('card_expiry') or '').strip()
        if not value:
            return value

        import re

        # Normalize Persian/Arabic digits to ASCII
        persian_digits = '۰۱۲۳۴۵۶۷۸۹'
        arabic_digits = '٠١٢٣٤٥٦٧٨٩'
        trans_table = {}
        for i, d in enumerate(persian_digits):
            trans_table[ord(d)] = ord(str(i))
        for i, d in enumerate(arabic_digits):
            trans_table[ord(d)] = ord(str(i))
        value = value.translate(trans_table)

        # Normalize separators and remove spaces
        value = value.replace(' ', '')
        value = value.replace('٫', '/').replace('،', '/').replace('／', '/').replace('⁄', '/').replace('\\', '/')

        # Accept formats MM/YY or MMYY → convert MMYY to MM/YY
        if re.fullmatch(r"^(0[1-9]|1[0-2])\d{2}$", value):
            value = value[:2] + '/' + value[2:]

        # Accept YYYY/MM or MM/YYYY (e.g., 1404/02 or 02/1404) → convert to MM/YY
        # YYYY/MM
        m = re.fullmatch(r"^(13|14)\d{2}\/(0[1-9]|1[0-2])$", value)
        if m:
            year = value[:4]
            month = value[-2:]
            yy = year[-2:]
            value = f"{month}/{yy}"
        # MM/YYYY
        m = re.fullmatch(r"^(0[1-9]|1[0-2])\/(13|14)\d{2}$", value)
        if m:
            month = value[:2]
            year = value[-4:]
            yy = year[-2:]
            value = f"{month}/{yy}"

        if not re.fullmatch(r"^(0[1-9]|1[0-2])\/\d{2}$", value):
            raise forms.ValidationError('فرمت تاریخ انقضا صحیح نیست (MM/YY).')

        return value

    def clean_iban(self):
        value = (self.cleaned_data.get('iban') or '').strip().upper().replace('IR', '')
        if value and not value.isalnum():
            raise forms.ValidationError('شبا باید فقط شامل حروف و اعداد باشد.')
        if value and not (24 <= len(value) <= 26):
            raise forms.ValidationError('طول شبا صحیح نیست.')
        return value

    def clean_sms_phone(self):
        value = (self.cleaned_data.get('sms_phone') or '').strip()
        if value and (not value.isdigit() or len(value) != 11 or not value.startswith('09')):
            raise forms.ValidationError('شماره همراه نامعتبر است.')
        return value

    def clean_initial_balance(self):
        value = self.cleaned_data.get('initial_balance')
        # IntegerDecimalField already yields Decimal, ensure non-negative
        if value is not None and value < 0:
            raise forms.ValidationError('موجودی اولیه نمی‌تواند منفی باشد.')
        return value


class AlertSettingsForm(forms.ModelForm):
    """فرم تنظیمات اعلان اظهارنامه عملکرد و ارزش افزوده"""
    
    # اظهارنامه عملکرد
    declaration_deadline = forms.CharField(
        label='آخرین مهلت ارسال اظهارنامه عملکرد',
        max_length=10,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '1404/07/29',
            'id': 'declaration_deadline'
        }),
        help_text='فرمت: YYYY/MM/DD (مثال: 1404/07/29)'
    )
    
    alert_days_before = forms.IntegerField(
        label='تعداد روز قبل از مهلت (عملکرد)',
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '7',
            'min': '0',
            'max': '365'
        }),
        help_text='چند روز قبل از مهلت، اعلان نمایش داده شود'
    )
    
    is_active = forms.BooleanField(
        label='فعال (عملکرد)',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
        })
    )
    
    # اظهارنامه ارزش افزوده
    vat_declaration_deadline = forms.CharField(
        label='آخرین مهلت ارسال اظهارنامه ارزش افزوده',
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '1404/07/29',
            'id': 'vat_declaration_deadline'
        }),
        help_text='فرمت: YYYY/MM/DD (مثال: 1404/07/29)'
    )
    
    vat_alert_days_before = forms.IntegerField(
        label='تعداد روز قبل از مهلت (ارزش افزوده)',
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '7',
            'min': '0',
            'max': '365'
        }),
        help_text='چند روز قبل از مهلت، اعلان نمایش داده شود'
    )
    
    vat_is_active = forms.BooleanField(
        label='فعال (ارزش افزوده)',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'w-5 h-5 text-green-600 bg-gray-100 border-gray-300 rounded focus:ring-green-500 dark:focus:ring-green-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
        })
    )
    
    class Meta:
        model = AlertSettings
        fields = ['declaration_deadline', 'alert_days_before', 'is_active', 
                  'vat_declaration_deadline', 'vat_alert_days_before', 'vat_is_active']
    
    def clean_declaration_deadline(self):
        value = self.cleaned_data.get('declaration_deadline')
        if not value:
            raise forms.ValidationError('تاریخ مهلت الزامی است.')
        
        # اعتبارسنجی فرمت تاریخ شمسی
        import re
        if not re.match(r'^\d{4}/\d{2}/\d{2}$', value):
            raise forms.ValidationError('فرمت تاریخ صحیح نیست. از فرمت YYYY/MM/DD استفاده کنید.')
        
        return value
    
    def clean_vat_declaration_deadline(self):
        value = self.cleaned_data.get('vat_declaration_deadline')
        if value:
            # اعتبارسنجی فرمت تاریخ شمسی
            import re
            if not re.match(r'^\d{4}/\d{2}/\d{2}$', value):
                raise forms.ValidationError('فرمت تاریخ صحیح نیست. از فرمت YYYY/MM/DD استفاده کنید.')
        return value
    
    def clean_alert_days_before(self):
        value = self.cleaned_data.get('alert_days_before')
        if value is None:
            raise forms.ValidationError('تعداد روز الزامی است.')
        
        if value < 0:
            raise forms.ValidationError('تعداد روز نمی‌تواند منفی باشد.')
        
        if value > 365:
            raise forms.ValidationError('تعداد روز نمی‌تواند بیشتر از 365 باشد.')
        
        return value


class LoginForm(AuthenticationForm):
    """فرم لاگین"""
    username = forms.CharField(
        label='نام کاربری',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'نام کاربری',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'رمز عبور'
        })
    )
    
    error_messages = {
        'invalid_login': 'نام کاربری یا رمز عبور اشتباه است.',
        'inactive': 'حساب کاربری شما غیرفعال است.',
    }


class UserCreateForm(UserCreationForm):
    """فرم ایجاد کاربر جدید"""
    first_name = forms.CharField(
        label='نام',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'نام'
        })
    )
    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'نام خانوادگی'
        })
    )
    email = forms.EmailField(
        label='ایمیل',
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'email@example.com'
        })
    )
    
    groups = forms.ModelMultipleChoiceField(
        label='گروه‌های کاربری',
        queryset=Group.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'space-y-2'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser', 'groups']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نام کاربری'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'is_staff': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'is_superuser': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'رمز عبور'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'تکرار رمز عبور'
        })
        self.fields['password1'].label = 'رمز عبور'
        self.fields['password2'].label = 'تکرار رمز عبور'


class UserUpdateForm(forms.ModelForm):
    """فرم ویرایش کاربر"""
    password1 = forms.CharField(
        label='رمز عبور جدید',
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'خالی بگذارید اگر نمی‌خواهید تغییر کند'
        })
    )
    password2 = forms.CharField(
        label='تکرار رمز عبور جدید',
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': 'تکرار رمز عبور'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'is_active', 'is_staff', 'is_superuser', 'groups']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'is_staff': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'is_superuser': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
            'groups': forms.CheckboxSelectMultiple(attrs={
                'class': 'space-y-2'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 or password2:
            if password1 != password2:
                raise ValidationError('رمزهای عبور مطابقت ندارند.')
            try:
                validate_password(password1)
            except ValidationError as e:
                raise ValidationError(e.messages)
        
        return cleaned_data


class UserProfileForm(forms.ModelForm):
    """فرم پروفایل کاربر"""
    # فیلد plain_password حذف شده - دیگر رمز عبور به صورت plain text ذخیره نمی‌شود
    
    class Meta:
        model = UserProfile
        fields = ['phone', 'national_id', 'address']  # plain_password حذف شده
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': '09xxxxxxxxx',
                'maxlength': '11'
            }),
            'national_id': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'کد ملی (10 رقم)',
                'maxlength': '10'
            }),
            'address': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 3,
                'placeholder': 'آدرس'
            }),
        }


class GroupForm(forms.ModelForm):
    """فرم گروه کاربری"""
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'permission-checkbox'
        }),
        required=False,
        label='دسترسی‌ها'
    )
    
    class Meta:
        model = Group
        fields = ['name', 'permissions']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نام گروه'
            }),
        }


# سیستم کمیسیون و حقوق
class ServiceTypeForm(forms.ModelForm):
    """فرم نوع خدمت"""
    class Meta:
        model = ServiceType
        fields = ['category', 'taxpayer', 'service_definition', 'description', 'is_active']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'onchange': 'handleCategoryChange(this.value)'
            }),
            'taxpayer': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'service_definition': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 3,
                'placeholder': 'توضیح'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # افزودن گزینه "همه" به ابتدای لیست
        self.fields['taxpayer'].empty_label = "همه مودیان"
        self.fields['service_definition'].empty_label = "همه خدمات"


class UserCommissionForm(forms.ModelForm):
    """فرم کمیسیون کاربر"""
    # Override model DateFields as CharFields to accept Jalali strings, then parse in cleaners
    effective_from = forms.CharField(
        label='تاریخ شروع اثر',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '1403/01/01',
            'id': 'effective_from'
        })
    )
    effective_to = forms.CharField(
        label='تاریخ پایان اثر',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'placeholder': '1403/12/29',
            'id': 'effective_to'
        })
    )
    class Meta:
        model = UserCommission
        fields = ['user', 'service_type', 'commission_percentage', 'effective_from', 'effective_to', 'notes', 'is_active']
        widgets = {
            'user': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'service_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'commission_percentage': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'step': '0.01',
                'placeholder': '0.00',
                'min': '0',
                'max': '100'
            }),
            # effective_from/effective_to are overridden above as CharFields
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 3,
                'placeholder': 'یادداشت'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
        }

    def _parse_jalali_date(self, value: str):
        if not value:
            return None
        s = str(value).strip()
        date_part = s.split(' ')[0]
        # normalize Persian digits to ASCII
        persian_digits = '۰۱۲۳۴۵۶۷۸۹'
        trans = {ord(d): ord(str(i)) for i, d in enumerate(persian_digits)}
        date_part = date_part.translate(trans)
        if '/' in date_part:
            try:
                import jdatetime
                jy, jm, jd = map(int, date_part.split('/'))
                return jdatetime.date(jy, jm, jd).togregorian()
            except Exception:
                raise forms.ValidationError('فرمت تاریخ نامعتبر است. نمونه صحیح: 1403/01/01')
        return None

    def clean_effective_from(self):
        from datetime import date as _date
        value = self.cleaned_data.get('effective_from') or self.data.get('effective_from')
        if isinstance(value, _date):
            return value
        parsed = self._parse_jalali_date(value)
        if parsed:
            return parsed
        raise forms.ValidationError('فرمت تاریخ نامعتبر است. نمونه صحیح: 1403/01/01')

    def clean_effective_to(self):
        from datetime import date as _date
        value = self.cleaned_data.get('effective_to') or self.data.get('effective_to')
        if not value:
            return None
        if isinstance(value, _date):
            return value
        parsed = self._parse_jalali_date(value)
        if parsed:
            return parsed
        raise forms.ValidationError('فرمت تاریخ نامعتبر است. نمونه صحیح: 1403/12/29')


class WaybillCustomerForm(forms.ModelForm):
    """فرم اطلاعات مشتریان باربرگ"""
    first_performance_liters = forms.DecimalField(
        label='لیتراژ عملکرد اول',
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'step': '0.01',
            'placeholder': '0.00'
        })
    )
    
    second_performance_liters = forms.DecimalField(
        label='لیتراژ عملکرد دوم',
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'step': '0.01',
            'placeholder': '0.00'
        })
    )
    
    class Meta:
        model = WaybillCustomer
        fields = ['owner_full_name', 'owner_national_id', 'driver_full_name', 'driver_national_id', 
                  'driver_phone', 'driver_password', 'first_performance_liters', 'second_performance_liters', 'is_active']
        widgets = {
            'owner_full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نام و نام خانوادگی مالک'
            }),
            'owner_national_id': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'کد ملی مالک (10 رقم)',
                'maxlength': '10'
            }),
            'driver_full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نام و نام خانوادگی راننده'
            }),
            'driver_national_id': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'کد ملی راننده (10 رقم)',
                'maxlength': '10'
            }),
            'driver_phone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': '09xxxxxxxxx',
                'maxlength': '11'
            }),
            'driver_password': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'رمز عبور'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600'
            }),
        }


class WaybillForm(forms.ModelForm):
    """فرم مدیریت باربرگ"""
    service_amount = IntegerDecimalField(
        label='مبلغ خدمت (ریال)',
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'id': 'service_amount',
            'placeholder': '0'
        })
    )
    
    weight = forms.DecimalField(
        label='وزن (کیلوگرم)',
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
            'step': '0.01',
            'placeholder': '0.00'
        })
    )
    
    class Meta:
        model = Waybill
        fields = ['taxpayer', 'waybill_number', 'origin', 'destination', 'cargo_description', 'weight', 'service_amount', 'status', 'bank_account', 'driver_name', 'vehicle_plate', 'notes']
        widgets = {
            'taxpayer': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'waybill_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'شماره باربرگ'
            }),
            'origin': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'مبدأ'
            }),
            'destination': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'مقصد'
            }),
            'cargo_description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 3,
                'placeholder': 'شرح محموله...'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'bank_account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200'
            }),
            'driver_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'نام راننده'
            }),
            'vehicle_plate': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 pr-10 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200',
                'placeholder': 'پلاک خودرو'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 transition-all duration-200 resize-none',
                'rows': 4,
                'placeholder': 'یادداشت‌ها و توضیحات اضافی...'
            }),
        }

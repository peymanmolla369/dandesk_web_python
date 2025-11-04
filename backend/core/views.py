from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import User, Group, Permission
from django.db.models import Count, Sum, Q
from django.db import models
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_http_methods
import logging
from .models import (
    Taxpayer, PerformanceDeclaration, VATDeclaration, VATPayment,
    Objection, DeclarationAppointment, BaseInfo, ServiceDefinition,
    ServiceRegistration, ServicePayment, PerformancePayment,
    CostBaseInfo, CostRegistration, CostPayment, BankAccount, Waybill, WaybillPayment, WaybillCustomer, UserProfile,
    ServiceType, UserCommission, UserSalary, SalaryPaymentDetail, SalaryPayment, ProfitLossReport
)
from .forms import TaxpayerForm, PerformanceDeclarationForm, VATDeclarationForm, BaseInfoForm, ServiceRegistrationForm, CostBaseInfoForm, CostRegistrationForm, BankAccountForm, WaybillForm, WaybillCustomerForm, LoginForm, UserCreateForm, UserUpdateForm, UserProfileForm, GroupForm, ServiceTypeForm, UserCommissionForm
import jdatetime
from datetime import datetime
from openpyxl import load_workbook
import os

# Logger برای امنیت
security_logger = logging.getLogger('core.security')


# Authentication Views
class LoginView(TemplateView):
    """صفحه لاگین"""
    template_name = 'core/login.html'
    
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return super().get(request, *args, **kwargs)
    
    def post(self, request, *args, **kwargs):
        form = LoginForm(data=request.POST)
        
        # دریافت IP کاربر برای لاگ
        ip_address = request.META.get('REMOTE_ADDR', 'unknown')
        if 'HTTP_X_FORWARDED_FOR' in request.META:
            ip_address = request.META['HTTP_X_FORWARDED_FOR'].split(',')[0].strip()
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    # لاگ موفقیت‌آمیز لاگین
                    security_logger.info(
                        f"Successful login: user={username}, IP={ip_address}"
                    )
                    messages.success(request, f'خوش آمدید {user.get_full_name() or user.username}!')
                    next_url = request.GET.get('next', 'dashboard')
                    # بررسی امنیت next_url
                    if next_url.startswith('//') or next_url.startswith('http'):
                        security_logger.warning(
                            f"Potentially unsafe redirect attempt: {next_url} from {ip_address}"
                        )
                        next_url = 'dashboard'
                    return redirect(next_url)
                else:
                    # لاگ تلاش لاگین با حساب غیرفعال
                    security_logger.warning(
                        f"Login attempt with inactive account: user={username}, IP={ip_address}"
                    )
                    messages.error(request, 'حساب کاربری شما غیرفعال است.')
            else:
                # لاگ تلاش ناموفق لاگین
                security_logger.warning(
                    f"Failed login attempt: user={username}, IP={ip_address}"
                )
                messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
        else:
            messages.error(request, 'لطفاً اطلاعات را به درستی وارد کنید.')
        
        context = self.get_context_data(**kwargs)
        context['form'] = form
        return self.render_to_response(context)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if 'form' not in context:
            context['form'] = LoginForm()
        return context


@require_http_methods(["POST"])
def logout_view(request):
    """خروج از سیستم"""
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید.')
    return redirect('login')


class DashboardView(LoginRequiredMixin, TemplateView):
    """داشبورد اصلی"""
    template_name = 'core/dashboard.html'
    login_url = '/login/'
    # Dashboard accessible to all logged-in users

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['taxpayers_count'] = Taxpayer.objects.count()
        context['performance_declarations_count'] = PerformanceDeclaration.objects.count()
        context['vat_declarations_count'] = VATDeclaration.objects.count()
        context['objections_count'] = Objection.objects.count()
        context['appointments_count'] = DeclarationAppointment.objects.count()
        context['services_count'] = ServiceRegistration.objects.filter(active=True).count()
        
        # Recent data
        context['recent_taxpayers'] = Taxpayer.objects.all()[:5]
        context['recent_performance'] = PerformanceDeclaration.objects.all()[:5]
        context['recent_vat'] = VATDeclaration.objects.all()[:5]
        context['pending_objections'] = Objection.objects.filter(status='pending')[:5]
        
        # Alert for overdue performance declarations
        from .models import AlertSettings
        alert_settings = AlertSettings.get_settings()
        
        context['alert_settings'] = alert_settings
        context['overdue_taxpayers'] = []
        context['overdue_vat_taxpayers'] = []
        context['alert_active'] = False
        context['vat_alert_active'] = False
        
        # تاریخ امروز برای استفاده در هر دو بخش
        from datetime import timedelta
        today = datetime.now().date()
        
        # اعلان اظهارنامه عملکرد
        if alert_settings.is_active:
            # محاسبه مودیانی که اظهارنامه ارسال نکرده‌اند
            try:
                # تبدیل تاریخ شمسی به میلادی
                deadline_parts = alert_settings.declaration_deadline.split('/')
                if len(deadline_parts) == 3:
                    year, month, day = map(int, deadline_parts)
                    deadline_jalali = jdatetime.date(year, month, day)
                    deadline_gregorian = deadline_jalali.togregorian()
                    
                    # محاسبه تاریخ اعلان (چند روز قبل از مهلت)
                    alert_date = deadline_gregorian - timedelta(days=alert_settings.alert_days_before)
                    
                    # اگر زمان اعلان رسیده باشد و مهلت هنوز تمام نشده باشد
                    if today >= alert_date and today <= deadline_gregorian:
                        # پیدا کردن مودیانی که اظهارنامه ارسال نکرده‌اند
                        all_taxpayers = Taxpayer.objects.all()
                        overdue_taxpayers = []
                        
                        for taxpayer in all_taxpayers:
                            # بررسی اینکه آیا این مودی اظهارنامه برای این دوره ارسال کرده یا نه
                            has_declaration = PerformanceDeclaration.objects.filter(
                                taxpayer=taxpayer,
                                status='submitted'
                            ).exists()
                            
                            if not has_declaration:
                                overdue_taxpayers.append({
                                    'taxpayer': taxpayer,
                                    'days_remaining': (deadline_gregorian - today).days
                                })
                        
                        context['overdue_taxpayers'] = overdue_taxpayers
                        context['alert_active'] = True
                        context['deadline_date'] = alert_settings.declaration_deadline
                        context['days_to_deadline'] = (deadline_gregorian - today).days
            except Exception as e:
                print(f"Error calculating overdue taxpayers: {e}")
        
        # اعلان اظهارنامه ارزش افزوده
        context['vat_alert_active'] = False
        if alert_settings.vat_is_active and alert_settings.vat_declaration_deadline:
            try:
                # تبدیل تاریخ شمسی به میلادی
                vat_deadline_parts = alert_settings.vat_declaration_deadline.strip().split('/')
                if len(vat_deadline_parts) == 3:
                    year, month, day = map(int, vat_deadline_parts)
                    vat_deadline_jalali = jdatetime.date(year, month, day)
                    vat_deadline_gregorian = vat_deadline_jalali.togregorian()
                    
                    # محاسبه تاریخ اعلان (چند روز قبل از مهلت)
                    vat_alert_date = vat_deadline_gregorian - timedelta(days=alert_settings.vat_alert_days_before)
                    
                    # اگر زمان اعلان رسیده باشد و مهلت هنوز تمام نشده باشد
                    if today >= vat_alert_date and today <= vat_deadline_gregorian:
                        # پیدا کردن مودیانی که اظهارنامه ارزش افزوده ارسال نکرده‌اند
                        all_taxpayers = Taxpayer.objects.all()
                        overdue_vat_taxpayers = []
                        
                        for taxpayer in all_taxpayers:
                            # بررسی اینکه آیا این مودی اظهارنامه ارزش افزوده برای این دوره ارسال کرده یا نه
                            has_vat_declaration = VATDeclaration.objects.filter(
                                taxpayer=taxpayer,
                                status='submitted'
                            ).exists()
                            
                            if not has_vat_declaration:
                                overdue_vat_taxpayers.append({
                                    'taxpayer': taxpayer,
                                    'days_remaining': (vat_deadline_gregorian - today).days
                                })
                        
                        # همیشه vat_alert_active را تنظیم می‌کنیم اگر زمان اعلان رسیده باشد
                        context['overdue_vat_taxpayers'] = overdue_vat_taxpayers
                        context['vat_alert_active'] = True
                        context['vat_deadline_date'] = alert_settings.vat_declaration_deadline
                        context['vat_days_to_deadline'] = (vat_deadline_gregorian - today).days
            except Exception as e:
                print(f"Error calculating overdue VAT taxpayers: {e}")
                import traceback
                traceback.print_exc()
        
        return context


# Taxpayer CRUD Views
class TaxpayerListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست مودیان"""
    permission_required = 'core.view_taxpayer'
    model = Taxpayer
    template_name = 'core/taxpayer_list.html'
    context_object_name = 'taxpayers'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Search functionality
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(national_id__icontains=search) |
                Q(registration_no__icontains=search) |
                Q(economic_username__icontains=search) |
                Q(economic_code__icontains=search) |
                Q(vat_username__icontains=search)
            )
        
        # Person type filter
        person_type = self.request.GET.get('person_type')
        if person_type:
            queryset = queryset.filter(person_type=person_type)
        
        # VAT status filter
        vat_status = self.request.GET.get('vat_status')
        if vat_status == 'vat_subject':
            queryset = queryset.filter(is_vat_subject=True)
        elif vat_status == 'not_vat_subject':
            queryset = queryset.filter(is_vat_subject=False)
        
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # محاسبه آمار از تمام مودیان (بدون فیلتر)
        all_taxpayers = Taxpayer.objects.all()
        
        context['total_count'] = all_taxpayers.count()
        context['real_count'] = all_taxpayers.filter(person_type='real').count()
        context['legal_count'] = all_taxpayers.filter(person_type='legal').count()
        context['vat_count'] = all_taxpayers.filter(is_vat_subject=True).count()
        
        return context


class TaxpayerDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """جزئیات مودی"""
    permission_required = 'core.view_taxpayer'
    model = Taxpayer
    template_name = 'core/taxpayer_detail.html'
    context_object_name = 'taxpayer'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        taxpayer = self.object
        context['performance_declarations'] = PerformanceDeclaration.objects.filter(taxpayer=taxpayer)
        context['vat_declarations'] = VATDeclaration.objects.filter(taxpayer=taxpayer)
        context['objections'] = Objection.objects.filter(taxpayer=taxpayer)
        context['appointments'] = DeclarationAppointment.objects.filter(taxpayer=taxpayer)
        context['services'] = ServiceRegistration.objects.filter(taxpayer=taxpayer)
        return context


class TaxpayerCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد مودی جدید"""
    permission_required = 'core.add_taxpayer'
    model = Taxpayer
    form_class = TaxpayerForm
    template_name = 'core/taxpayer_form.html'
    success_url = reverse_lazy('taxpayer_list')
    login_url = '/login/'

    def form_valid(self, form):
        messages.success(self.request, 'مودی با موفقیت ایجاد شد.')
        return super().form_valid(form)


class TaxpayerUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش مودی"""
    permission_required = 'core.change_taxpayer'
    model = Taxpayer
    form_class = TaxpayerForm
    template_name = 'core/taxpayer_form.html'
    success_url = reverse_lazy('taxpayer_list')
    login_url = '/login/'

    def form_valid(self, form):
        messages.success(self.request, 'مودی با موفقیت ویرایش شد.')
        return super().form_valid(form)


class TaxpayerDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف مودی"""
    permission_required = 'core.delete_taxpayer'
    model = Taxpayer
    template_name = 'core/taxpayer_confirm_delete.html'
    success_url = reverse_lazy('taxpayer_list')
    login_url = '/login/'

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'مودی با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class TaxpayerImportView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """ایمپورت مودیان از فایل Excel"""
    permission_required = 'core.add_taxpayer'
    login_url = '/login/'
    template_name = 'core/taxpayer_import.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        if 'excel_file' not in request.FILES:
            messages.error(request, 'لطفاً فایل Excel را انتخاب کنید.')
            return render(request, self.template_name)

        excel_file = request.FILES['excel_file']
        
        # بررسی فرمت فایل
        if not excel_file.name.endswith(('.xlsx', '.xls')):
            messages.error(request, 'فقط فایل‌های Excel (.xlsx, .xls) قابل قبول است.')
            return render(request, self.template_name)

        try:
            # بارگذاری فایل Excel
            wb = load_workbook(excel_file, data_only=True)
            ws = wb.active

            imported_count = 0
            updated_count = 0
            error_count = 0
            errors = []

            digit_translation = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

            def normalize_phone_value(value):
                """نرمال‌سازی شماره تلفن برای جلوگیری از حذف صفر ابتدایی و تبدیل ارقام فارسی"""
                if value in (None, ''):
                    return ''

                # اگر مقدار عددی باشد (int یا float) آن را به رشته بدون اعشار تبدیل می‌کنیم
                if isinstance(value, (int, float)):
                    try:
                        value = int(value)
                    except (ValueError, TypeError):
                        value = str(value)

                raw = str(value).strip()
                if not raw:
                    return ''

                # تبدیل ارقام فارسی و عربی به انگلیسی
                raw = raw.translate(digit_translation)

                # حذف تمامی کاراکترهای غیر عددی
                raw = ''.join(ch for ch in raw if ch.isdigit())

                if not raw:
                    return ''

                # اگر به صورت 98 یا 0098 وارد شده باشد، به 0 تبدیل شود
                if raw.startswith('0098') and len(raw) > 4:
                    raw = raw[4:]
                if raw.startswith('98') and len(raw) > 2:
                    raw = raw[2:]

                # اگر طول 10 رقم بود و با صفر شروع نمی‌شد، صفر را اضافه می‌کنیم
                if len(raw) == 10 and not raw.startswith('0'):
                    raw = '0' + raw

                # اطمینان از طول حداکثر 11 رقم (شماره موبایل ایران)
                if len(raw) > 11 and raw.startswith('0'):
                    raw = raw[:11]

                return raw

            # شروع از ردیف دوم (ردیف اول عنوان است)
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                try:
                    # اطمینان از اینکه row به اندازه کافی طول دارد
                    row_length = len(row)
                    
                    # تابع کمکی برای خواندن امن ستون‌ها
                    def safe_get(index, default=''):
                        if index >= row_length:
                            return default
                        value = row[index]
                        if value is None:
                            return default
                        # تبدیل به string
                        try:
                            value_str = str(value).strip()
                            # تبدیل 'None' به رشته خالی
                            if value_str.lower() in ['none', 'null', 'nan', '#n/a', '#n/an', '#ref!', '']:
                                return default
                            return value_str
                        except Exception:
                            return default
                    
                    # خواندن داده‌ها از ستون‌ها
                    # ستون A: نام و نام خانوادگی
                    name = safe_get(0, '')
                    
                    # ستون B: کدملی
                    national_id_raw = safe_get(1, '')
                    national_id = None
                    if national_id_raw:
                        national_id = ''.join(ch for ch in national_id_raw.translate(digit_translation) if ch.isdigit())
                        if not national_id:
                            national_id = None
                    
                    # ستون C: نام کاربری کد اقتصادی (economic_username)
                    economic_username = safe_get(2, '')
                    
                    # ستون D: پسورد اقتصادی (economic_password)
                    economic_password = safe_get(3, '')
                    
                    # ستون E: نام کاربری ارزش افزوده (vat_username)
                    vat_username = safe_get(4, '')
                    
                    # ستون F: پسورد ارزش افزوده (vat_password)
                    vat_password = safe_get(5, '')
                    
                    # ستون G: صنف (guild)
                    guild = safe_get(6, '')
                    
                    # ستون H: کد اقتصادی (economic_code)
                    economic_code = safe_get(7, '')
                    
                    # ستون I: توضیحات (notes) - اگر فیلد notes در مدل وجود ندارد، از address استفاده می‌کنیم
                    notes = safe_get(8, '')
                    
                    # ستون J: نام کاربری mytax (mytax_username)
                    mytax_username = safe_get(9, '')
                    
                    # ستون K: رمز عبور mytax (mytax_password)
                    mytax_password = safe_get(10, '')
                    
                    # ستون L: شماره تلفن همراه (phone)
                    phone = normalize_phone_value(row[11] if len(row) > 11 else None)
                    
                    # ستون M: مشمول ارزش افزوده (0 = False, 1 = True)
                    vat_value = row[12] if len(row) > 12 and row[12] is not None else 0
                    is_vat_subject = bool(int(vat_value)) if vat_value else False
                    
                    # ستون N: مشمول لیست حقوق (0 = False, 1 = True)
                    payroll_value = row[13] if len(row) > 13 and row[13] is not None else 0
                    is_payroll_subject = bool(int(payroll_value)) if payroll_value else False

                    # بررسی اینکه نام خالی نباشد
                    if not name:
                        error_count += 1
                        errors.append(f'ردیف {row_num}: نام و نام خانوادگی خالی است.')
                        continue

                    # بررسی اینکه مودی با این کدملی وجود دارد یا نه
                    taxpayer = None
                    if national_id:
                        try:
                            taxpayer = Taxpayer.objects.get(national_id=national_id)
                        except Taxpayer.DoesNotExist:
                            pass
                        except Taxpayer.MultipleObjectsReturned:
                            taxpayer = Taxpayer.objects.filter(national_id=national_id).first()

                    # تعیین نوع شخصیت بر اساس طول کد ملی یا وجود کد اقتصادی
                    person_type_value = 'legal' if (national_id and len(national_id) > 10) or economic_code else 'real'

                    if taxpayer:
                        # به‌روزرسانی مودی موجود
                        taxpayer.name = name
                        taxpayer.phone = phone
                        taxpayer.economic_username = economic_username
                        taxpayer.economic_password = economic_password
                        taxpayer.economic_code = economic_code
                        taxpayer.vat_username = vat_username
                        taxpayer.vat_password = vat_password
                        taxpayer.guild = guild
                        taxpayer.mytax_username = mytax_username
                        taxpayer.mytax_password = mytax_password
                        taxpayer.is_vat_subject = is_vat_subject
                        taxpayer.is_payroll_subject = is_payroll_subject
                        taxpayer.person_type = person_type_value
                        # اگر فیلد notes وجود دارد، آن را set می‌کنیم، وگرنه از address استفاده می‌کنیم
                        if hasattr(taxpayer, 'notes'):
                            taxpayer.notes = notes
                        else:
                            taxpayer.address = notes  # از address به عنوان notes استفاده می‌کنیم
                        taxpayer.save()
                        updated_count += 1
                    else:
                        # ایجاد مودی جدید
                        # برای registration_no از economic_code استفاده می‌کنیم اگر وجود داشته باشد
                        registration_no = economic_code if economic_code else ''
                        
                        taxpayer = Taxpayer.objects.create(
                            name=name,
                            national_id=national_id,
                            registration_no=registration_no,
                            phone=phone,
                            email='',  # فیلد اختیاری
                            address=notes,  # توضیحات را در address ذخیره می‌کنیم
                            guild=guild,
                            mytax_username=mytax_username,
                            mytax_password=mytax_password,
                            economic_username=economic_username,
                            economic_password=economic_password,
                            economic_code=economic_code,
                            vat_username=vat_username,
                            vat_password=vat_password,
                            is_vat_subject=is_vat_subject,
                            is_payroll_subject=is_payroll_subject,
                            person_type=person_type_value,
                        )
                        imported_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f'ردیف {row_num}: خطا - {str(e)}')
                    continue

            # نمایش نتایج
            if imported_count > 0:
                messages.success(request, f'{imported_count} مودی جدید با موفقیت اضافه شد.')
            if updated_count > 0:
                messages.info(request, f'{updated_count} مودی موجود به‌روزرسانی شد.')
            if error_count > 0:
                error_msg = f'{error_count} خطا رخ داد. '
                if len(errors) <= 10:
                    error_msg += ' '.join(errors)
                else:
                    error_msg += ' '.join(errors[:10]) + f' و {len(errors) - 10} خطای دیگر.'
                messages.warning(request, error_msg)

            return redirect('taxpayer_list')

        except Exception as e:
            messages.error(request, f'خطا در پردازش فایل Excel: {str(e)}')
            return render(request, self.template_name)


# Performance Declaration Views
class PerformanceDeclarationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_performancedeclaration'
    """لیست اظهارنامه‌های عملکرد"""
    model = PerformanceDeclaration
    template_name = 'core/performance_declaration_list.html'
    context_object_name = 'declarations'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().prefetch_related('payments', 'taxpayer')
        
        # Search in taxpayer name
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(taxpayer__name__icontains=search)
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by declaration type
        declaration_type = self.request.GET.get('declaration_type')
        if declaration_type:
            queryset = queryset.filter(declaration_type=declaration_type)
        
        # Filter by payment status
        payment_status = self.request.GET.get('payment_status')
        if payment_status == 'settled':
            # Find declarations with no remaining debt
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                submission_cost__lte=Sum('payments__amount')
            )
        elif payment_status == 'debtor':
            # Find declarations with remaining debt
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                submission_cost__gt=Sum('payments__amount')
            )
        
        return queryset.order_by('-submitted_at')


class PerformanceDeclarationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_performancedeclaration'
    """ایجاد اظهارنامه عملکرد"""
    model = PerformanceDeclaration
    form_class = PerformanceDeclarationForm
    template_name = 'core/performance_declaration_form.html'
    success_url = reverse_lazy('performance_declaration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add empty existing_payments for create mode
        context['existing_payments'] = []
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        
        # Convert accounts to JSON for JavaScript
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context

    def form_valid(self, form):
        # Handle Persian date conversion
        jalali_datetime = self.request.POST.get('submitted_at_jalali')
        if jalali_datetime:
            try:
                import jdatetime
                from datetime import datetime
                
                # Parse Persian datetime (format: 1403/01/01 12:30)
                parts = jalali_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                # Convert to Gregorian
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                
                # Set the submitted_at field
                form.instance.submitted_at = gregorian_dt
            except Exception as e:
                # Fallback to current datetime if conversion fails
                from django.utils import timezone
                form.instance.submitted_at = timezone.now()
        
        # Stamp creator
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        # Save the declaration first
        response = super().form_valid(form)
        
        # Handle dynamic payments
        self.save_dynamic_payments(form.instance)
        
        messages.success(self.request, 'اظهارنامه عملکرد با موفقیت ایجاد شد.')
        return response
    
    def save_dynamic_payments(self, declaration):
        """Save dynamic payments from form"""
        from .models import PerformancePayment
        from datetime import datetime
        
        print(f"Debug: POST data keys: {list(self.request.POST.keys())}")
        
        # Find all payment fields
        payment_fields = {}
        for key, value in self.request.POST.items():
            if key.startswith('payment_'):
                print(f"Debug: Found payment field: {key} = {value}")
                parts = key.split('_')
                if len(parts) >= 3:
                    index = parts[1]
                    # Join remaining parts to handle fields like "paid_at"
                    field = '_'.join(parts[2:])
                    
                    if index not in payment_fields:
                        payment_fields[index] = {}
                    payment_fields[index][field] = value
        
        print(f"Debug: Payment fields collected: {payment_fields}")
        
        # Create PerformancePayment objects
        for index, payment_data in payment_fields.items():
            print(f"Debug: Processing payment {index}: {payment_data}")
            if all(k in payment_data for k in ['amount', 'method', 'paid_at', 'bank_account']) and payment_data['amount'] and payment_data['method'] and payment_data['paid_at'] and payment_data['bank_account']:
                print(f"Debug: Valid payment data found for index {index}")
                try:
                    # Convert Persian datetime to Gregorian
                    import jdatetime
                    paid_at_str = payment_data['paid_at']
                    print(f"Debug: Converting datetime: {paid_at_str}")
                    
                    # Parse Persian datetime (format: 1403/01/01 12:00)
                    parts = paid_at_str.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']
                    
                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )
                    paid_at = persian_date.togregorian()
                    
                    payment = PerformancePayment.objects.create(
                        declaration=declaration,
                        amount=payment_data['amount'],
                        method=payment_data['method'],
                        paid_at=paid_at,
                        reference=payment_data.get('reference', ''),
                        note=payment_data.get('note', '')
                    )
                    # Assign bank account if provided
                    bank_id = payment_data.get('bank_account')
                    if bank_id:
                        try:
                            payment.bank_account_id = int(str(bank_id))
                            payment.save()
                        except Exception as e:
                            print(f"Warn: could not set bank account: {e}")
                    print(f"Debug: Payment created successfully: {payment.id}")
                except Exception as e:
                    print(f"Error saving payment: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
            else:
                print(f"Debug: Payment {index} missing required fields. Has: {list(payment_data.keys())}")


class PerformanceDeclarationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_performancedeclaration'
    """ویرایش اظهارنامه عملکرد"""
    model = PerformanceDeclaration
    form_class = PerformanceDeclarationForm
    template_name = 'core/performance_declaration_form.html'
    success_url = reverse_lazy('performance_declaration_list')

    def form_valid(self, form):
        # Handle Persian date conversion
        jalali_datetime = self.request.POST.get('submitted_at_jalali')
        if jalali_datetime:
            try:
                import jdatetime
                from datetime import datetime
                
                # Parse Persian datetime (format: 1403/01/01 12:30)
                parts = jalali_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                # Convert to Gregorian
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                
                # Set the submitted_at field
                form.instance.submitted_at = gregorian_dt
            except Exception as e:
                # Fallback to current datetime if conversion fails
                from django.utils import timezone
                form.instance.submitted_at = timezone.now()
        
        # Save the declaration first
        response = super().form_valid(form)
        
        # Handle dynamic payments (delete existing and create new ones)
        self.save_dynamic_payments(form.instance)
        
        messages.success(self.request, 'اظهارنامه عملکرد با موفقیت ویرایش شد.')
        return response
    
    def save_dynamic_payments(self, declaration):
        """Save dynamic payments from form"""
        from .models import PerformancePayment
        from datetime import datetime
        
        print(f"Debug UPDATE: POST data keys: {list(self.request.POST.keys())}")
        
        # Delete existing payments
        deleted_count = PerformancePayment.objects.filter(declaration=declaration).delete()
        print(f"Debug UPDATE: Deleted {deleted_count[0]} existing payments")
        
        # Find all payment fields
        payment_fields = {}
        for key, value in self.request.POST.items():
            if key.startswith('payment_'):
                print(f"Debug UPDATE: Found payment field: {key} = {value}")
                parts = key.split('_')
                if len(parts) >= 3:
                    index = parts[1]
                    # Join remaining parts to handle fields like "paid_at"
                    field = '_'.join(parts[2:])
                    
                    if index not in payment_fields:
                        payment_fields[index] = {}
                    payment_fields[index][field] = value
        
        print(f"Debug UPDATE: Payment fields collected: {payment_fields}")
        
        # Create PerformancePayment objects
        for index, payment_data in payment_fields.items():
            print(f"Debug UPDATE: Processing payment {index}: {payment_data}")
            if all(k in payment_data for k in ['amount', 'method', 'paid_at', 'bank_account']) and payment_data['amount'] and payment_data['method'] and payment_data['paid_at'] and payment_data['bank_account']:
                try:
                    # Convert Persian datetime to Gregorian
                    import jdatetime
                    paid_at_str = payment_data['paid_at']
                    print(f"Debug UPDATE: Converting datetime: {paid_at_str}")
                    
                    # Parse Persian datetime (format: 1403/01/01 12:00)
                    parts = paid_at_str.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']
                    
                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )
                    paid_at = persian_date.togregorian()
                    
                    payment = PerformancePayment.objects.create(
                        declaration=declaration,
                        amount=payment_data['amount'],
                        method=payment_data['method'],
                        paid_at=paid_at,
                        reference=payment_data.get('reference', ''),
                        note=payment_data.get('note', '')
                    )
                    # Assign bank account if provided
                    bank_id = payment_data.get('bank_account')
                    if bank_id:
                        try:
                            payment.bank_account_id = int(str(bank_id))
                            payment.save()
                        except Exception as e:
                            print(f"Warn: could not set bank account: {e}")
                    print(f"Debug UPDATE: Payment created successfully: {payment.id}")
                except Exception as e:
                    print(f"Error saving payment: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
            else:
                print(f"Debug UPDATE: Payment {index} missing required fields. Has: {list(payment_data.keys())}")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Convert submitted_at to Persian for display
        if self.object.submitted_at:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.submitted_at)
            context['submitted_at_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        
        # Add existing payments to context
        context['existing_payments'] = self.object.payments.all()
        print(f"Debug: Found {len(context['existing_payments'])} existing payments")
        for payment in context['existing_payments']:
            print(f"Payment: {payment.amount}, {payment.method}, {payment.paid_at}")
        
        # Add bank accounts to context
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        
        # Convert accounts to JSON for JavaScript
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context


class PerformanceDeclarationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_performancedeclaration'
    """حذف اظهارنامه عملکرد"""
    model = PerformanceDeclaration
    template_name = 'core/performance_declaration_confirm_delete.html'
    success_url = reverse_lazy('performance_declaration_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'اظهارنامه عملکرد با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# VAT Declaration Views
class VATDeclarationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_vatdeclaration'
    """لیست اظهارنامه‌های ارزش افزوده"""
    model = VATDeclaration
    template_name = 'core/vat_declaration_list.html'
    context_object_name = 'declarations'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().prefetch_related('payments', 'taxpayer')
        
        # Search functionality
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(taxpayer__name__icontains=search) |
                Q(taxpayer__national_id__icontains=search) |
                Q(period__icontains=search) |
                Q(fiscal_year__icontains=search)
            )
        
        # Status filter
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Fiscal year filter
        fiscal_year = self.request.GET.get('fiscal_year')
        if fiscal_year:
            queryset = queryset.filter(fiscal_year=fiscal_year)
        
        # Payment status filter
        payment_status = self.request.GET.get('payment_status')
        if payment_status == 'settled':
            # Find declarations where total payments >= submission_cost
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                total_payments__gte=models.F('submission_cost')
            )
        elif payment_status == 'debtor':
            # Find declarations where total payments < submission_cost
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                models.Q(total_payments__lt=models.F('submission_cost')) |
                models.Q(total_payments__isnull=True, submission_cost__gt=0)
            )
        
        return queryset.order_by('-submitted_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add statistics to context
        queryset = self.get_queryset()
        context['total_declarations'] = queryset.count()
        
        # Calculate payment statistics
        settled_count = 0
        debtor_count = 0
        total_debt = 0
        
        for declaration in queryset:
            total_paid = sum(float(payment.amount) for payment in declaration.payments.all())
            remaining = float(declaration.submission_cost) - total_paid
            if remaining > 0:
                debtor_count += 1
                total_debt += remaining
            else:
                settled_count += 1
        
        context['settled_count'] = settled_count
        context['debtor_count'] = debtor_count
        context['total_debt'] = total_debt
        
        return context


class VATDeclarationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_vatdeclaration'
    """ایجاد اظهارنامه ارزش افزوده"""
    model = VATDeclaration
    form_class = VATDeclarationForm
    template_name = 'core/vat_declaration_form.html'
    success_url = reverse_lazy('vat_declaration_list')

    def get_initial(self):
        initial = super().get_initial()
        # Default fiscal_year to current Persian year
        try:
            import jdatetime
            initial['fiscal_year'] = jdatetime.date.today().year
        except Exception:
            # Fallback: rough Persian year from Gregorian
            from datetime import date
            initial['fiscal_year'] = date.today().year - 621
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['existing_payments'] = []
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context

    def form_valid(self, form):
        # Handle Persian date conversion
        jalali_date = self.request.POST.get('submitted_at_jalali')
        if jalali_date:
            try:
                import jdatetime
                parts = jalali_date.split(' ')
                date_part = parts[0].split('/')
                time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']

                persian_date = jdatetime.datetime(
                    year=int(date_part[0]),
                    month=int(date_part[1]),
                    day=int(date_part[2]),
                    hour=int(time_part[0]),
                    minute=int(time_part[1])
                )
                form.instance.submitted_at = persian_date.togregorian()
            except Exception as e:
                print(f"Error converting Persian date: {e}")
                pass

        # Stamp creator
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        # Ensure status is submitted so it participates in salary calc
        form.instance.status = 'submitted'
        # Handle payments
        declaration = form.save()
        print(f"Declaration saved with ID: {declaration.id}")

        # Process payments
        payment_count = 0
        payments_created = 0

        while f'payment_{payment_count}_amount' in self.request.POST:
            amount = self.request.POST.get(f'payment_{payment_count}_amount')
            method = self.request.POST.get(f'payment_{payment_count}_method')
            paid_at = self.request.POST.get(f'payment_{payment_count}_paid_at')
            bank_id = self.request.POST.get(f'payment_{payment_count}_bank_account')

            print(f"Processing payment {payment_count}: amount={amount}, method={method}, paid_at={paid_at}, bank_id={bank_id}")

            if amount and method and paid_at and bank_id:
                try:
                    import jdatetime
                    parts = paid_at.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']

                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )

                    vp = VATPayment.objects.create(
                        declaration=declaration,
                        amount=amount.replace(',', ''),
                        method=method,
                        paid_at=persian_date.togregorian()
                    )
                    if bank_id:
                        try:
                            vp.bank_account_id = int(bank_id)
                            vp.save()
                            payments_created += 1
                            print(f"Payment {payment_count} created successfully with bank_id {bank_id}")
                        except Exception as e:
                            print(f"Error setting bank_id for payment {payment_count}: {e}")
                    else:
                        payments_created += 1
                        print(f"Payment {payment_count} created without bank_id")
                except Exception as e:
                    print(f"Error creating payment {payment_count}: {e}")
                    import traceback
                    traceback.print_exc()

            payment_count += 1

        print(f"Total payments processed: {payment_count}, created: {payments_created}")
        messages.success(self.request, 'اظهارنامه ارزش افزوده با موفقیت ایجاد شد.')
        return super().form_valid(form)


class VATDeclarationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_vatdeclaration'
    """ویرایش اظهارنامه ارزش افزوده"""
    model = VATDeclaration
    form_class = VATDeclarationForm
    template_name = 'core/vat_declaration_form.html'
    success_url = reverse_lazy('vat_declaration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object.submitted_at:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.submitted_at)
            context['submitted_at_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        context['existing_payments'] = self.object.payments.all()
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context

    def form_valid(self, form):
        # Handle Persian date conversion
        jalali_date = self.request.POST.get('submitted_at_jalali')
        if jalali_date:
            try:
                import jdatetime
                parts = jalali_date.split(' ')
                date_part = parts[0].split('/')
                time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']

                persian_date = jdatetime.datetime(
                    year=int(date_part[0]),
                    month=int(date_part[1]),
                    day=int(date_part[2]),
                    hour=int(time_part[0]),
                    minute=int(time_part[1])
                )
                form.instance.submitted_at = persian_date.togregorian()
            except:
                pass

        # Ensure status is submitted so it participates in salary calc
        if not form.instance.status:
            form.instance.status = 'submitted'
        # Save the declaration first
        response = super().form_valid(form)
        
        # Delete existing payments and create new ones
        declaration = form.instance
        declaration.payments.all().delete()
        
        # Process payments
        payment_count = 0
        while f'payment_{payment_count}_amount' in self.request.POST:
            amount = self.request.POST.get(f'payment_{payment_count}_amount')
            method = self.request.POST.get(f'payment_{payment_count}_method')
            paid_at = self.request.POST.get(f'payment_{payment_count}_paid_at')
            bank_id = self.request.POST.get(f'payment_{payment_count}_bank_account')
            
            if amount and method and paid_at and bank_id:
                try:
                    import jdatetime
                    parts = paid_at.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']
                    
                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )
                    
                    vp = VATPayment.objects.create(
                        declaration=declaration,
                        amount=amount.replace(',', ''),
                        method=method,
                        paid_at=persian_date.togregorian()
                    )
                    if bank_id:
                        try:
                            vp.bank_account_id = int(bank_id)
                            vp.save()
                        except Exception:
                            pass
                except:
                    pass
            
            payment_count += 1

        messages.success(self.request, 'اظهارنامه ارزش افزوده با موفقیت ویرایش شد.')
        return response

class VATDeclarationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_vatdeclaration'
    """حذف اظهارنامه ارزش افزوده"""
    model = VATDeclaration
    template_name = 'core/vat_declaration_confirm_delete.html'
    success_url = reverse_lazy('vat_declaration_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'اظهارنامه ارزش افزوده با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# Objection Views
class ObjectionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست اعتراضات"""
    permission_required = 'core.view_objection'
    model = Objection
    template_name = 'core/objection_list.html'
    context_object_name = 'objections'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class ObjectionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد اعتراض"""
    permission_required = 'core.add_objection'
    model = Objection
    template_name = 'core/objection_form.html'
    fields = ['taxpayer', 'declaration_type', 'declaration_id', 'text', 'status']
    success_url = reverse_lazy('objection_list')
    login_url = '/login/'

    def form_valid(self, form):
        messages.success(self.request, 'اعتراض با موفقیت ثبت شد.')
        return super().form_valid(form)


# Appointment Views
class AppointmentListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست نوبت‌های اظهارنامه"""
    permission_required = 'core.view_declarationappointment'
    model = DeclarationAppointment
    template_name = 'core/appointment_list.html'
    context_object_name = 'appointments'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class AppointmentCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد نوبت"""
    permission_required = 'core.add_declarationappointment'
    model = DeclarationAppointment
    template_name = 'core/appointment_form.html'
    fields = ['taxpayer', 'date', 'time_slot', 'status']
    success_url = reverse_lazy('appointment_list')
    login_url = '/login/'

    def form_valid(self, form):
        # Convert Jalali date input if provided
        jalali_input = self.request.POST.get('appointment_date_jalali')
        if jalali_input:
            try:
                import jdatetime
                # Accept with or without time
                date_part = jalali_input.strip().split(' ')[0]
                jy, jm, jd = map(int, date_part.split('/'))
                form.instance.date = jdatetime.date(jy, jm, jd).togregorian()
            except Exception:
                pass
        messages.success(self.request, 'نوبت با موفقیت ایجاد شد.')
        return super().form_valid(form)


# Base Info Views
class BaseInfoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست اطلاعات پایه"""
    permission_required = 'core.view_baseinfo'
    model = BaseInfo
    template_name = 'core/baseinfo_list.html'
    context_object_name = 'baseinfos'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('search')
        tariff_filter = self.request.GET.get('tariff_filter')
        
        if search:
            queryset = queryset.filter(
                models.Q(service_type__icontains=search) |
                models.Q(description__icontains=search)
            )
        
        if tariff_filter:
            if tariff_filter == 'low':
                queryset = queryset.filter(tariff__lt=1000000)
            elif tariff_filter == 'medium':
                queryset = queryset.filter(tariff__gte=1000000, tariff__lte=5000000)
            elif tariff_filter == 'high':
                queryset = queryset.filter(tariff__gt=5000000)
        
        return queryset.order_by('-id')


class BaseInfoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد اطلاعات پایه"""
    permission_required = 'core.add_baseinfo'
    model = BaseInfo
    template_name = 'core/baseinfo_form.html'
    form_class = BaseInfoForm
    success_url = reverse_lazy('baseinfo_list')
    login_url = '/login/'

    def form_valid(self, form):
        # normalize tariff (remove commas)
        try:
            tariff_data = form.data.get('tariff', '0')
            if tariff_data:
                # Remove commas and convert to decimal
                clean_tariff = str(tariff_data).replace(',', '').replace(' ', '')
                if clean_tariff:
                    form.instance.tariff = clean_tariff
        except Exception:
            pass
        messages.success(self.request, 'اطلاعات پایه با موفقیت ایجاد شد.')
        return super().form_valid(form)


class BaseInfoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش اطلاعات پایه"""
    permission_required = 'core.change_baseinfo'
    model = BaseInfo
    template_name = 'core/baseinfo_form.html'
    form_class = BaseInfoForm
    success_url = reverse_lazy('baseinfo_list')
    login_url = '/login/'

    def form_valid(self, form):
        # normalize tariff (remove commas)
        try:
            tariff_data = form.data.get('tariff', '0')
            if tariff_data:
                # Remove commas and convert to decimal
                clean_tariff = str(tariff_data).replace(',', '').replace(' ', '')
                if clean_tariff:
                    form.instance.tariff = clean_tariff
        except Exception:
            pass
        messages.success(self.request, 'اطلاعات پایه با موفقیت به‌روزرسانی شد.')
        return super().form_valid(form)


class BaseInfoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف اطلاعات پایه"""
    permission_required = 'core.delete_baseinfo'
    model = BaseInfo
    success_url = reverse_lazy('baseinfo_list')
    login_url = '/login/'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'اطلاعات پایه با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# Service Registration Views
class ServiceRegistrationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_serviceregistration'
    """لیست خدمات ثبت شده"""
    model = ServiceRegistration
    template_name = 'core/service_registration_list.html'
    context_object_name = 'services'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('taxpayer').prefetch_related('payments')
        
        # Search functionality
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(taxpayer__name__icontains=search) |
                Q(service_name__icontains=search) |
                Q(taxpayer__national_id__icontains=search)
            )
        
        # Filter by active status
        active = self.request.GET.get('active')
        if active:
            queryset = queryset.filter(active=active == 'true')
        
        # Filter by payment status
        payment_status = self.request.GET.get('payment_status')
        if payment_status == 'settled':
            queryset = queryset.filter(payments__isnull=False).distinct()
        elif payment_status == 'debtor':
            queryset = queryset.filter(payments__isnull=True).distinct()
        
        return queryset.order_by('-registered_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the base queryset without any filters for statistics
        base_queryset = ServiceRegistration.objects.select_related('taxpayer').prefetch_related('payments')
        
        # Calculate statistics from the base queryset
        total_services = base_queryset.count()
        
        # Money-related aggregations
        from django.db.models import Sum
        total_amount = base_queryset.aggregate(total=Sum('service_amount'))['total'] or 0
        total_paid = 0
        for service in base_queryset:
            for p in service.payments.all():
                try:
                    total_paid += float(p.amount)
                except Exception:
                    pass
        total_due = float(total_amount) - float(total_paid)
        if total_due < 0:
            total_due = 0
        
        context.update({
            'total_services': total_services,
            'total_amount': total_amount,
            'total_paid': total_paid,
            'total_due': total_due,
        })
        
        return context


class CostBaseInfoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_costbaseinfo'
    model = CostBaseInfo
    template_name = 'core/cost_baseinfo_list.html'
    context_object_name = 'costs'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(title__icontains=search)
        return qs.order_by('-created_at')


class CostBaseInfoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_costbaseinfo'
    model = CostBaseInfo
    form_class = CostBaseInfoForm
    template_name = 'core/cost_baseinfo_form.html'
    success_url = reverse_lazy('cost_baseinfo_list')
    login_url = '/login/'


class CostBaseInfoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_costbaseinfo'
    model = CostBaseInfo
    form_class = CostBaseInfoForm
    login_url = '/login/'
    template_name = 'core/cost_baseinfo_form.html'
    success_url = reverse_lazy('cost_baseinfo_list')


class CostBaseInfoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_costbaseinfo'
    model = CostBaseInfo
    template_name = 'core/cost_baseinfo_confirm_delete.html'
    success_url = reverse_lazy('cost_baseinfo_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'اطلاعات پایه هزینه با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class CostRegistrationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_costregistration'
    model = CostRegistration
    template_name = 'core/cost_registration_list.html'
    context_object_name = 'costs'
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related('taxpayer')
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(models.Q(cost_name__icontains=search) | models.Q(taxpayer__name__icontains=search))
        return qs.order_by('-registered_at')


class CostRegistrationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_costregistration'
    model = CostRegistration
    form_class = CostRegistrationForm
    template_name = 'core/cost_registration_form.html'
    success_url = reverse_lazy('cost_registration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cost_base_titles'] = CostBaseInfo.objects.all()
        return context

    def form_valid(self, form):
        # normalize amount
        try:
            amount_data = form.data.get('cost_amount', '0')
            if amount_data:
                clean_amount = str(amount_data).replace(',', '').replace(' ', '')
                if clean_amount:
                    form.instance.cost_amount = clean_amount
        except Exception:
            pass
        
        messages.success(self.request, 'هزینه با موفقیت ثبت شد.')
        return super().form_valid(form)


class CostRegistrationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_costregistration'
    model = CostRegistration
    form_class = CostRegistrationForm
    template_name = 'core/cost_registration_form.html'
    success_url = reverse_lazy('cost_registration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cost_base_titles'] = CostBaseInfo.objects.all()
        return context

    def form_valid(self, form):
        try:
            amount_data = form.data.get('cost_amount', '0')
            if amount_data:
                clean_amount = str(amount_data).replace(',', '').replace(' ', '')
                if clean_amount:
                    form.instance.cost_amount = clean_amount
        except Exception:
            pass
        
        messages.success(self.request, 'هزینه با موفقیت به‌روزرسانی شد.')
        return super().form_valid(form)


class CostRegistrationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_costregistration'
    model = CostRegistration
    template_name = 'core/cost_registration_confirm_delete.html'
    success_url = reverse_lazy('cost_registration_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'ثبت هزینه با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class BankAccountListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_bankaccount'
    model = BankAccount
    template_name = 'core/bank_account_list.html'
    context_object_name = 'accounts'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(
                models.Q(bank_name__icontains=search) |
                models.Q(account_name__icontains=search) |
                models.Q(account_number__icontains=search) |
                models.Q(iban__icontains=search) |
                models.Q(card_number__icontains=search)
            )
        status = self.request.GET.get('status')
        if status == 'active':
            qs = qs.filter(is_active=True)
        elif status == 'inactive':
            qs = qs.filter(is_active=False)
        return qs.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        base_qs = BankAccount.objects.all()
        total_accounts = base_qs.count()
        active_accounts = base_qs.filter(is_active=True).count()
        inactive_accounts = total_accounts - active_accounts
        from django.db.models import Sum
        total_initial_balance = base_qs.aggregate(total=Sum('initial_balance'))['total'] or 0
        context.update({
            'total_accounts': total_accounts,
            'active_accounts': active_accounts,
            'inactive_accounts': inactive_accounts,
            'total_initial_balance': total_initial_balance,
        })
        return context


class BankAccountCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_bankaccount'
    model = BankAccount
    form_class = BankAccountForm
    template_name = 'core/bank_account_form.html'
    success_url = reverse_lazy('bank_account_list')
    login_url = '/login/'


class BankAccountUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_bankaccount'
    model = BankAccount
    form_class = BankAccountForm
    template_name = 'core/bank_account_form.html'
    success_url = reverse_lazy('bank_account_list')
    login_url = '/login/'


class BankAccountDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_bankaccount'
    model = BankAccount
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('bank_account_list')
    login_url = '/login/'


class BankAccountBalanceView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """نمایش موجودی حساب‌های بانکی"""
    permission_required = 'core.view_bankaccount'
    template_name = 'core/bank_account_balance.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # دریافت تمام حساب‌های بانکی
        accounts = BankAccount.objects.all().order_by('-created_at')
        
        # محاسبه موجودی برای هر حساب
        account_balances = []
        total_initial = 0
        total_balance = 0
        total_deposits = 0
        total_withdrawals = 0
        
        for account in accounts:
            balance_info = account.calculate_balance()
            
            account_balances.append({
                'account': account,
                'initial_balance': balance_info['initial_balance'],
                'current_balance': balance_info['current_balance'],
                'total_deposits': balance_info['total_deposits'],
                'total_withdrawals': balance_info['total_withdrawals'],
            })
            
            total_initial += balance_info['initial_balance']
            total_balance += balance_info['current_balance']
            total_deposits += balance_info['total_deposits']
            total_withdrawals += balance_info['total_withdrawals']
        
        context.update({
            'accounts': account_balances,
            'total_initial_balance': total_initial,
            'total_current_balance': total_balance,
            'total_deposits': total_deposits,
            'total_withdrawals': total_withdrawals,
            'active_accounts_count': BankAccount.objects.filter(is_active=True).count(),
            'total_accounts_count': accounts.count(),
        })
        
        return context


class ServiceDefinitionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست تعریف خدمات"""
    permission_required = 'core.view_servicedefinition'
    model = ServiceDefinition
    template_name = 'core/service_definition_list.html'
    context_object_name = 'service_definitions'
    paginate_by = 20
    login_url = '/login/'

    def get_queryset(self):
        return ServiceDefinition.objects.all().order_by('name')


class ServiceDefinitionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """افزودن تعریف خدمت جدید"""
    permission_required = 'core.add_servicedefinition'
    model = ServiceDefinition
    template_name = 'core/service_definition_form.html'
    fields = ['name', 'description', 'base_price', 'is_active']
    success_url = reverse_lazy('service_definition_list')
    login_url = '/login/'


class ServiceDefinitionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش تعریف خدمت"""
    permission_required = 'core.change_servicedefinition'
    model = ServiceDefinition
    template_name = 'core/service_definition_form.html'
    fields = ['name', 'description', 'base_price', 'is_active']
    success_url = reverse_lazy('service_definition_list')
    login_url = '/login/'


class ServiceDefinitionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف تعریف خدمت"""
    permission_required = 'core.delete_servicedefinition'
    model = ServiceDefinition
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('service_definition_list')
    login_url = '/login/'


class ServiceRegistrationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_serviceregistration'
    """ثبت خدمت جدید"""
    model = ServiceRegistration
    template_name = 'core/service_registration_form.html'
    form_class = ServiceRegistrationForm
    success_url = reverse_lazy('service_registration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['service_definitions'] = ServiceDefinition.objects.filter(is_active=True)
        context['accounts'] = BankAccount.objects.filter(is_active=True)
        
        # Convert accounts to JSON for JavaScript
        import json
        accounts_data = []
        for account in context['accounts']:
            accounts_data.append({
                'id': account.id,
                'bank_name': account.bank_name,
                'account_number': account.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        
        return context

    def form_valid(self, form):
        try:
            # Get taxpayer data from form
            taxpayer_name = form.cleaned_data.get('taxpayer_name')
            taxpayer_national_id = form.cleaned_data.get('taxpayer_national_id', '')
            taxpayer_phone = form.cleaned_data.get('taxpayer_phone', '')
            
            print(f"Taxpayer data: {taxpayer_name}, {taxpayer_national_id}, {taxpayer_phone}")
            
            # Create or get taxpayer
            if taxpayer_national_id:
                # If national_id is provided, use it to find/create taxpayer
                taxpayer, created = Taxpayer.objects.get_or_create(
                    national_id=taxpayer_national_id,
                    defaults={
                        'name': taxpayer_name,
                        'phone': taxpayer_phone
                    }
                )
                
                # Update taxpayer if not created
                if not created:
                    taxpayer.name = taxpayer_name
                    taxpayer.phone = taxpayer_phone
                    taxpayer.save()
            else:
                # If no national_id, create a new taxpayer with null national_id
                taxpayer = Taxpayer.objects.create(
                    name=taxpayer_name,
                    phone=taxpayer_phone,
                    national_id=None  # Null national_id
                )
            
            # Set taxpayer for service registration
            form.instance.taxpayer = taxpayer
            print(f"Taxpayer set: {taxpayer}")
            
            # Set service_definition based on chosen service_name
            try:
                service_name = form.cleaned_data.get('service_name') or self.request.POST.get('service_name')
                if service_name:
                    sd = ServiceDefinition.objects.filter(name=service_name).first()
                    if sd:
                        form.instance.service_definition = sd
            except Exception:
                pass
            
        except Exception as e:
            print(f"Error in form_valid: {e}")
            messages.error(self.request, f'خطا در پردازش اطلاعات مودی: {str(e)}')
            return self.form_invalid(form)
        # Stamp creator
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        
        # normalize service_amount (remove commas)
        try:
            amount_data = form.data.get('service_amount', '0')
            if amount_data:
                clean_amount = str(amount_data).replace(',', '').replace(' ', '')
                if clean_amount:
                    form.instance.service_amount = clean_amount
        except Exception:
            pass
        
        # Set active to True by default
        form.instance.active = True
        
        # Handle payments
        response = super().form_valid(form)
        
        # Process payments if any
        payment_amounts = self.request.POST.getlist('payment_amount')
        payment_methods = self.request.POST.getlist('payment_method')
        payment_dates = self.request.POST.getlist('payment_date')
        payment_banks = self.request.POST.getlist('payment_bank_account')
        
        print(f"DEBUG - Payment data received:")
        print(f"  payment_amounts: {payment_amounts}")
        print(f"  payment_methods: {payment_methods}")
        print(f"  payment_dates: {payment_dates}")
        print(f"  payment_banks: {payment_banks}")
        
        for i, amount in enumerate(payment_amounts):
            if amount and (i < len(payment_methods) and payment_methods[i]) and (i < len(payment_dates) and payment_dates[i]):
                try:
                    # Normalize amount digits and remove commas
                    amt_clean = str(amount).replace(',', '').replace('\u066C', '').replace('\u066B', '').strip()
                    if not amt_clean:
                        continue
                    try:
                        amt_int = int(float(amt_clean))
                    except Exception:
                        continue
                    if amt_int <= 0:
                        continue
                    # Convert Persian datetime (with optional time) to Gregorian
                    jalali_str = str(payment_dates[i]).strip()
                    # Normalize Persian digits
                    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
                    trans = {ord(d): ord(str(j)) for j, d in enumerate(persian_digits)}
                    jalali_str = jalali_str.translate(trans)
                    parts = jalali_str.split(' ')
                    date_part = parts[0]
                    time_part = parts[1] if len(parts) > 1 else '12:00'
                    y, m, d = map(int, date_part.split('/'))
                    hh, mm = map(int, time_part.split(':'))
                    import jdatetime
                    jdt = jdatetime.datetime(y, m, d, hh, mm)
                    gdt = jdt.togregorian()
                    from django.utils import timezone
                    payment_datetime = timezone.make_aware(gdt) if timezone.is_naive(gdt) else gdt
                    sp = ServicePayment.objects.create(
                        service=form.instance,
                        amount=amt_int,
                        method=payment_methods[i],
                        paid_at=payment_datetime
                    )
                    if i < len(payment_banks) and payment_banks[i]:
                        try:
                            sp.bank_account_id = int(payment_banks[i])
                            sp.save()
                        except Exception:
                            pass
                except Exception as e:
                    print(f"Error creating payment: {e}")
        
        messages.success(self.request, 'خدمت با موفقیت ثبت شد.')
        return response
    
    def form_invalid(self, form):
        print(f"Form is invalid: {form.errors}")
        messages.error(self.request, 'لطفاً خطاهای فرم را برطرف کنید.')
        return super().form_invalid(form)


class ServiceRegistrationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_serviceregistration'
    """ویرایش ثبت خدمت"""
    model = ServiceRegistration
    template_name = 'core/service_registration_form.html'
    form_class = ServiceRegistrationForm
    success_url = reverse_lazy('service_registration_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['service_definitions'] = ServiceDefinition.objects.filter(is_active=True)
        context['accounts'] = BankAccount.objects.filter(is_active=True)
        
        # Convert accounts to JSON for JavaScript
        import json
        accounts_data = []
        for account in context['accounts']:
            accounts_data.append({
                'id': account.id,
                'bank_name': account.bank_name,
                'account_number': account.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        
        return context

    def form_valid(self, form):
        try:
            # Get taxpayer data from form
            taxpayer_name = form.cleaned_data.get('taxpayer_name')
            taxpayer_national_id = form.cleaned_data.get('taxpayer_national_id', '')
            taxpayer_phone = form.cleaned_data.get('taxpayer_phone', '')
            
            # Get the current taxpayer from the service registration
            current_taxpayer = form.instance.taxpayer
            
            # Update the existing taxpayer's information
            current_taxpayer.name = taxpayer_name
            current_taxpayer.phone = taxpayer_phone
            
            # Only update national_id if it's provided and different
            if taxpayer_national_id and taxpayer_national_id != current_taxpayer.national_id:
                # Check if another taxpayer with this national_id exists
                existing_taxpayer = Taxpayer.objects.filter(national_id=taxpayer_national_id).exclude(id=current_taxpayer.id).first()
                if existing_taxpayer:
                    # If another taxpayer exists with this national_id, update that one instead
                    existing_taxpayer.name = taxpayer_name
                    existing_taxpayer.phone = taxpayer_phone
                    existing_taxpayer.save()
                    form.instance.taxpayer = existing_taxpayer
                else:
                    # Update the current taxpayer's national_id
                    current_taxpayer.national_id = taxpayer_national_id
                    current_taxpayer.save()
            else:
                # If no national_id provided, clear it
                if not taxpayer_national_id:
                    current_taxpayer.national_id = None
                current_taxpayer.save()
            
            # Update service_definition based on chosen service_name
            try:
                service_name = form.cleaned_data.get('service_name') or self.request.POST.get('service_name')
                if service_name:
                    sd = ServiceDefinition.objects.filter(name=service_name).first()
                    if sd:
                        form.instance.service_definition = sd
            except Exception:
                pass
            
        except Exception as e:
            print(f"Error in form_valid: {e}")
            messages.error(self.request, f'خطا در پردازش اطلاعات مودی: {str(e)}')
            return self.form_invalid(form)
        
        # Handle service amount
        try:
            amount_data = form.data.get('service_amount', '0')
            if amount_data:
                clean_amount = str(amount_data).replace(',', '').replace(' ', '')
                if clean_amount:
                    form.instance.service_amount = clean_amount
        except Exception:
            pass
        
        # Set active to True by default
        form.instance.active = True
        
        # Handle payments
        response = super().form_valid(form)
        
        # Clear existing payments
        form.instance.payments.all().delete()
        
        # Process new payments
        payment_amounts = self.request.POST.getlist('payment_amount')
        payment_methods = self.request.POST.getlist('payment_method')
        payment_dates = self.request.POST.getlist('payment_date')
        payment_banks = self.request.POST.getlist('payment_bank_account')
        
        print(f"DEBUG - Payment data received (Update):")
        print(f"  payment_amounts: {payment_amounts}")
        print(f"  payment_methods: {payment_methods}")
        print(f"  payment_dates: {payment_dates}")
        print(f"  payment_banks: {payment_banks}")
        
        for i, amount in enumerate(payment_amounts):
            if amount and (i < len(payment_methods) and payment_methods[i]) and (i < len(payment_dates) and payment_dates[i]):
                try:
                    # Normalize amount
                    amt_clean = str(amount).replace(',', '').replace('\u066C', '').replace('\u066B', '').strip()
                    # Skip zero/invalid amounts
                    if not amt_clean:
                        continue
                    try:
                        amt_int = int(float(amt_clean))
                    except Exception:
                        continue
                    if amt_int <= 0:
                        continue
                    # Convert Persian datetime (with optional time) to Gregorian
                    jalali_str = str(payment_dates[i]).strip()
                    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
                    trans = {ord(d): ord(str(j)) for j, d in enumerate(persian_digits)}
                    jalali_str = jalali_str.translate(trans)
                    parts = jalali_str.split(' ')
                    date_part = parts[0]
                    time_part = parts[1] if len(parts) > 1 else '12:00'
                    y, m, d = map(int, date_part.split('/'))
                    hh, mm = map(int, time_part.split(':'))
                    import jdatetime
                    jdt = jdatetime.datetime(y, m, d, hh, mm)
                    gdt = jdt.togregorian()
                    from django.utils import timezone
                    payment_datetime = timezone.make_aware(gdt) if timezone.is_naive(gdt) else gdt
                    sp = ServicePayment.objects.create(
                        service=form.instance,
                        amount=amt_int,
                        method=payment_methods[i],
                        paid_at=payment_datetime
                    )
                    if i < len(payment_banks) and payment_banks[i]:
                        try:
                            sp.bank_account_id = int(payment_banks[i])
                            sp.save()
                        except Exception:
                            pass
                except Exception as e:
                    print(f"Error creating payment: {e}")
        
        messages.success(self.request, 'خدمت با موفقیت به‌روزرسانی شد.')
        return response


class ServiceRegistrationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_serviceregistration'
    """حذف ثبت خدمت"""
    model = ServiceRegistration
    template_name = 'core/service_registration_confirm_delete.html'
    success_url = reverse_lazy('service_registration_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'خدمت با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# Report Views
class PerformanceDeclarationReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """گزارش اظهارنامه‌های عملکرد"""
    permission_required = 'core.view_performancedeclaration'
    model = PerformanceDeclaration
    template_name = 'core/report_performance.html'
    context_object_name = 'declarations'
    login_url = '/login/'

    def get_queryset(self):
        return PerformanceDeclaration.objects.filter(status='submitted').prefetch_related('payments').annotate(
            total_income=Sum('payments__amount')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # محاسبه مجموع درآمد از پرداخت‌های اظهارنامه‌های عملکرد
        from .models import PerformancePayment
        context['total_income'] = PerformancePayment.objects.filter(
            declaration__status='submitted'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        return context


class VATDeclarationReportView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """گزارش اظهارنامه‌های ارزش افزوده"""
    permission_required = 'core.view_vatdeclaration'
    model = VATDeclaration
    template_name = 'core/report_vat.html'
    context_object_name = 'declarations'
    login_url = '/login/'

    def get_queryset(self):
        return VATDeclaration.objects.filter(status='submitted')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_vat'] = VATDeclaration.objects.filter(
            status='submitted'
        ).aggregate(Sum('total_vat'))['total_vat__sum'] or 0
        return context


# API Views
class PersianDateTimeAPIView(LoginRequiredMixin, TemplateView):
    """API برای دریافت تاریخ و زمان شمسی از سرور"""
    login_url = '/login/'
    
    def get(self, request, *args, **kwargs):
        try:
            # Get current datetime
            now = datetime.now()
            
            # Convert to Persian datetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=now)
            
            return JsonResponse({
                'success': True,
                'persian_date': {
                    'year': persian_dt.year,
                    'month': persian_dt.month,
                    'day': persian_dt.day,
                    'hour': persian_dt.hour,
                    'minute': persian_dt.minute,
                    'second': persian_dt.second
                },
                'formatted_date': persian_dt.strftime('%Y/%m/%d'),
                'formatted_datetime': persian_dt.strftime('%Y/%m/%d %H:%M'),
                'gregorian_date': now.strftime('%Y-%m-%d %H:%M:%S')
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })


# Settings View
class SettingsView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """تنظیمات سیستم"""
    permission_required = 'core.change_alertsettings'
    template_name = 'core/settings.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from .models import AlertSettings
        from .forms import AlertSettingsForm
        
        # دریافت تنظیمات اعلان
        alert_settings = AlertSettings.get_settings()
        context['alert_form'] = AlertSettingsForm(instance=alert_settings)
        
        return context
    
    def post(self, request, *args, **kwargs):
        from .models import AlertSettings
        from .forms import AlertSettingsForm
        
        alert_settings = AlertSettings.get_settings()
        form = AlertSettingsForm(request.POST, instance=alert_settings)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'تنظیمات اعلان با موفقیت ذخیره شد.')
            return redirect('settings')
        else:
            messages.error(request, 'لطفاً خطاهای فرم را برطرف کنید.')
            context = self.get_context_data(**kwargs)
            context['alert_form'] = form
            return self.render_to_response(context)


# Test View
class TestCustomerFormView(TemplateView):
    """صفحه تست فرم مشتری"""
    template_name = 'core/test_customer_form.html'


# Waybill Customer Views
class WaybillCustomerListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_waybillcustomer'
    login_url = '/login/'
    """لیست مشتریان باربرگ"""
    model = WaybillCustomer
    template_name = 'core/waybill_customer_list.html'
    context_object_name = 'customers'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Search functionality
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(owner_full_name__icontains=search) |
                Q(owner_national_id__icontains=search) |
                Q(driver_full_name__icontains=search) |
                Q(driver_national_id__icontains=search) |
                Q(driver_phone__icontains=search)
            )
        
        # Filter by status
        status = self.request.GET.get('status')
        if status == 'active':
            queryset = queryset.filter(is_active=True)
        elif status == 'inactive':
            queryset = queryset.filter(is_active=False)
        
        return queryset.order_by('-created_at')


class WaybillCustomerCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد مشتری باربرگ جدید"""
    permission_required = 'core.add_waybillcustomer'
    model = WaybillCustomer
    form_class = WaybillCustomerForm
    template_name = 'core/waybill_customer_form.html'
    success_url = reverse_lazy('waybill_customer_list')
    login_url = '/login/'

    def form_valid(self, form):
        # Handle Persian date conversion for start_date
        start_date_jalali = self.request.POST.get('start_date_jalali')
        if start_date_jalali:
            try:
                import jdatetime
                parts = start_date_jalali.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.start_date = gregorian_dt
            except Exception:
                from django.utils import timezone
                form.instance.start_date = timezone.now()
        
        # Handle end_date if provided
        end_date_jalali = self.request.POST.get('end_date_jalali')
        if end_date_jalali:
            try:
                import jdatetime
                parts = end_date_jalali.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.end_date = gregorian_dt
            except Exception:
                pass
        
        messages.success(self.request, 'اطلاعات مشتری با موفقیت ثبت شد.')
        return super().form_valid(form)


class WaybillCustomerUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش مشتری باربرگ"""
    permission_required = 'core.change_waybillcustomer'
    model = WaybillCustomer
    form_class = WaybillCustomerForm
    template_name = 'core/waybill_customer_form.html'
    success_url = reverse_lazy('waybill_customer_list')
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Convert dates to Persian for display
        if self.object.start_date:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.start_date)
            context['start_date_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        
        if self.object.end_date:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.end_date)
            context['end_date_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        
        return context

    def form_valid(self, form):
        # Handle Persian date conversion for start_date
        start_date_jalali = self.request.POST.get('start_date_jalali')
        if start_date_jalali:
            try:
                import jdatetime
                parts = start_date_jalali.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.start_date = gregorian_dt
            except Exception:
                from django.utils import timezone
                form.instance.start_date = timezone.now()
        
        # Handle end_date if provided
        end_date_jalali = self.request.POST.get('end_date_jalali')
        if end_date_jalali:
            try:
                import jdatetime
                parts = end_date_jalali.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.end_date = gregorian_dt
            except Exception:
                pass
        
        messages.success(self.request, 'اطلاعات مشتری با موفقیت ویرایش شد.')
        return super().form_valid(form)


class WaybillCustomerDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف مشتری باربرگ"""
    permission_required = 'core.delete_waybillcustomer'
    model = WaybillCustomer
    template_name = 'core/waybill_customer_confirm_delete.html'
    success_url = reverse_lazy('waybill_customer_list')
    login_url = '/login/'

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'اطلاعات مشتری با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# Waybill Views
class WaybillDashboardView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """داشبورد مدیریت باربرگ"""
    permission_required = 'core.view_waybill'
    template_name = 'core/waybill_dashboard.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # آمار کلی
        total_waybills = Waybill.objects.count()
        pending_waybills = Waybill.objects.filter(status='pending').count()
        in_transit_waybills = Waybill.objects.filter(status='in_transit').count()
        delivered_waybills = Waybill.objects.filter(status='delivered').count()
        
        # آمار مالی
        total_amount = Waybill.objects.aggregate(total=Sum('service_amount'))['total'] or 0
        
        # محاسبه میانگین
        average_amount = 0
        if total_waybills > 0:
            average_amount = float(total_amount) / total_waybills
        
        # محاسبه نرخ تحویل
        delivery_rate = 0
        if total_waybills > 0:
            delivery_rate = (delivered_waybills * 100) / total_waybills
        
        context.update({
            'total_waybills': total_waybills,
            'pending_waybills': pending_waybills,
            'in_transit_waybills': in_transit_waybills,
            'delivered_waybills': delivered_waybills,
            'total_amount': total_amount,
            'average_amount': average_amount,
            'delivery_rate': delivery_rate,
        })
        
        return context


class WaybillListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_waybill'
    """لیست باربرگ‌ها"""
    model = Waybill
    template_name = 'core/waybill_list.html'
    context_object_name = 'waybills'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('taxpayer').prefetch_related('payments')
        
        # Search functionality
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(taxpayer__name__icontains=search) |
                Q(waybill_number__icontains=search) |
                Q(origin__icontains=search) |
                Q(destination__icontains=search) |
                Q(driver_name__icontains=search) |
                Q(vehicle_plate__icontains=search)
            )
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by payment status
        payment_status = self.request.GET.get('payment_status')
        if payment_status == 'settled':
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                total_payments__gte=models.F('service_amount')
            )
        elif payment_status == 'debtor':
            queryset = queryset.annotate(
                total_payments=Sum('payments__amount')
            ).filter(
                models.Q(total_payments__lt=models.F('service_amount')) |
                models.Q(total_payments__isnull=True, service_amount__gt=0)
            )
        
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        queryset = self.get_queryset()
        context['total_waybills'] = queryset.count()
        
        # Calculate statistics
        total_amount = queryset.aggregate(total=Sum('service_amount'))['total'] or 0
        total_paid = 0
        for waybill in queryset:
            for payment in waybill.payments.all():
                try:
                    total_paid += float(payment.amount)
                except Exception:
                    pass
        total_due = float(total_amount) - float(total_paid)
        if total_due < 0:
            total_due = 0
        
        context.update({
            'total_amount': total_amount,
            'total_paid': total_paid,
            'total_due': total_due,
        })
        
        return context


class WaybillCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_waybill'
    """ایجاد باربرگ جدید"""
    model = Waybill
    form_class = WaybillForm
    template_name = 'core/waybill_form.html'
    success_url = reverse_lazy('waybill_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['existing_payments'] = []
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context

    def form_valid(self, form):
        # Handle Persian date conversion for issue_date
        jalali_datetime = self.request.POST.get('issue_date_jalali')
        if jalali_datetime:
            try:
                import jdatetime
                parts = jalali_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.issue_date = gregorian_dt
            except Exception:
                from django.utils import timezone
                form.instance.issue_date = timezone.now()
        
        # Handle delivery_date if provided
        delivery_datetime = self.request.POST.get('delivery_date_jalali')
        if delivery_datetime:
            try:
                import jdatetime
                parts = delivery_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.delivery_date = gregorian_dt
            except Exception:
                pass
        # Stamp creator
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        
        # Save waybill first
        response = super().form_valid(form)
        
        # Handle dynamic payments
        self.save_dynamic_payments(form.instance)
        
        messages.success(self.request, 'باربرگ با موفقیت ایجاد شد.')
        return response
    
    def save_dynamic_payments(self, waybill):
        """Save dynamic payments from form"""
        payment_fields = {}
        for key, value in self.request.POST.items():
            if key.startswith('payment_'):
                parts = key.split('_')
                if len(parts) >= 3:
                    index = parts[1]
                    field = '_'.join(parts[2:])
                    
                    if index not in payment_fields:
                        payment_fields[index] = {}
                    payment_fields[index][field] = value
        
        # Create WaybillPayment objects
        for index, payment_data in payment_fields.items():
            if all(k in payment_data for k in ['amount', 'method', 'paid_at', 'bank_account']) and payment_data['amount'] and payment_data['method'] and payment_data['paid_at'] and payment_data['bank_account']:
                try:
                    import jdatetime
                    paid_at_str = payment_data['paid_at']
                    
                    parts = paid_at_str.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']
                    
                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )
                    paid_at = persian_date.togregorian()
                    
                    payment = WaybillPayment.objects.create(
                        waybill=waybill,
                        amount=payment_data['amount'],
                        method=payment_data['method'],
                        paid_at=paid_at,
                        reference=payment_data.get('reference', ''),
                        note=payment_data.get('note', '')
                    )
                    
                    bank_id = payment_data.get('bank_account')
                    if bank_id:
                        try:
                            payment.bank_account_id = int(str(bank_id))
                            payment.save()
                        except Exception:
                            pass
                except Exception as e:
                    print(f"Error saving payment: {e}")
                    continue


class WaybillUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_waybill'
    """ویرایش باربرگ"""
    model = Waybill
    form_class = WaybillForm
    template_name = 'core/waybill_form.html'
    success_url = reverse_lazy('waybill_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Convert dates to Persian for display
        if self.object.issue_date:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.issue_date)
            context['issue_date_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        
        if self.object.delivery_date:
            import jdatetime
            persian_dt = jdatetime.datetime.fromgregorian(datetime=self.object.delivery_date)
            context['delivery_date_jalali'] = persian_dt.strftime('%Y/%m/%d %H:%M')
        
        context['existing_payments'] = self.object.payments.all()
        
        accounts = BankAccount.objects.filter(is_active=True)
        context['accounts'] = accounts
        
        import json
        accounts_data = []
        for acc in accounts:
            accounts_data.append({
                'id': acc.id,
                'bank_name': acc.bank_name,
                'account_number': acc.account_number
            })
        context['accounts_json'] = json.dumps(accounts_data)
        return context

    def form_valid(self, form):
        # Handle Persian date conversion for issue_date
        jalali_datetime = self.request.POST.get('issue_date_jalali')
        if jalali_datetime:
            try:
                import jdatetime
                parts = jalali_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.issue_date = gregorian_dt
            except Exception:
                from django.utils import timezone
                form.instance.issue_date = timezone.now()
        
        # Handle delivery_date if provided
        delivery_datetime = self.request.POST.get('delivery_date_jalali')
        if delivery_datetime:
            try:
                import jdatetime
                parts = delivery_datetime.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                
                year, month, day = map(int, date_part.split('/'))
                hour, minute = map(int, time_part.split(':'))
                
                jalali_dt = jdatetime.datetime(year, month, day, hour, minute)
                gregorian_dt = jalali_dt.togregorian()
                form.instance.delivery_date = gregorian_dt
            except Exception:
                pass
        
        # Save waybill first
        response = super().form_valid(form)
        
        # Delete existing payments and create new ones
        WaybillPayment.objects.filter(waybill=form.instance).delete()
        
        # Handle dynamic payments
        self.save_dynamic_payments(form.instance)
        
        messages.success(self.request, 'باربرگ با موفقیت ویرایش شد.')
        return response
    
    def save_dynamic_payments(self, waybill):
        """Save dynamic payments from form"""
        payment_fields = {}
        for key, value in self.request.POST.items():
            if key.startswith('payment_'):
                parts = key.split('_')
                if len(parts) >= 3:
                    index = parts[1]
                    field = '_'.join(parts[2:])
                    
                    if index not in payment_fields:
                        payment_fields[index] = {}
                    payment_fields[index][field] = value
        
        # Create WaybillPayment objects
        for index, payment_data in payment_fields.items():
            if all(k in payment_data for k in ['amount', 'method', 'paid_at', 'bank_account']) and payment_data['amount'] and payment_data['method'] and payment_data['paid_at'] and payment_data['bank_account']:
                try:
                    import jdatetime
                    paid_at_str = payment_data['paid_at']
                    
                    parts = paid_at_str.split(' ')
                    date_part = parts[0].split('/')
                    time_part = parts[1].split(':') if len(parts) > 1 else ['12', '0']
                    
                    persian_date = jdatetime.datetime(
                        year=int(date_part[0]),
                        month=int(date_part[1]),
                        day=int(date_part[2]),
                        hour=int(time_part[0]),
                        minute=int(time_part[1])
                    )
                    paid_at = persian_date.togregorian()
                    
                    payment = WaybillPayment.objects.create(
                        waybill=waybill,
                        amount=payment_data['amount'],
                        method=payment_data['method'],
                        paid_at=paid_at,
                        reference=payment_data.get('reference', ''),
                        note=payment_data.get('note', '')
                    )
                    
                    bank_id = payment_data.get('bank_account')
                    if bank_id:
                        try:
                            payment.bank_account_id = int(str(bank_id))
                            payment.save()
                        except Exception:
                            pass
                except Exception as e:
                    print(f"Error saving payment: {e}")
                    continue


class WaybillDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_waybill'
    """حذف باربرگ"""
    model = Waybill
    template_name = 'core/waybill_confirm_delete.html'
    success_url = reverse_lazy('waybill_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'باربرگ با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


# User Management Views
class UserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست کاربران"""
    permission_required = 'auth.view_user'
    model = User
    template_name = 'core/user_list.html'
    context_object_name = 'users'
    paginate_by = 20
    login_url = '/login/'
    
    def get_queryset(self):
        queryset = User.objects.all().order_by('-date_joined')
        
        # Search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(username__icontains=search_query) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query)
            )
        
        # Filter by active status
        is_active_filter = self.request.GET.get('is_active', '')
        if is_active_filter == 'true':
            queryset = queryset.filter(is_active=True)
        elif is_active_filter == 'false':
            queryset = queryset.filter(is_active=False)
        
        # Filter by staff status
        is_staff_filter = self.request.GET.get('is_staff', '')
        if is_staff_filter == 'true':
            queryset = queryset.filter(is_staff=True)
        elif is_staff_filter == 'false':
            queryset = queryset.filter(is_staff=False)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # اطمینان از وجود profile برای همه کاربران و prefetch
        users = context['users']
        for user in users:
            if not hasattr(user, 'profile'):
                UserProfile.objects.get_or_create(user=user)
        
        # Reload queryset with select_related after ensuring profiles exist
        context['users'] = User.objects.select_related('profile').filter(
            id__in=[u.id for u in users]
        ).order_by('-date_joined')
        
        context['total_users'] = User.objects.count()
        context['active_users'] = User.objects.filter(is_active=True).count()
        context['staff_users'] = User.objects.filter(is_staff=True).count()
        context['superuser_users'] = User.objects.filter(is_superuser=True).count()
        
        return context


class UserCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد کاربر جدید"""
    permission_required = 'auth.add_user'
    model = User
    form_class = UserCreateForm
    template_name = 'core/user_form.html'
    success_url = reverse_lazy('user_list')
    login_url = '/login/'
    
    def form_valid(self, form):
        user = form.save()
        # Save groups
        groups = form.cleaned_data.get('groups', [])
        if groups:
            user.groups.set(groups)
        # Create profile if not exists
        if not hasattr(user, 'profile'):
            UserProfile.objects.create(user=user)
        # دیگر رمز عبور به صورت plain text ذخیره نمی‌شود - برای امنیت
        messages.success(self.request, f'کاربر "{user.username}" با موفقیت ایجاد شد.')
        return super().form_valid(form)


class UserUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش کاربر"""
    permission_required = 'auth.change_user'
    model = User
    form_class = UserUpdateForm
    template_name = 'core/user_form.html'
    success_url = reverse_lazy('user_list')
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_form'] = UserProfileForm(instance=self.object.profile)
        return context
    
    def form_valid(self, form):
        user = form.save()
        
        # Update password if provided
        password1 = form.cleaned_data.get('password1')
        if password1:
            user.set_password(password1)
            user.save()
            # دیگر رمز عبور به صورت plain text ذخیره نمی‌شود - برای امنیت
        
        # Update profile
        profile_form = UserProfileForm(self.request.POST, instance=user.profile)
        if profile_form.is_valid():
            profile_form.save()
        
        messages.success(self.request, f'کاربر "{user.username}" با موفقیت به‌روزرسانی شد.')
        return super().form_valid(form)


class UserDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف کاربر"""
    permission_required = 'auth.delete_user'
    model = User
    template_name = 'core/user_confirm_delete.html'
    success_url = reverse_lazy('user_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        user = self.get_object()
        messages.success(request, f'کاربر "{user.username}" با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class GroupListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست گروه‌های کاربری"""
    permission_required = 'auth.view_group'
    model = Group
    template_name = 'core/group_list.html'
    context_object_name = 'groups'
    paginate_by = 20
    login_url = '/login/'
    
    def get_queryset(self):
        queryset = Group.objects.all().prefetch_related('permissions')
        
        # Search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)
        
        return queryset.order_by('name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_groups'] = Group.objects.count()
        context['total_permissions'] = Permission.objects.count()
        return context


class GroupCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """ایجاد گروه کاربری"""
    permission_required = 'auth.add_group'
    model = Group
    form_class = GroupForm
    template_name = 'core/group_form.html'
    success_url = reverse_lazy('group_list')
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['permissions_grouped'] = self._group_permissions()
        return context
    
    def _group_permissions(self):
        """گروه‌بندی دسترسی‌ها بر اساس بخش‌های مختلف"""
        from django.contrib.auth.models import Permission
        from collections import defaultdict
        
        permissions = Permission.objects.all().order_by('content_type__app_label', 'codename')
        grouped = defaultdict(list)
        
        # تعریف توضیحات فارسی برای هر دسترسی
        descriptions = {
            # اظهارنامه عملکرد
            'view_performancedeclaration': 'مشاهده لیست اظهارنامه‌های عملکرد',
            'add_performancedeclaration': 'افزودن اظهارنامه عملکرد جدید',
            'change_performancedeclaration': 'ویرایش اظهارنامه‌های عملکرد',
            'delete_performancedeclaration': 'حذف اظهارنامه‌های عملکرد',
            'export_performance': 'خروجی گرفتن از اظهارنامه‌های عملکرد',
            # اظهارنامه ارزش افزوده
            'view_vatdeclaration': 'مشاهده لیست اظهارنامه‌های ارزش افزوده',
            'add_vatdeclaration': 'افزودن اظهارنامه ارزش افزوده جدید',
            'change_vatdeclaration': 'ویرایش اظهارنامه‌های ارزش افزوده',
            'delete_vatdeclaration': 'حذف اظهارنامه‌های ارزش افزوده',
            'export_vat': 'خروجی گرفتن از اظهارنامه‌های ارزش افزوده',
            # خدمات اینترنتی
            'view_serviceregistration': 'مشاهده لیست ثبت خدمات',
            'add_serviceregistration': 'افزودن ثبت خدمت جدید',
            'change_serviceregistration': 'ویرایش ثبت‌های خدمت',
            'delete_serviceregistration': 'حذف ثبت‌های خدمت',
            'approve_service': 'تأیید ثبت خدمات',
            # هزینه‌ها
            'view_costregistration': 'مشاهده لیست ثبت هزینه‌ها',
            'add_costregistration': 'افزودن ثبت هزینه جدید',
            'change_costregistration': 'ویرایش ثبت‌های هزینه',
            'delete_costregistration': 'حذف ثبت‌های هزینه',
            'approve_cost': 'تأیید ثبت هزینه‌ها',
            'view_costbaseinfo': 'مشاهده اطلاعات پایه هزینه',
            # باربرگ
            'view_waybill': 'مشاهده لیست باربرگ‌ها',
            'add_waybill': 'افزودن باربرگ جدید',
            'change_waybill': 'ویرایش باربرگ‌ها',
            'delete_waybill': 'حذف باربرگ‌ها',
            'deliver_waybill': 'علامت‌گذاری باربرگ به عنوان تحویل شده',
            # مالی
            'view_servicetype': 'مشاهده انواع خدمات',
            'add_servicetype': 'افزودن نوع خدمت جدید',
            'change_servicetype': 'ویرایش انواع خدمات',
            'delete_servicetype': 'حذف انواع خدمات',
            'view_usercommission': 'مشاهده کمیسیون کاربران',
            'add_usercommission': 'افزودن کمیسیون کاربر',
            'change_usercommission': 'ویرایش کمیسیون کاربران',
            'delete_usercommission': 'حذف کمیسیون کاربران',
            'manage_commissions': 'مدیریت سراسری کمیسیون‌ها',
            'view_usersalary': 'مشاهده گزارش حقوق',
            'calculate_salary': 'محاسبه حقوق',
            'approve_salary': 'تأیید حقوق',
            'pay_salary': 'پرداخت حقوق',
            'delete_usersalary': 'حذف حقوق',
            'delete_salarypayment': 'حذف تاریخچه پرداخت حقوق',
            'recalculate_salary': 'بازمحاسبه حقوق',
            # سایر
            'view_taxpayer': 'مشاهده لیست مؤدیان',
            'add_taxpayer': 'افزودن مؤدی جدید',
            'change_taxpayer': 'ویرایش مؤدیان',
            'delete_taxpayer': 'حذف مؤدیان',
            'view_bankaccount': 'مشاهده حساب‌های بانکی و موجودی',
            'add_bankaccount': 'افزودن حساب بانکی',
            'change_bankaccount': 'ویرایش حساب‌های بانکی',
            'delete_bankaccount': 'حذف حساب‌های بانکی',
        }
        
        for perm in permissions:
            section = 'سایر'
            perm_name = perm.codename
            
            # تعیین بخش
            if 'performance' in perm_name:
                section = 'اظهارنامه عملکرد'
            elif 'vat' in perm_name or 'vatdeclaration' in perm_name:
                section = 'اظهارنامه ارزش افزوده'
            elif 'service' in perm_name and 'type' not in perm_name:
                section = 'خدمات اینترنتی'
            elif 'cost' in perm_name:
                section = 'هزینه‌ها'
            elif 'waybill' in perm_name:
                section = 'باربرگ'
            elif 'salary' in perm_name or 'commission' in perm_name or 'servicetype' in perm_name:
                section = 'مدیریت مالی'
            elif 'profitloss' in perm_name:
                section = 'سود و زیان'
            elif 'taxpayer' in perm_name:
                section = 'مؤدیان'
            elif 'bank' in perm_name:
                section = 'حساب‌های بانکی'
            
            description = descriptions.get(perm_name, f'دسترسی {perm.name}')
            
            grouped[section].append({
                'permission': perm,
                'description': description,
                'name': perm.name
            })
        
        return dict(grouped)
    
    def form_valid(self, form):
        group = form.save()
        messages.success(self.request, f'گروه "{group.name}" با موفقیت ایجاد شد.')
        return super().form_valid(form)


class GroupUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """ویرایش گروه کاربری"""
    permission_required = 'auth.change_group'
    model = Group
    form_class = GroupForm
    template_name = 'core/group_form.html'
    success_url = reverse_lazy('group_list')
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['permissions_grouped'] = self._group_permissions()
        return context
    
    def _group_permissions(self):
        """گروه‌بندی دسترسی‌ها بر اساس بخش‌های مختلف"""
        from django.contrib.auth.models import Permission
        from collections import defaultdict
        
        permissions = Permission.objects.all().order_by('content_type__app_label', 'codename')
        grouped = defaultdict(list)
        
        # تعریف توضیحات فارسی برای هر دسترسی
        descriptions = {
            # اظهارنامه عملکرد
            'view_performancedeclaration': 'مشاهده لیست اظهارنامه‌های عملکرد',
            'add_performancedeclaration': 'افزودن اظهارنامه عملکرد جدید',
            'change_performancedeclaration': 'ویرایش اظهارنامه‌های عملکرد',
            'delete_performancedeclaration': 'حذف اظهارنامه‌های عملکرد',
            'export_performance': 'خروجی گرفتن از اظهارنامه‌های عملکرد',
            # اظهارنامه ارزش افزوده
            'view_vatdeclaration': 'مشاهده لیست اظهارنامه‌های ارزش افزوده',
            'add_vatdeclaration': 'افزودن اظهارنامه ارزش افزوده جدید',
            'change_vatdeclaration': 'ویرایش اظهارنامه‌های ارزش افزوده',
            'delete_vatdeclaration': 'حذف اظهارنامه‌های ارزش افزوده',
            'export_vat': 'خروجی گرفتن از اظهارنامه‌های ارزش افزوده',
            # خدمات اینترنتی
            'view_serviceregistration': 'مشاهده لیست ثبت خدمات',
            'add_serviceregistration': 'افزودن ثبت خدمت جدید',
            'change_serviceregistration': 'ویرایش ثبت‌های خدمت',
            'delete_serviceregistration': 'حذف ثبت‌های خدمت',
            'approve_service': 'تأیید ثبت خدمات',
            # هزینه‌ها
            'view_costregistration': 'مشاهده لیست ثبت هزینه‌ها',
            'add_costregistration': 'افزودن ثبت هزینه جدید',
            'change_costregistration': 'ویرایش ثبت‌های هزینه',
            'delete_costregistration': 'حذف ثبت‌های هزینه',
            'approve_cost': 'تأیید ثبت هزینه‌ها',
            'view_costbaseinfo': 'مشاهده اطلاعات پایه هزینه',
            # باربرگ
            'view_waybill': 'مشاهده لیست باربرگ‌ها',
            'add_waybill': 'افزودن باربرگ جدید',
            'change_waybill': 'ویرایش باربرگ‌ها',
            'delete_waybill': 'حذف باربرگ‌ها',
            'deliver_waybill': 'علامت‌گذاری باربرگ به عنوان تحویل شده',
            # مالی
            'view_servicetype': 'مشاهده انواع خدمات',
            'add_servicetype': 'افزودن نوع خدمت جدید',
            'change_servicetype': 'ویرایش انواع خدمات',
            'delete_servicetype': 'حذف انواع خدمات',
            'view_usercommission': 'مشاهده کمیسیون کاربران',
            'add_usercommission': 'افزودن کمیسیون کاربر',
            'change_usercommission': 'ویرایش کمیسیون کاربران',
            'delete_usercommission': 'حذف کمیسیون کاربران',
            'manage_commissions': 'مدیریت سراسری کمیسیون‌ها',
            'view_usersalary': 'مشاهده گزارش حقوق',
            'calculate_salary': 'محاسبه حقوق',
            'approve_salary': 'تأیید حقوق',
            'pay_salary': 'پرداخت حقوق',
            'delete_usersalary': 'حذف حقوق',
            'delete_salarypayment': 'حذف تاریخچه پرداخت حقوق',
            'recalculate_salary': 'بازمحاسبه حقوق',
            # سایر
            'view_taxpayer': 'مشاهده لیست مؤدیان',
            'add_taxpayer': 'افزودن مؤدی جدید',
            'change_taxpayer': 'ویرایش مؤدیان',
            'delete_taxpayer': 'حذف مؤدیان',
            'view_bankaccount': 'مشاهده حساب‌های بانکی و موجودی',
            'add_bankaccount': 'افزودن حساب بانکی',
            'change_bankaccount': 'ویرایش حساب‌های بانکی',
            'delete_bankaccount': 'حذف حساب‌های بانکی',
        }
        
        for perm in permissions:
            section = 'سایر'
            perm_name = perm.codename
            
            # تعیین بخش
            if 'performance' in perm_name:
                section = 'اظهارنامه عملکرد'
            elif 'vat' in perm_name or 'vatdeclaration' in perm_name:
                section = 'اظهارنامه ارزش افزوده'
            elif 'service' in perm_name and 'type' not in perm_name:
                section = 'خدمات اینترنتی'
            elif 'cost' in perm_name:
                section = 'هزینه‌ها'
            elif 'waybill' in perm_name:
                section = 'باربرگ'
            elif 'salary' in perm_name or 'commission' in perm_name or 'servicetype' in perm_name:
                section = 'مدیریت مالی'
            elif 'profitloss' in perm_name:
                section = 'سود و زیان'
            elif 'taxpayer' in perm_name:
                section = 'مؤدیان'
            elif 'bank' in perm_name:
                section = 'حساب‌های بانکی'
            
            description = descriptions.get(perm_name, f'دسترسی {perm.name}')
            
            grouped[section].append({
                'permission': perm,
                'description': description,
                'name': perm.name
            })
        
        return dict(grouped)
    
    def form_valid(self, form):
        group = form.save()
        messages.success(self.request, f'گروه "{group.name}" با موفقیت به‌روزرسانی شد.')
        return super().form_valid(form)


class GroupDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف گروه کاربری"""
    permission_required = 'auth.delete_group'
    model = Group
    template_name = 'core/group_confirm_delete.html'
    success_url = reverse_lazy('group_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        group = self.get_object()
        messages.success(request, f'گروه "{group.name}" با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class UserDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """جزئیات کاربر"""
    permission_required = 'auth.view_user'
    model = User
    template_name = 'core/user_detail.html'
    context_object_name = 'user_obj'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['groups'] = self.object.groups.all()
        context['user_permissions'] = self.object.user_permissions.all()
        context['groups_permissions'] = Permission.objects.filter(group__user=self.object).distinct()
        return context


# سیستم کمیسیون و حقوق
class ServiceTypeListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_servicetype'
    """لیست انواع خدمات"""
    model = ServiceType
    template_name = 'core/service_type_list.html'
    context_object_name = 'service_types'
    paginate_by = 20
    login_url = '/login/'
    
    def get_queryset(self):
        queryset = ServiceType.objects.all().order_by('name')
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(category__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        return queryset


class ServiceTypeCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_servicetype'
    """ایجاد نوع خدمت جدید"""
    model = ServiceType
    form_class = ServiceTypeForm
    template_name = 'core/service_type_form.html'
    success_url = reverse_lazy('service_type_list')
    login_url = '/login/'
    
    def form_valid(self, form):
        # Auto-generate a name since the name field is hidden
        instance = form.instance
        name_parts = []
        try:
            cat_display = instance.get_category_display()
        except Exception:
            cat_display = str(instance.category)
        name_parts.append(cat_display)
        if instance.category in ('performance', 'vat'):
            name_parts.append(instance.taxpayer.name if instance.taxpayer else 'همه')
        elif instance.category == 'internet_service':
            name_parts.append(instance.service_definition.name if instance.service_definition else 'همه')
        instance.name = ' - '.join(name_parts)
        messages.success(self.request, 'نوع خدمت با موفقیت ایجاد شد.')
        return super().form_valid(form)


class ServiceTypeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_servicetype'
    """ویرایش نوع خدمت"""
    model = ServiceType
    form_class = ServiceTypeForm
    template_name = 'core/service_type_form.html'
    success_url = reverse_lazy('service_type_list')
    login_url = '/login/'
    
    def form_valid(self, form):
        # Rebuild name on update to reflect current selections
        instance = form.instance
        name_parts = []
        try:
            cat_display = instance.get_category_display()
        except Exception:
            cat_display = str(instance.category)
        name_parts.append(cat_display)
        if instance.category in ('performance', 'vat'):
            name_parts.append(instance.taxpayer.name if instance.taxpayer else 'همه')
        elif instance.category == 'internet_service':
            name_parts.append(instance.service_definition.name if instance.service_definition else 'همه')
        instance.name = ' - '.join(name_parts)
        messages.success(self.request, 'نوع خدمت با موفقیت بروزرسانی شد.')
        return super().form_valid(form)


class ServiceTypeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_servicetype'
    """حذف نوع خدمت"""
    model = ServiceType
    template_name = 'core/service_type_confirm_delete.html'
    success_url = reverse_lazy('service_type_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'نوع خدمت با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class UserCommissionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_usercommission'
    """لیست کمیسیون‌های کاربران"""
    model = UserCommission
    template_name = 'core/user_commission_list.html'
    context_object_name = 'commissions'
    paginate_by = 20
    login_url = '/login/'
    
    def get_queryset(self):
        queryset = UserCommission.objects.select_related('user', 'service_type').order_by('-effective_from')
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(user__username__icontains=search_query) |
                Q(user__first_name__icontains=search_query) |
                Q(user__last_name__icontains=search_query) |
                Q(service_type__name__icontains=search_query)
            )
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_commissions'] = UserCommission.objects.count()
        context['active_commissions'] = UserCommission.objects.filter(is_active=True).count()
        return context


class UserCommissionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'core.add_usercommission'
    """ایجاد کمیسیون کاربر"""
    model = UserCommission
    form_class = UserCommissionForm
    template_name = 'core/user_commission_form.html'
    success_url = reverse_lazy('user_commission_list')
    login_url = '/login/'
    
    def form_valid(self, form):
        # Convert Jalali dates if provided in text inputs
        try:
            ef = form.data.get('effective_from')
            et = form.data.get('effective_to')
            import jdatetime
            from datetime import date as _date
            if ef and '/' in ef:
                jy, jm, jd = map(int, ef.split('/'))
                form.instance.effective_from = jdatetime.date(jy, jm, jd).togregorian()
            if et and '/' in et:
                jy, jm, jd = map(int, et.split('/'))
                form.instance.effective_to = jdatetime.date(jy, jm, jd).togregorian()
        except Exception:
            pass
        messages.success(self.request, 'کمیسیون کاربر با موفقیت ایجاد شد.')
        return super().form_valid(form)


class UserCommissionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'core.change_usercommission'
    """ویرایش کمیسیون کاربر"""
    model = UserCommission
    form_class = UserCommissionForm
    template_name = 'core/user_commission_form.html'
    success_url = reverse_lazy('user_commission_list')
    login_url = '/login/'
    
    def form_valid(self, form):
        try:
            ef = form.data.get('effective_from')
            et = form.data.get('effective_to')
            import jdatetime
            if ef and '/' in ef:
                jy, jm, jd = map(int, ef.split('/'))
                form.instance.effective_from = jdatetime.date(jy, jm, jd).togregorian()
            if et and '/' in et:
                jy, jm, jd = map(int, et.split('/'))
                form.instance.effective_to = jdatetime.date(jy, jm, jd).togregorian()
        except Exception:
            pass
        messages.success(self.request, 'کمیسیون کاربر با موفقیت بروزرسانی شد.')
        return super().form_valid(form)


class UserCommissionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_usercommission'
    """حذف کمیسیون کاربر"""
    model = UserCommission
    template_name = 'core/user_commission_confirm_delete.html'
    success_url = reverse_lazy('user_commission_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'کمیسیون کاربر با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


class UserSalaryListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'core.view_usersalary'
    """لیست حقوق‌های کاربران"""
    model = UserSalary
    template_name = 'core/user_salary_list.html'
    context_object_name = 'salaries'
    paginate_by = 20
    login_url = '/login/'
    
    def get_queryset(self):
        queryset = UserSalary.objects.select_related('user').order_by('-period_end')
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(user__username__icontains=search_query) |
                Q(user__first_name__icontains=search_query) |
                Q(user__last_name__icontains=search_query)
            )
        
        status_filter = self.request.GET.get('status', '')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_salaries'] = UserSalary.objects.count()
        context['paid_salaries'] = UserSalary.objects.filter(status='paid').count()
        context['pending_salaries'] = UserSalary.objects.filter(status='pending').count()
        return context


class UserSalaryDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'core.view_usersalary'
    """جزئیات حقوق کاربر"""
    model = UserSalary
    template_name = 'core/user_salary_detail.html'
    context_object_name = 'salary'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_details'] = self.object.payment_details.all()
        context['payments'] = self.object.payments.all()
        # Bank accounts for payment form
        try:
            context['accounts'] = BankAccount.objects.filter(is_active=True)
        except Exception:
            context['accounts'] = []
        # Calculate extra payments: net - (total_commission - deductions)
        try:
            total_commission = float(self.object.total_commission or 0)
            deductions = float(self.object.deductions or 0)
            net = float(self.object.net_salary or 0)
            context['extra_payments_amount'] = net - (total_commission - deductions)
            if context['extra_payments_amount'] < 0:
                context['extra_payments_amount'] = 0
        except Exception:
            context['extra_payments_amount'] = 0
        return context

    def post(self, request, *args, **kwargs):
        """Handle salary payment submission on the detail page."""
        if not request.user.has_perm('core.pay_salary'):
            messages.error(request, 'دسترسی پرداخت حقوق را ندارید.')
            return redirect('user_salary_detail', pk=self.get_object().pk)
        self.object = self.get_object()
        try:
            # Read fields
            amount_str = request.POST.get('pay_amount', '0')
            method = request.POST.get('pay_method')
            bank_account_id = request.POST.get('pay_bank_account')
            paid_at_jalali = request.POST.get('pay_date')
            reference = request.POST.get('pay_reference', '').strip()
            notes = request.POST.get('pay_notes', '').strip()

            # Normalize amount (support Persian digits and commas)
            def normalize_amount(s):
                if not s:
                    return 0
                s = str(s)
                persian = '۰۱۲۳۴۵۶۷۸۹'
                trans = {ord(d): ord(str(i)) for i, d in enumerate(persian)}
                s = s.translate(trans)
                s = s.replace(',', '').replace('\u066C', '').replace('\u066B', '').strip()
                return float(s or 0)

            amount_val = normalize_amount(amount_str)

            # Parse Jalali date (with optional time)
            from django.utils import timezone
            import jdatetime
            if paid_at_jalali:
                paid_at_jalali = paid_at_jalali.strip()
                # Normalize digits
                persian = '۰۱۲۳۴۵۶۷۸۹'
                trans = {ord(d): ord(str(i)) for i, d in enumerate(persian)}
                paid_at_norm = paid_at_jalali.translate(trans)
                parts = paid_at_norm.split(' ')
                date_part = parts[0]
                time_part = parts[1] if len(parts) > 1 else '12:00'
                y, m, d = map(int, date_part.split('/'))
                hh, mm = map(int, time_part.split(':'))
                jdt = jdatetime.datetime(y, m, d, hh, mm)
                paid_at = jdt.togregorian()
                if timezone.is_naive(paid_at):
                    paid_at = timezone.make_aware(paid_at)
            else:
                paid_at = timezone.now()

            sp = SalaryPayment.objects.create(
                salary=self.object,
                amount=amount_val,
                payment_method=method or 'cash',
                payment_date=paid_at.date(),
                reference=reference,
                bank_account_id=int(bank_account_id) if bank_account_id else None,
                notes=notes,
            )

            # Update salary status if fully paid
            total_paid = self.object.payments.aggregate(total=Sum('amount'))['total'] or 0
            if float(total_paid) >= float(self.object.net_salary or 0):
                self.object.status = 'paid'
            elif total_paid > 0:
                self.object.status = 'approved'
            self.object.save(update_fields=['status'])

            messages.success(request, 'پرداخت حقوق با موفقیت ثبت شد.')
        except Exception as e:
            messages.error(request, f'خطا در ثبت پرداخت: {str(e)}')
        return redirect('user_salary_detail', pk=self.object.pk)


class UserSalaryDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_usersalary'
    """حذف حقوق کاربر"""
    model = UserSalary
    template_name = 'core/user_salary_confirm_delete.html'
    success_url = reverse_lazy('user_salary_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'حقوق انتخاب‌شده حذف شد.')
        return super().delete(request, *args, **kwargs)


class SalaryPaymentDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'core.delete_salarypayment'
    """حذف یک پرداخت حقوق"""
    model = SalaryPayment
    template_name = 'core/salary_payment_confirm_delete.html'
    login_url = '/login/'

    def get_success_url(self):
        salary = self.object.salary
        return reverse_lazy('user_salary_detail', kwargs={'pk': salary.pk})

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        salary = self.object.salary
        response = super().delete(request, *args, **kwargs)
        # Recalculate status after deletion
        total_paid = salary.payments.aggregate(total=Sum('amount'))['total'] or 0
        if float(total_paid) <= 0:
            salary.status = 'calculated'
        elif float(total_paid) >= float(salary.net_salary or 0):
            salary.status = 'paid'
        else:
            salary.status = 'approved'
        salary.save(update_fields=['status'])
        messages.success(request, 'پرداخت حذف شد.')
        return response


class RecalculateSalaryView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'core.recalculate_salary'
    login_url = '/login/'

    def post(self, request, pk):
        salary = get_object_or_404(UserSalary, pk=pk)
        user = salary.user
        period_start = salary.period_start
        period_end = salary.period_end

        # Preserve existing manual inputs
        existing_deductions = float(salary.deductions or 0)
        # Derive extra payments from current net
        try:
            extra_current = float(salary.net_salary or 0) - (float(salary.total_commission or 0) - existing_deductions)
            if extra_current < 0:
                extra_current = 0
        except Exception:
            extra_current = 0

        # Clear previous details
        salary.payment_details.all().delete()

        total_income = 0
        total_commission = 0

        # Performance declarations - base on received payments
        for st in ServiceType.objects.filter(category='performance', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user, service_type=st, is_active=True, effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            decl_qs = PerformanceDeclaration.objects.filter(status='submitted', created_by=user)
            if st.taxpayer_id:
                decl_qs = decl_qs.filter(taxpayer_id=st.taxpayer_id)
            perf_pay_qs = PerformancePayment.objects.filter(
                declaration__in=decl_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            perf_total = perf_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if perf_total and float(perf_total) > 0:
                commission_amount = float(perf_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(perf_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=perf_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=perf_pay_qs.count()
                )

        # VAT declarations - base on received payments
        for st in ServiceType.objects.filter(category='vat', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user, service_type=st, is_active=True, effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            decl_qs = VATDeclaration.objects.filter(status='submitted', created_by=user)
            if st.taxpayer_id:
                decl_qs = decl_qs.filter(taxpayer_id=st.taxpayer_id)
            vat_pay_qs = VATPayment.objects.filter(
                declaration__in=decl_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            vat_total = vat_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if vat_total and float(vat_total) > 0:
                commission_amount = float(vat_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(vat_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=vat_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=vat_pay_qs.count()
                )

        # Internet services - base on received payments
        for st in ServiceType.objects.filter(category='internet_service', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user, service_type=st, is_active=True, effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            svc_qs = ServiceRegistration.objects.filter(active=True, created_by=user)
            if st.service_definition_id:
                svc_qs = svc_qs.filter(service_definition_id=st.service_definition_id)
            svc_pay_qs = ServicePayment.objects.filter(
                service__in=svc_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            internet_total = svc_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if internet_total and float(internet_total) > 0:
                commission_amount = float(internet_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(internet_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=internet_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=svc_pay_qs.count()
                )

        # Waybills
        for st in ServiceType.objects.filter(category='waybill', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user, service_type=st, is_active=True, effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            wb_qs = Waybill.objects.filter(
                issue_date__date__gte=period_start,
                issue_date__date__lte=period_end,
                status__in=['in_transit', 'delivered'],
                created_by=user,
            )
            if st.taxpayer_id:
                wb_qs = wb_qs.filter(taxpayer_id=st.taxpayer_id)
            waybill_total = wb_qs.aggregate(total=Sum('service_amount'))['total'] or 0
            if waybill_total and float(waybill_total) > 0:
                commission_amount = float(waybill_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(waybill_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=waybill_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=wb_qs.count()
                )

        # Update salary totals preserving deductions and extra
        salary.total_income = total_income
        salary.total_commission = total_commission
        salary.deductions = existing_deductions
        salary.net_salary = total_commission - existing_deductions + extra_current
        salary.save()

        # Update status vs paid
        total_paid = salary.payments.aggregate(total=Sum('amount'))['total'] or 0
        if float(total_paid) <= 0:
            salary.status = 'calculated'
        elif float(total_paid) >= float(salary.net_salary or 0):
            salary.status = 'paid'
        else:
            salary.status = 'approved'
        salary.save(update_fields=['status'])

        messages.success(request, 'حقوق بر اساس داده‌های فعلی بازمحاسبه شد.')
        return redirect('user_salary_detail', pk=salary.pk)


class SalaryCalculateView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    permission_required = 'core.calculate_salary'
    """محاسبه حقوق کاربران"""
    template_name = 'core/salary_calculate.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['users'] = User.objects.filter(is_active=True)
        context['service_types'] = ServiceType.objects.filter(is_active=True)
        return context
    
    def post(self, request, *args, **kwargs):
        """محاسبه حقوق برای دوره انتخاب‌شده"""
        from datetime import datetime
        import jdatetime
        
        user_id = request.POST.get('user_id')
        period_start_str = request.POST.get('period_start')
        period_end_str = request.POST.get('period_end')
        
        if not user_id or not period_start_str or not period_end_str:
            messages.error(request, 'لطفاً تمام فیلدها را پر کنید.')
            return redirect('salary_calculate')
        
        try:
            user = User.objects.get(pk=user_id)
            # Accept Gregorian (YYYY-MM-DD) or Jalali (YYYY/MM/DD [HH:MM])
            if '/' in period_start_str:
                ps = period_start_str.strip().split(' ')[0]
                pe = period_end_str.strip().split(' ')[0]
                jy_s, jm_s, jd_s = map(int, ps.split('/'))
                jy_e, jm_e, jd_e = map(int, pe.split('/'))
                period_start = jdatetime.date(jy_s, jm_s, jd_s).togregorian()
                period_end = jdatetime.date(jy_e, jm_e, jd_e).togregorian()
            else:
                period_start = datetime.strptime(period_start_str, '%Y-%m-%d').date()
                period_end = datetime.strptime(period_end_str, '%Y-%m-%d').date()
        except Exception as e:
            messages.error(request, f'خطا در اطلاعات ورودی: {str(e)}')
            return redirect('salary_calculate')
        
        # بررسی وجود حقوق قبلی برای این دوره
        existing_salary = UserSalary.objects.filter(
            user=user,
            period_start=period_start,
            period_end=period_end
        ).first()
        
        if existing_salary:
            messages.warning(request, f'حقوق برای این دوره قبلاً محاسبه شده است. به صفحه جزئیات هدایت می‌شوید.')
            return redirect('user_salary_detail', pk=existing_salary.pk)
        
        # ایجاد حقوق جدید
        salary = UserSalary.objects.create(
            user=user,
            period_start=period_start,
            period_end=period_end,
            status='calculated'
        )
        
        total_income = 0
        total_commission = 0
        
        # محاسبه کمیسیون از اظهارنامه‌های عملکرد بر مبنای پرداخت‌ها
        for st in ServiceType.objects.filter(category='performance', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user,
                service_type=st,
                is_active=True,
                effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            decl_qs = PerformanceDeclaration.objects.filter(status='submitted', created_by=user)
            if st.taxpayer_id:
                decl_qs = decl_qs.filter(taxpayer_id=st.taxpayer_id)
            perf_pay_qs = PerformancePayment.objects.filter(
                declaration__in=decl_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            perf_total = perf_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if perf_total and float(perf_total) > 0:
                commission_amount = float(perf_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(perf_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=perf_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=perf_pay_qs.count()
                )
        
        # محاسبه کمیسیون از اظهارنامه‌های ارزش افزوده بر مبنای پرداخت‌ها
        for st in ServiceType.objects.filter(category='vat', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user,
                service_type=st,
                is_active=True,
                effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            decl_qs = VATDeclaration.objects.filter(status='submitted', created_by=user)
            if st.taxpayer_id:
                decl_qs = decl_qs.filter(taxpayer_id=st.taxpayer_id)
            vat_pay_qs = VATPayment.objects.filter(
                declaration__in=decl_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            vat_total = vat_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if vat_total and float(vat_total) > 0:
                commission_amount = float(vat_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(vat_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=vat_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=vat_pay_qs.count()
                )
        
        # محاسبه کمیسیون از خدمات اینترنتی بر مبنای پرداخت‌ها
        for st in ServiceType.objects.filter(category='internet_service', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user,
                service_type=st,
                is_active=True,
                effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            svc_qs = ServiceRegistration.objects.filter(active=True, created_by=user)
            if st.service_definition_id:
                svc_qs = svc_qs.filter(service_definition_id=st.service_definition_id)
            svc_pay_qs = ServicePayment.objects.filter(
                service__in=svc_qs,
                paid_at__date__gte=period_start,
                paid_at__date__lte=period_end,
            )
            internet_total = svc_pay_qs.aggregate(total=Sum('amount'))['total'] or 0
            if internet_total and float(internet_total) > 0:
                commission_amount = float(internet_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(internet_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=internet_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=svc_pay_qs.count()
                )
        
        # محاسبه کمیسیون از باربرگ‌ها
        for st in ServiceType.objects.filter(category='waybill', is_active=True):
            commission_qs = UserCommission.objects.filter(
                user=user,
                service_type=st,
                is_active=True,
                effective_from__lte=period_end
            ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=period_start))
            if not commission_qs.exists():
                continue
            commission_obj = commission_qs.first()
            wb_qs = Waybill.objects.filter(
                issue_date__date__gte=period_start,
                issue_date__date__lte=period_end,
                status__in=['in_transit', 'delivered']
            )
            wb_qs = wb_qs.filter(created_by=user)
            if st.taxpayer_id:
                wb_qs = wb_qs.filter(taxpayer_id=st.taxpayer_id)
            waybill_total = wb_qs.aggregate(total=Sum('service_amount'))['total'] or 0
            if waybill_total and float(waybill_total) > 0:
                commission_amount = float(waybill_total) * float(commission_obj.commission_percentage) / 100
                total_income += float(waybill_total)
                total_commission += commission_amount
                SalaryPaymentDetail.objects.create(
                    salary=salary,
                    service_type=st,
                    income_amount=waybill_total,
                    commission_percentage=commission_obj.commission_percentage,
                    commission_amount=commission_amount,
                    count=wb_qs.count()
                )
        
        # به‌روزرسانی مبالغ کل
        salary.total_income = total_income
        salary.total_commission = total_commission

        # مقادیر ورودی کسورات و اضافه واریزی
        deductions_str = request.POST.get('deductions', '0')
        extra_payments_str = request.POST.get('extra_payments', '0')

        def normalize_amount(s):
            if not s:
                return 0
            s = str(s)
            persian = '۰۱۲۳۴۵۶۷۸۹'
            trans = {ord(d): ord(str(i)) for i, d in enumerate(persian)}
            s = s.translate(trans)
            s = s.replace(',', '').replace('\u066C', '').replace('\u066B', '').strip()
            try:
                return float(s) if s else 0
            except Exception:
                return 0

        deductions_val = normalize_amount(deductions_str)
        extra_val = normalize_amount(extra_payments_str)

        salary.deductions = deductions_val
        salary.calculate_net_salary()  # net = total_commission - deductions
        salary.net_salary = salary.net_salary + extra_val
        # یادداشت‌ها
        notes = request.POST.get('notes', '').strip()
        if notes:
            salary.notes = notes
        salary.save()
        
        messages.success(request, f'حقوق {user.get_full_name() or user.username} برای دوره {period_start} تا {period_end} محاسبه شد.')
        return redirect('user_salary_detail', pk=salary.pk)


class ProfitLossCalculateView(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    """محاسبه سود و زیان"""
    permission_required = 'core.create_profitlossreport'
    template_name = 'core/profit_loss_calculate.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # لیست گزارش‌های قبلی
        context['reports'] = ProfitLossReport.objects.all()[:10]
        return context
    
    def post(self, request, *args, **kwargs):
        """محاسبه سود و زیان برای دوره انتخاب‌شده"""
        from datetime import datetime
        import jdatetime
        from decimal import Decimal
        
        title = request.POST.get('title', '').strip()
        period_start_str = request.POST.get('period_start')
        period_end_str = request.POST.get('period_end')
        
        if not title or not period_start_str or not period_end_str:
            messages.error(request, 'لطفاً تمام فیلدها را پر کنید.')
            return redirect('profit_loss_calculate')
        
        try:
            # تبدیل تاریخ شمسی به میلادی
            if '/' in period_start_str:
                ps = period_start_str.strip().split(' ')[0]
                pe = period_end_str.strip().split(' ')[0]
                jy_s, jm_s, jd_s = map(int, ps.split('/'))
                jy_e, jm_e, jd_e = map(int, pe.split('/'))
                period_start = jdatetime.date(jy_s, jm_s, jd_s).togregorian()
                period_end = jdatetime.date(jy_e, jm_e, jd_e).togregorian()
            else:
                period_start = datetime.strptime(period_start_str, '%Y-%m-%d').date()
                period_end = datetime.strptime(period_end_str, '%Y-%m-%d').date()
        except Exception as e:
            messages.error(request, f'خطا در اطلاعات ورودی: {str(e)}')
            return redirect('profit_loss_calculate')
        
        # محاسبه درآمدها
        # درآمد از اظهارنامه عملکرد
        performance_payments = PerformancePayment.objects.filter(
            paid_at__date__gte=period_start,
            paid_at__date__lte=period_end
        )
        performance_income = performance_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # درآمد از اظهارنامه ارزش افزوده
        vat_payments = VATPayment.objects.filter(
            paid_at__date__gte=period_start,
            paid_at__date__lte=period_end
        )
        vat_income = vat_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # درآمد از خدمات اینترنتی
        service_payments = ServicePayment.objects.filter(
            paid_at__date__gte=period_start,
            paid_at__date__lte=period_end
        )
        service_income = service_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # درآمد از باربرگ
        waybill_payments = WaybillPayment.objects.filter(
            paid_at__date__gte=period_start,
            paid_at__date__lte=period_end
        )
        waybill_income = waybill_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # محاسبه هزینه‌ها
        # هزینه‌های ثبت شده
        cost_payments = CostPayment.objects.filter(
            paid_at__date__gte=period_start,
            paid_at__date__lte=period_end
        )
        cost_expenses = cost_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # هزینه‌های حقوق
        salary_payments = SalaryPayment.objects.filter(
            payment_date__gte=period_start,
            payment_date__lte=period_end
        )
        salary_expenses = salary_payments.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # ایجاد گزارش
        report = ProfitLossReport.objects.create(
            title=title,
            period_start=period_start,
            period_end=period_end,
            performance_income=performance_income,
            vat_income=vat_income,
            service_income=service_income,
            waybill_income=waybill_income,
            cost_expenses=cost_expenses,
            salary_expenses=salary_expenses,
            created_by=request.user,
            status='draft'
        )
        
        # محاسبه کل‌ها
        report.calculate_totals()
        
        messages.success(request, f'گزارش سود و زیان "{title}" با موفقیت ایجاد شد.')
        return redirect('profit_loss_detail', pk=report.pk)


class ProfitLossListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """لیست گزارش‌های سود و زیان"""
    permission_required = 'core.view_profitlossreport'
    model = ProfitLossReport
    template_name = 'core/profit_loss_list.html'
    context_object_name = 'reports'
    login_url = '/login/'
    paginate_by = 20
    
    def get_queryset(self):
        return ProfitLossReport.objects.all()


class ProfitLossDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """جزئیات گزارش سود و زیان"""
    permission_required = 'core.view_profitlossreport'
    model = ProfitLossReport
    template_name = 'core/profit_loss_detail.html'
    context_object_name = 'report'
    login_url = '/login/'


class ProfitLossPrintView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """صفحه چاپ گزارش سود و زیان"""
    permission_required = 'core.view_profitlossreport'
    model = ProfitLossReport
    template_name = 'core/profit_loss_print.html'
    context_object_name = 'report'
    login_url = '/login/'


class ProfitLossDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """حذف گزارش سود و زیان"""
    permission_required = 'core.delete_profitlossreport'
    model = ProfitLossReport
    template_name = 'core/profit_loss_confirm_delete.html'
    success_url = reverse_lazy('profit_loss_list')
    login_url = '/login/'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'گزارش سود و زیان با موفقیت حذف شد.')
        return super().delete(request, *args, **kwargs)


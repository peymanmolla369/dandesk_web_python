from django.contrib import admin
from .models import (
    Taxpayer, PerformanceDeclaration, VATDeclaration, VATPayment,
    Objection, DeclarationAppointment, BaseInfo, ServiceDefinition,
    ServiceRegistration, ServicePayment, PerformancePayment, AlertSettings,
    CostRegistration, CostPayment, Waybill, WaybillPayment, WaybillCustomer, UserProfile,
    ServiceType, UserCommission, UserSalary, SalaryPaymentDetail, SalaryPayment
)


@admin.register(Taxpayer)
class TaxpayerAdmin(admin.ModelAdmin):
    list_display = ['name', 'national_id', 'registration_no', 'guild', 'person_type', 'mytax_username', 'mytax_password', 'economic_username', 'economic_code', 'vat_username', 'is_vat_subject', 'is_payroll_subject', 'phone', 'created_at']
    search_fields = ['name', 'national_id', 'registration_no', 'phone', 'email', 'guild', 'mytax_username', 'economic_username', 'economic_code', 'vat_username']
    list_filter = ['created_at', 'person_type', 'is_vat_subject', 'is_payroll_subject']
    fieldsets = (
        (None, {
            'fields': ('name', 'national_id', 'registration_no', 'person_type', 'guild')
        }),
        ('اطلاعات تماس', {
            'fields': ('phone', 'email', 'address')
        }),
        ('حساب کاربری mytax', {
            'classes': ('collapse',),
            'fields': ('mytax_username', 'mytax_password')
        }),
        ('اطلاعات اقتصادی', {
            'classes': ('collapse',),
            'fields': ('economic_username', 'economic_password', 'economic_code')
        }),
        ('حساب کاربری ارزش افزوده', {
            'classes': ('collapse',),
            'fields': ('vat_username', 'vat_password')
        }),
        ('وضعیت‌ها', {
            'fields': ('is_vat_subject', 'is_payroll_subject')
        }),
        ('سیستم', {
            'fields': ('created_at',),
        }),
    )
    readonly_fields = ('created_at',)
    ordering = ['-created_at']


class PerformancePaymentInline(admin.TabularInline):
    model = PerformancePayment
    extra = 1
    fields = ('amount', 'method', 'paid_at', 'reference', 'note')


@admin.register(PerformanceDeclaration)
class PerformanceDeclarationAdmin(admin.ModelAdmin):
    list_display = ['taxpayer', 'declaration_type', 'fiscal_year', 'status', 'submission_cost', 'submitted_at']
    search_fields = ['taxpayer__name', 'taxpayer__national_id']
    list_filter = ['status', 'declaration_type', 'fiscal_year', 'submitted_at']
    ordering = ['-submitted_at']
    date_hierarchy = 'submitted_at'
    inlines = [PerformancePaymentInline]


@admin.register(PerformancePayment)
class PerformancePaymentAdmin(admin.ModelAdmin):
    list_display = ['declaration', 'amount', 'method', 'paid_at', 'reference']
    list_filter = ['method', 'paid_at']
    search_fields = ['reference', 'declaration__taxpayer__name', 'declaration__fiscal_year']


class VATPaymentInline(admin.TabularInline):
    model = VATPayment
    extra = 1
    fields = ('amount', 'method', 'paid_at')


@admin.register(VATDeclaration)
class VATDeclarationAdmin(admin.ModelAdmin):
    list_display = ['taxpayer', 'fiscal_year', 'period', 'status', 'submission_cost', 'total_vat', 'submitted_at']
    search_fields = ['taxpayer__name', 'taxpayer__national_id', 'period', 'fiscal_year']
    list_filter = ['status', 'fiscal_year', 'submitted_at']
    ordering = ['-submitted_at']
    date_hierarchy = 'submitted_at'
    inlines = [VATPaymentInline]


@admin.register(VATPayment)
class VATPaymentAdmin(admin.ModelAdmin):
    list_display = ['declaration', 'amount', 'method', 'paid_at']
    list_filter = ['method', 'paid_at']
    search_fields = ['declaration__taxpayer__name', 'declaration__fiscal_year']


@admin.register(Objection)
class ObjectionAdmin(admin.ModelAdmin):
    list_display = ['taxpayer', 'declaration_type', 'declaration_id', 'status', 'filed_at']
    search_fields = ['taxpayer__name', 'taxpayer__national_id', 'text']
    list_filter = ['status', 'declaration_type', 'filed_at']
    ordering = ['-filed_at']
    date_hierarchy = 'filed_at'


@admin.register(DeclarationAppointment)
class DeclarationAppointmentAdmin(admin.ModelAdmin):
    list_display = ['taxpayer', 'date', 'time_slot', 'status']
    search_fields = ['taxpayer__name', 'taxpayer__national_id']
    list_filter = ['status', 'date']
    ordering = ['-date', 'time_slot']
    date_hierarchy = 'date'


@admin.register(BaseInfo)
class BaseInfoAdmin(admin.ModelAdmin):
    list_display = ['service_type', 'tariff', 'description']
    search_fields = ['service_type', 'description']
    ordering = ['service_type']


@admin.register(ServiceDefinition)
class ServiceDefinitionAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_price', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['is_active', 'created_at']
    ordering = ['name']
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'base_price', 'is_active')
        }),
        ('سیستم', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


class ServicePaymentInline(admin.TabularInline):
    model = ServicePayment
    extra = 1
    fields = ('amount', 'method', 'paid_at', 'notes')

@admin.register(ServiceRegistration)
class ServiceRegistrationAdmin(admin.ModelAdmin):
    list_display = ['taxpayer', 'service_name', 'service_amount', 'active', 'registered_at']
    search_fields = ['taxpayer__name', 'taxpayer__national_id', 'service_name']
    list_filter = ['active', 'registered_at']
    ordering = ['-registered_at']
    date_hierarchy = 'registered_at'
    inlines = [ServicePaymentInline]

@admin.register(ServicePayment)
class ServicePaymentAdmin(admin.ModelAdmin):
    list_display = ['service', 'amount', 'method', 'paid_at']
    list_filter = ['method', 'paid_at']
    search_fields = ['service__taxpayer__name', 'service__service_name']


@admin.register(AlertSettings)
class AlertSettingsAdmin(admin.ModelAdmin):
    list_display = ['declaration_deadline', 'alert_days_before', 'is_active', 'updated_at']
    list_filter = ['is_active', 'updated_at']
    fieldsets = (
        ('تنظیمات اعلان', {
            'fields': ('declaration_deadline', 'alert_days_before', 'is_active')
        }),
    )
    
    def has_add_permission(self, request):
        # فقط یک نمونه از تنظیمات مجاز است
        return not AlertSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # جلوگیری از حذف تنظیمات
        return False


@admin.register(CostRegistration)
class CostRegistrationAdmin(admin.ModelAdmin):
    list_display = ['cost_name', 'cost_amount', 'taxpayer', 'bank_account', 'registered_at', 'active']
    list_filter = ['active', 'registered_at']
    search_fields = ['cost_name', 'taxpayer__name']
    ordering = ['-registered_at']


@admin.register(CostPayment)
class CostPaymentAdmin(admin.ModelAdmin):
    list_display = ['cost', 'amount', 'method', 'paid_at']
    list_filter = ['method', 'paid_at']
    search_fields = ['cost__cost_name', 'cost__taxpayer__name']
    ordering = ['-paid_at']


@admin.register(WaybillCustomer)
class WaybillCustomerAdmin(admin.ModelAdmin):
    list_display = ['owner_full_name', 'driver_full_name', 'driver_phone', 'start_date', 'is_active', 'created_at']
    search_fields = ['owner_full_name', 'owner_national_id', 'driver_full_name', 'driver_national_id', 'driver_phone']
    list_filter = ['is_active', 'start_date', 'created_at']
    ordering = ['-created_at']
    fieldsets = (
        ('اطلاعات مالک', {
            'fields': ('owner_full_name', 'owner_national_id')
        }),
        ('اطلاعات راننده', {
            'fields': ('driver_full_name', 'driver_national_id', 'driver_phone', 'driver_password')
        }),
        ('اطلاعات عملکرد', {
            'fields': ('first_performance_liters', 'second_performance_liters')
        }),
        ('تاریخ‌ها', {
            'fields': ('start_date', 'end_date', 'is_active')
        }),
    )


class WaybillPaymentInline(admin.TabularInline):
    model = WaybillPayment
    extra = 1
    fields = ('amount', 'method', 'paid_at', 'bank_account', 'reference', 'note')


@admin.register(Waybill)
class WaybillAdmin(admin.ModelAdmin):
    list_display = ['waybill_number', 'taxpayer', 'origin', 'destination', 'status', 'service_amount', 'issue_date', 'created_at']
    search_fields = ['waybill_number', 'taxpayer__name', 'origin', 'destination', 'driver_name', 'vehicle_plate']
    list_filter = ['status', 'issue_date', 'created_at']
    ordering = ['-created_at']
    date_hierarchy = 'issue_date'
    inlines = [WaybillPaymentInline]
    fieldsets = (
        ('اطلاعات پایه', {
            'fields': ('taxpayer', 'waybill_number', 'status')
        }),
        ('مسیر و محموله', {
            'fields': ('origin', 'destination', 'cargo_description', 'weight')
        }),
        ('اطلاعات راننده و خودرو', {
            'fields': ('driver_name', 'vehicle_plate')
        }),
        ('اطلاعات مالی', {
            'fields': ('service_amount', 'bank_account')
        }),
        ('تاریخ‌ها', {
            'fields': ('issue_date', 'delivery_date')
        }),
        ('یادداشت‌ها', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )


@admin.register(WaybillPayment)
class WaybillPaymentAdmin(admin.ModelAdmin):
    list_display = ['waybill', 'amount', 'method', 'paid_at', 'bank_account', 'reference']
    list_filter = ['method', 'paid_at']
    search_fields = ['waybill__waybill_number', 'reference', 'waybill__taxpayer__name']
    ordering = ['-paid_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'national_id', 'is_active', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'phone', 'national_id']
    list_filter = ['is_active', 'created_at']
    ordering = ['-created_at']
    fieldsets = (
        ('کاربر', {
            'fields': ('user',)
        }),
        ('اطلاعات تماس', {
            'fields': ('phone', 'national_id', 'address')
        }),
        ('وضعیت', {
            'fields': ('is_active',)
        }),
        ('سیستم', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


# سیستم کمیسیون و حقوق
@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active', 'created_at']
    search_fields = ['name', 'category']
    list_filter = ['category', 'is_active', 'created_at']
    ordering = ['name']
    fieldsets = (
        (None, {
            'fields': ('name', 'category', 'description', 'is_active')
        }),
        ('سیستم', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(UserCommission)
class UserCommissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'service_type', 'commission_percentage', 'effective_from', 'effective_to', 'is_active']
    search_fields = ['user__username', 'service_type__name']
    list_filter = ['is_active', 'effective_from', 'service_type__category']
    ordering = ['-effective_from']
    fieldsets = (
        (None, {
            'fields': ('user', 'service_type', 'commission_percentage')
        }),
        ('دوره اثر', {
            'fields': ('effective_from', 'effective_to', 'is_active')
        }),
        ('یادداشت', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('سیستم', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


class SalaryPaymentDetailInline(admin.TabularInline):
    model = SalaryPaymentDetail
    extra = 0
    fields = ('service_type', 'income_amount', 'commission_percentage', 'commission_amount', 'count')
    readonly_fields = ('commission_amount',)


class SalaryPaymentInline(admin.TabularInline):
    model = SalaryPayment
    extra = 0
    fields = ('amount', 'payment_method', 'payment_date', 'reference')


@admin.register(UserSalary)
class UserSalaryAdmin(admin.ModelAdmin):
    list_display = ['user', 'period_start', 'period_end', 'total_commission', 'deductions', 'net_salary', 'status']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    list_filter = ['status', 'period_start', 'period_end']
    ordering = ['-period_end']
    fieldsets = (
        (None, {
            'fields': ('user', 'period_start', 'period_end', 'status')
        }),
        ('مبالغ', {
            'fields': ('total_income', 'total_commission', 'deductions', 'net_salary')
        }),
        ('یادداشت', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('سیستم', {
            'fields': ('calculated_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('net_salary', 'calculated_at', 'updated_at')
    inlines = [SalaryPaymentDetailInline, SalaryPaymentInline]


@admin.register(SalaryPaymentDetail)
class SalaryPaymentDetailAdmin(admin.ModelAdmin):
    list_display = ['salary', 'service_type', 'income_amount', 'commission_percentage', 'commission_amount', 'count']
    list_filter = ['service_type', 'salary__period_start']
    search_fields = ['salary__user__username', 'service_type__name']
    ordering = ['-id']
    readonly_fields = ('commission_amount',)


@admin.register(SalaryPayment)
class SalaryPaymentAdmin(admin.ModelAdmin):
    list_display = ['salary', 'amount', 'payment_method', 'payment_date', 'reference']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['salary__user__username', 'reference']
    ordering = ['-payment_date']
    fieldsets = (
        (None, {
            'fields': ('salary', 'amount', 'payment_method')
        }),
        ('اطلاعات پرداخت', {
            'fields': ('payment_date', 'reference', 'bank_account')
        }),
        ('یادداشت', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('سیستم', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)



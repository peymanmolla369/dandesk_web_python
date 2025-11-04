from django import template

register = template.Library()


PERMISSION_FA = {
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
    'add_costbaseinfo': 'افزودن اطلاعات پایه هزینه',
    'change_costbaseinfo': 'ویرایش اطلاعات پایه هزینه',
    'delete_costbaseinfo': 'حذف اطلاعات پایه هزینه',

    # باربرگ
    'view_waybill': 'مشاهده لیست باربرگ‌ها',
    'add_waybill': 'افزودن باربرگ جدید',
    'change_waybill': 'ویرایش باربرگ‌ها',
    'delete_waybill': 'حذف باربرگ‌ها',
    'deliver_waybill': 'علامت‌گذاری باربرگ به عنوان تحویل شده',
    'view_waybillcustomer': 'مشاهده مشتریان باربرگ',
    'add_waybillcustomer': 'افزودن مشتری باربرگ',
    'change_waybillcustomer': 'ویرایش مشتری باربرگ',
    'delete_waybillcustomer': 'حذف مشتری باربرگ',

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
    # سود و زیان
    'view_profitlossreport': 'مشاهده گزارش سود و زیان',
    'add_profitlossreport': 'افزودن گزارش سود و زیان',
    'change_profitlossreport': 'ویرایش گزارش سود و زیان',
    'delete_profitlossreport': 'حذف گزارش سود و زیان',
    'create_profitlossreport': 'ایجاد گزارش سود و زیان',
    'export_profitloss': 'خروجی گرفتن از گزارش سود و زیان',

    # پرداخت‌های باربرگ
    'view_waybillpayment': 'مشاهده پرداخت‌های باربرگ',
    'add_waybillpayment': 'افزودن پرداخت باربرگ',
    'change_waybillpayment': 'ویرایش پرداخت‌های باربرگ',
    'delete_waybillpayment': 'حذف پرداخت‌های باربرگ',

    # پرداخت‌های ارزش افزوده
    'view_vatpayment': 'مشاهده پرداخت‌های ارزش افزوده',
    'add_vatpayment': 'افزودن پرداخت ارزش افزوده',
    'change_vatpayment': 'ویرایش پرداخت‌های ارزش افزوده',
    'delete_vatpayment': 'حذف پرداخت‌های ارزش افزوده',

    # جزئیات پرداخت حقوق (در صورت وجود مدل جداگانه)
    'view_salarypaymentdetail': 'مشاهده جزئیات پرداخت حقوق',
    'add_salarypaymentdetail': 'افزودن جزئیات پرداخت حقوق',
    'change_salarypaymentdetail': 'ویرایش جزئیات پرداخت حقوق',
    'delete_salarypaymentdetail': 'حذف جزئیات پرداخت حقوق',

    # مؤدیان
    'view_taxpayer': 'مشاهده لیست مؤدیان',
    'add_taxpayer': 'افزودن مؤدی جدید',
    'change_taxpayer': 'ویرایش مؤدیان',
    'delete_taxpayer': 'حذف مؤدیان',

    # حساب‌های بانکی
    'view_bankaccount': 'مشاهده حساب‌های بانکی و موجودی',
    'add_bankaccount': 'افزودن حساب بانکی',
    'change_bankaccount': 'ویرایش حساب‌های بانکی',
    'delete_bankaccount': 'حذف حساب‌های بانکی',

    # خدمات و تعاریف
    'view_servicedefinition': 'مشاهده تعاریف خدمات',
    'add_servicedefinition': 'افزودن تعریف خدمت',
    'change_servicedefinition': 'ویرایش تعاریف خدمات',
    'delete_servicedefinition': 'حذف تعاریف خدمات',

    # اطلاعات پایه
    'view_baseinfo': 'مشاهده اطلاعات پایه',
    'add_baseinfo': 'افزودن اطلاعات پایه',
    'change_baseinfo': 'ویرایش اطلاعات پایه',
    'delete_baseinfo': 'حذف اطلاعات پایه',

    # پرداخت‌ها
    'view_servicepayment': 'مشاهده پرداخت‌های خدمت',
    'add_servicepayment': 'افزودن پرداخت خدمت',
    'change_servicepayment': 'ویرایش پرداخت‌های خدمت',
    'delete_servicepayment': 'حذف پرداخت‌های خدمت',
    'view_costpayment': 'مشاهده پرداخت‌های هزینه',
    'add_costpayment': 'افزودن پرداخت هزینه',
    'change_costpayment': 'ویرایش پرداخت‌های هزینه',
    'delete_costpayment': 'حذف پرداخت‌های هزینه',
    'view_performancepayment': 'مشاهده پرداخت‌های اظهارنامه عملکرد',
    'add_performancepayment': 'افزودن پرداخت اظهارنامه عملکرد',
    'change_performancepayment': 'ویرایش پرداخت‌های اظهارنامه عملکرد',
    'delete_performancepayment': 'حذف پرداخت‌های اظهارنامه عملکرد',

    # سایر موارد
    'view_objection': 'مشاهده اعتراضات',
    'add_objection': 'افزودن اعتراض',
    'change_objection': 'ویرایش اعتراضات',
    'delete_objection': 'حذف اعتراضات',
    'view_appointment': 'مشاهده نوبت‌ها',
    'add_appointment': 'افزودن نوبت',
    'change_appointment': 'ویرایش نوبت‌ها',
    'delete_appointment': 'حذف نوبت‌ها',
    # نوبت‌های اظهارنامه
    'view_declarationappointment': 'مشاهده نوبت‌های اظهارنامه',
    'add_declarationappointment': 'افزودن نوبت اظهارنامه',
    'change_declarationappointment': 'ویرایش نوبت‌های اظهارنامه',
    'delete_declarationappointment': 'حذف نوبت‌های اظهارنامه',
    'view_userprofile': 'مشاهده پروفایل کاربران',
    'add_userprofile': 'افزودن پروفایل کاربر',
    'change_userprofile': 'ویرایش پروفایل کاربران',
    'delete_userprofile': 'حذف پروفایل کاربران',
    'view_alertsettings': 'مشاهده تنظیمات هشدار',
    'add_alertsettings': 'افزودن تنظیمات هشدار',
    'change_alertsettings': 'ویرایش تنظیمات هشدار',
    'delete_alertsettings': 'حذف تنظیمات هشدار',

    # مدیریت سیستم (Django Admin)
    'view_user': 'مشاهده کاربران',
    'add_user': 'افزودن کاربر',
    'change_user': 'ویرایش کاربران',
    'delete_user': 'حذف کاربران',
    'view_group': 'مشاهده گروه‌ها',
    'add_group': 'افزودن گروه',
    'change_group': 'ویرایش گروه‌ها',
    'delete_group': 'حذف گروه‌ها',
    'view_permission': 'مشاهده دسترسی‌ها',
    'add_permission': 'افزودن دسترسی',
    'change_permission': 'ویرایش دسترسی‌ها',
    'delete_permission': 'حذف دسترسی‌ها',
    'view_logentry': 'مشاهده لاگ‌ها',
    'add_logentry': 'افزودن لاگ',
    'change_logentry': 'ویرایش لاگ‌ها',
    'delete_logentry': 'حذف لاگ‌ها',
    'view_session': 'مشاهده نشست‌ها',
    'add_session': 'افزودن نشست',
    'change_session': 'ویرایش نشست‌ها',
    'delete_session': 'حذف نشست‌ها',
    'view_contenttype': 'مشاهده انواع محتوا',
    'add_contenttype': 'افزودن نوع محتوا',
    'change_contenttype': 'ویرایش انواع محتوا',
    'delete_contenttype': 'حذف انواع محتوا',
}


def _translate_action(action):
    """ترجمه عملیات به فارسی"""
    actions = {
        'view': 'مشاهده',
        'add': 'افزودن',
        'change': 'ویرایش',
        'delete': 'حذف',
    }
    return actions.get(action.lower(), action)


def _translate_model(model_name):
    """ترجمه نام مدل به فارسی"""
    models = {
        'performancedeclaration': 'اظهارنامه عملکرد',
        'vatdeclaration': 'اظهارنامه ارزش افزوده',
        'serviceregistration': 'ثبت خدمات',
        'costregistration': 'ثبت هزینه',
        'costbaseinfo': 'اطلاعات پایه هزینه',
        'waybill': 'باربرگ',
        'waybillcustomer': 'مشتری باربرگ',
        'servicetype': 'نوع خدمت',
        'usercommission': 'کمیسیون کاربر',
        'usersalary': 'حقوق کاربر',
        'salarypayment': 'پرداخت حقوق',
        'salarypaymentdetail': 'جزئیات پرداخت حقوق',
        'profitlossreport': 'گزارش سود و زیان',
        'taxpayer': 'مؤدی',
        'bankaccount': 'حساب بانکی',
        'servicedefinition': 'تعریف خدمت',
        'baseinfo': 'اطلاعات پایه',
        'servicepayment': 'پرداخت خدمت',
        'costpayment': 'پرداخت هزینه',
        'performancepayment': 'پرداخت اظهارنامه عملکرد',
        'vatpayment': 'پرداخت ارزش افزوده',
        'waybillpayment': 'پرداخت باربرگ',
        'objection': 'اعتراض',
        'appointment': 'نوبت',
        'declarationappointment': 'نوبت اظهارنامه',
        'userprofile': 'پروفایل کاربر',
        'alertsettings': 'تنظیمات هشدار',
        'user': 'کاربر',
        'group': 'گروه',
        'permission': 'دسترسی',
        'logentry': 'لاگ',
        'session': 'نشست',
        'contenttype': 'نوع محتوا',
    }
    return models.get(model_name.lower(), model_name)


@register.filter(name='perm_fa')
def perm_fa(permission):
    """برگرداندن عنوان فارسی برای Permission (با ورودی Permission یا codename یا name)."""
    try:
        # اگر Permission مدل باشد
        codename = getattr(permission, 'codename', None)
        if codename:
            # ترجمه مستقیم با جدول فارسی در صورت وجود
            if codename in PERMISSION_FA:
                return PERMISSION_FA[codename]

            # تلاش براساس الگوی action_model از روی codename
            if '_' in codename:
                action, model_code = codename.split('_', 1)
                ct_model = getattr(getattr(permission, 'content_type', None), 'model', None)
                model_name = _translate_model(ct_model or model_code)
                action_name = _translate_action(action)
                return f'{action_name} {model_name}'

            # اگر به هر دلیل الگو نبود، می‌رویم سراغ name
            name = getattr(permission, 'name', None)
            if name:
                name_clean = name.replace('Can ', '').replace('core | ', '').replace(' | ', '').strip()
                parts = name_clean.split()
                if len(parts) >= 2:
                    action = _translate_action(parts[0])
                    model = _translate_model(parts[-1])
                    return f'{action} {model}'
                return name_clean
        # اگر رشته codename ارسال شده باشد
        if isinstance(permission, str):
            if permission in PERMISSION_FA:
                return PERMISSION_FA[permission]
            # اگر رشته شامل نام permission باشد
            for key, value in PERMISSION_FA.items():
                if key in permission.lower():
                    return value
            # سعی می‌کنیم از codename الگو استخراج کنیم
            if '_' in permission:
                parts = permission.split('_', 1)
                if len(parts) == 2:
                    action = _translate_action(parts[0])
                    model = _translate_model(parts[1])
                    return f'{action} {model}'
            return permission
    except Exception as e:
        pass
    # در نهایت اگر چیزی پیدا نشد، سعی می‌کنیم از str استفاده کنیم
    try:
        perm_str = str(permission)
        # حذف "Can " و "core | " و تبدیل به فرمت مناسب
        perm_str = perm_str.replace('Can ', '').replace('core | ', '').replace(' | ', '').strip()
        if '_' in perm_str:
            parts = perm_str.split('_', 1)
            if len(parts) == 2:
                action = _translate_action(parts[0])
                model = _translate_model(parts[1])
                return f'{action} {model}'
        return perm_str
    except:
        return str(permission)



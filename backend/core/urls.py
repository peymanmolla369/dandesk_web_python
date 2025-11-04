from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    # Authentication URLs
    path('login/', views.LoginView.as_view(), name='login'),
    path('accounts/login/', views.LoginView.as_view(), name='login_alias'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Taxpayer URLs
    path('taxpayers/', views.TaxpayerListView.as_view(), name='taxpayer_list'),
    path('taxpayers/create/', views.TaxpayerCreateView.as_view(), name='taxpayer_create'),
    path('taxpayers/import/', views.TaxpayerImportView.as_view(), name='taxpayer_import'),
    path('taxpayers/<int:pk>/', views.TaxpayerDetailView.as_view(), name='taxpayer_detail'),
    path('taxpayers/<int:pk>/update/', views.TaxpayerUpdateView.as_view(), name='taxpayer_update'),
    path('taxpayers/<int:pk>/delete/', views.TaxpayerDeleteView.as_view(), name='taxpayer_delete'),
    
    # Performance Declaration URLs
    path('performance-declarations/', views.PerformanceDeclarationListView.as_view(), name='performance_declaration_list'),
    path('performance-declarations/create/', views.PerformanceDeclarationCreateView.as_view(), name='performance_declaration_create'),
    path('performance-declarations/<int:pk>/update/', views.PerformanceDeclarationUpdateView.as_view(), name='performance_declaration_update'),
    path('performance-declarations/<int:pk>/delete/', views.PerformanceDeclarationDeleteView.as_view(), name='performance_declaration_delete'),
    
    # VAT Declaration URLs
    path('vat-declarations/', views.VATDeclarationListView.as_view(), name='vat_declaration_list'),
    path('vat-declarations/create/', views.VATDeclarationCreateView.as_view(), name='vat_declaration_create'),
    path('vat-declarations/<int:pk>/update/', views.VATDeclarationUpdateView.as_view(), name='vat_declaration_update'),
    path('vat-declarations/<int:pk>/delete/', views.VATDeclarationDeleteView.as_view(), name='vat_declaration_delete'),
    
    # Objection URLs
    path('objections/', views.ObjectionListView.as_view(), name='objection_list'),
    path('objections/create/', views.ObjectionCreateView.as_view(), name='objection_create'),
    
    # Appointment URLs
    path('appointments/', views.AppointmentListView.as_view(), name='appointment_list'),
    path('appointments/create/', views.AppointmentCreateView.as_view(), name='appointment_create'),
    
    # Base Info URLs
    path('baseinfo/', views.BaseInfoListView.as_view(), name='baseinfo_list'),
    path('baseinfo/create/', views.BaseInfoCreateView.as_view(), name='baseinfo_create'),
    path('baseinfo/<int:pk>/update/', views.BaseInfoUpdateView.as_view(), name='baseinfo_update'),
    path('baseinfo/<int:pk>/delete/', views.BaseInfoDeleteView.as_view(), name='baseinfo_delete'),
    
    # Service Definition URLs
    path('service-definitions/', views.ServiceDefinitionListView.as_view(), name='service_definition_list'),
    path('service-definitions/create/', views.ServiceDefinitionCreateView.as_view(), name='service_definition_create'),
    path('service-definitions/<int:pk>/edit/', views.ServiceDefinitionUpdateView.as_view(), name='service_definition_update'),
    path('service-definitions/<int:pk>/delete/', views.ServiceDefinitionDeleteView.as_view(), name='service_definition_delete'),
    
    # Service Registration URLs
    path('services/', views.ServiceRegistrationListView.as_view(), name='service_registration_list'),
    path('services/create/', views.ServiceRegistrationCreateView.as_view(), name='service_registration_create'),
    path('services/<int:pk>/edit/', views.ServiceRegistrationUpdateView.as_view(), name='service_registration_update'),
    path('services/<int:pk>/delete/', views.ServiceRegistrationDeleteView.as_view(), name='service_registration_delete'),
    
    # Costs Base Info URLs
    path('costs/baseinfo/', views.CostBaseInfoListView.as_view(), name='cost_baseinfo_list'),
    path('costs/baseinfo/create/', views.CostBaseInfoCreateView.as_view(), name='cost_baseinfo_create'),
    path('costs/baseinfo/<int:pk>/edit/', views.CostBaseInfoUpdateView.as_view(), name='cost_baseinfo_update'),
    path('costs/baseinfo/<int:pk>/delete/', views.CostBaseInfoDeleteView.as_view(), name='cost_baseinfo_delete'),

    # Costs Registration URLs
    path('costs/registrations/', views.CostRegistrationListView.as_view(), name='cost_registration_list'),
    path('costs/registrations/create/', views.CostRegistrationCreateView.as_view(), name='cost_registration_create'),
    path('costs/registrations/<int:pk>/edit/', views.CostRegistrationUpdateView.as_view(), name='cost_registration_update'),
    path('costs/registrations/<int:pk>/delete/', views.CostRegistrationDeleteView.as_view(), name='cost_registration_delete'),

    # Finance
    path('finance/bank-accounts/', views.BankAccountListView.as_view(), name='bank_account_list'),
    path('finance/bank-accounts/create/', views.BankAccountCreateView.as_view(), name='bank_account_create'),
    path('finance/bank-accounts/<int:pk>/edit/', views.BankAccountUpdateView.as_view(), name='bank_account_update'),
    path('finance/bank-accounts/<int:pk>/delete/', views.BankAccountDeleteView.as_view(), name='bank_account_delete'),
    path('finance/bank-accounts/balance/', views.BankAccountBalanceView.as_view(), name='bank_account_balance'),
    
    # Service Types & Commission Management
    path('finance/service-types/', views.ServiceTypeListView.as_view(), name='service_type_list'),
    path('finance/service-types/create/', views.ServiceTypeCreateView.as_view(), name='service_type_create'),
    path('finance/service-types/<int:pk>/edit/', views.ServiceTypeUpdateView.as_view(), name='service_type_update'),
    path('finance/service-types/<int:pk>/delete/', views.ServiceTypeDeleteView.as_view(), name='service_type_delete'),
    
    # User Commissions
    path('finance/commissions/', views.UserCommissionListView.as_view(), name='user_commission_list'),
    path('finance/commissions/create/', views.UserCommissionCreateView.as_view(), name='user_commission_create'),
    path('finance/commissions/<int:pk>/edit/', views.UserCommissionUpdateView.as_view(), name='user_commission_update'),
    path('finance/commissions/<int:pk>/delete/', views.UserCommissionDeleteView.as_view(), name='user_commission_delete'),
    
    # User Salaries
    path('finance/salaries/', views.UserSalaryListView.as_view(), name='user_salary_list'),
    path('finance/salaries/calculate/', views.SalaryCalculateView.as_view(), name='salary_calculate'),
    path('finance/salaries/<int:pk>/', views.UserSalaryDetailView.as_view(), name='user_salary_detail'),
    path('finance/salaries/<int:pk>/delete/', views.UserSalaryDeleteView.as_view(), name='user_salary_delete'),
    path('finance/salaries/<int:pk>/recalculate/', views.RecalculateSalaryView.as_view(), name='user_salary_recalculate'),
    path('finance/salaries/payments/<int:pk>/delete/', views.SalaryPaymentDeleteView.as_view(), name='salary_payment_delete'),
    
    # Profit & Loss Reports
    path('finance/profit-loss/', views.ProfitLossListView.as_view(), name='profit_loss_list'),
    path('finance/profit-loss/calculate/', views.ProfitLossCalculateView.as_view(), name='profit_loss_calculate'),
    path('finance/profit-loss/<int:pk>/', views.ProfitLossDetailView.as_view(), name='profit_loss_detail'),
    path('finance/profit-loss/<int:pk>/print/', views.ProfitLossPrintView.as_view(), name='profit_loss_print'),
    path('finance/profit-loss/<int:pk>/delete/', views.ProfitLossDeleteView.as_view(), name='profit_loss_delete'),
    
    # Report URLs
    path('reports/performance/', views.PerformanceDeclarationReportView.as_view(), name='report_performance'),
    path('reports/vat/', views.VATDeclarationReportView.as_view(), name='report_vat'),
    
    # Settings
    path('settings/', views.SettingsView.as_view(), name='settings'),
    
    # User Management URLs
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    path('users/<int:pk>/edit/', views.UserUpdateView.as_view(), name='user_update'),
    path('users/<int:pk>/delete/', views.UserDeleteView.as_view(), name='user_delete'),
    
    # Group Management URLs
    path('groups/', views.GroupListView.as_view(), name='group_list'),
    path('groups/create/', views.GroupCreateView.as_view(), name='group_create'),
    path('groups/<int:pk>/edit/', views.GroupUpdateView.as_view(), name='group_update'),
    path('groups/<int:pk>/delete/', views.GroupDeleteView.as_view(), name='group_delete'),
    
    # Waybill Customer URLs
    path('waybills/customers/test/', views.TestCustomerFormView.as_view(), name='test_customer_form'),
    path('waybills/customers/', views.WaybillCustomerListView.as_view(), name='waybill_customer_list'),
    path('waybills/customers/create/', views.WaybillCustomerCreateView.as_view(), name='waybill_customer_create'),
    path('waybills/customers/<int:pk>/edit/', views.WaybillCustomerUpdateView.as_view(), name='waybill_customer_update'),
    path('waybills/customers/<int:pk>/delete/', views.WaybillCustomerDeleteView.as_view(), name='waybill_customer_delete'),
    
    # Waybill URLs
    path('waybills/', views.WaybillDashboardView.as_view(), name='waybill_dashboard'),
    path('waybills/list/', views.WaybillListView.as_view(), name='waybill_list'),
    path('waybills/create/', views.WaybillCreateView.as_view(), name='waybill_create'),
    path('waybills/<int:pk>/edit/', views.WaybillUpdateView.as_view(), name='waybill_update'),
    path('waybills/<int:pk>/delete/', views.WaybillDeleteView.as_view(), name='waybill_delete'),
    
    # API URLs
    path('api/taxpayers/', api_views.taxpayers_api, name='api_taxpayers'),
    path('api/persian-datetime/', views.PersianDateTimeAPIView.as_view(), name='api_persian_datetime'),
]


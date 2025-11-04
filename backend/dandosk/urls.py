"""
URL configuration for dandosk project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]

# Customize admin site headers
admin.site.site_header = "دندسک (زنبور زرد) - مدیریت"
admin.site.site_title = "دندسک"
admin.site.index_title = "پنل مدیریت سیستم"


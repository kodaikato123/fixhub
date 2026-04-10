from django.contrib import admin
from .models import FAQ, Hotline

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['question', 'answer']

@admin.register(Hotline)
class HotlineAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone_number', 'hotline_type', 'is_emergency', 'is_active']
    list_filter = ['hotline_type', 'is_emergency', 'is_active']
    search_fields = ['name', 'phone_number']

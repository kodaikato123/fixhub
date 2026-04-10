from django.contrib import admin
from .models import Report

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'tenant', 'room_number', 'status', 'price', 'date_posted')
    list_filter = ('status', 'date_posted')
    search_fields = ('tenant__username', 'room_number', 'problem_description')
    readonly_fields = ('date_posted',)
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('tenant', 'landlord')

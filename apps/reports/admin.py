from django.contrib import admin
from .models import Report

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['report_type', 'campaign', 'format', 'generated_by', 'created_at']
    list_filter = ['report_type', 'format', 'created_at']
    readonly_fields = ['created_at']

from django.contrib import admin
from .models import AIAnalysisLog

@admin.register(AIAnalysisLog)
class AIAnalysisLogAdmin(admin.ModelAdmin):
    list_display = ['task_type', 'success', 'duration_seconds', 'cost_usd', 'created_at']
    list_filter = ['task_type', 'success', 'created_at']
    readonly_fields = ['created_at']

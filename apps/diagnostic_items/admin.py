from django.contrib import admin
from .models import DiagnosticItem, MCQOption, DiagnosticItemSkill

@admin.register(DiagnosticItem)
class DiagnosticItemAdmin(admin.ModelAdmin):
    list_display = ['campaign', 'position', 'question_type', 'difficulty_level', 'bloom_level', 'points']
    list_filter = ['campaign', 'question_type', 'difficulty_level', 'bloom_level', 'is_active']
    search_fields = ['question_text', 'campaign__title']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(MCQOption)
class MCQOptionAdmin(admin.ModelAdmin):
    list_display = ['item', 'position', 'option_text', 'is_correct']
    list_filter = ['is_correct']
    search_fields = ['item__question_text', 'option_text']

@admin.register(DiagnosticItemSkill)
class DiagnosticItemSkillAdmin(admin.ModelAdmin):
    list_display = ['item', 'skill', 'proficiency_required']
    list_filter = ['proficiency_required']
    search_fields = ['item__question_text', 'skill__name']

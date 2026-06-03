from django.contrib import admin
from .models import Attempt, AttemptResponse

@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'campaign', 'status', 'percentage', 'started_at', 'completed_at']
    list_filter = ['status', 'campaign', 'started_at']
    search_fields = ['student__username', 'campaign__title']

@admin.register(AttemptResponse)
class AttemptResponseAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'item', 'is_correct', 'confidence_score', 'time_taken_seconds']
    list_filter = ['is_correct', 'submitted_at']
    search_fields = ['attempt__student__username', 'item__question_text']

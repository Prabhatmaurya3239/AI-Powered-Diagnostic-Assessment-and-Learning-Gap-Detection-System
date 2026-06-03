from django.contrib import admin
from .models import AssessmentCampaign, CampaignParticipant


@admin.register(AssessmentCampaign)
class AssessmentCampaignAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'created_by', 'status', 'get_participant_count', 'created_at']
    list_filter = ['status', 'subject', 'created_at', 'is_public']
    search_fields = ['title', 'description', 'access_code']
    readonly_fields = ['access_code', 'created_at', 'updated_at', 'get_participant_count']
    fieldsets = (
        ('Basic Info', {'fields': ('title', 'description', 'subject')}),
        ('Dates & Duration', {'fields': ('start_date', 'end_date', 'duration_minutes')}),
        ('Settings', {'fields': ('created_by', 'status', 'max_participants', 'is_public')}),
        ('Access', {'fields': ('access_code',)}),
        ('Metadata', {'fields': ('created_at', 'updated_at', 'get_participant_count')}),
    )


@admin.register(CampaignParticipant)
class CampaignParticipantAdmin(admin.ModelAdmin):
    list_display = ['student', 'campaign', 'joined_at', 'completed_at', 'score']
    list_filter = ['campaign', 'joined_at', 'completed_at']
    search_fields = ['student__username', 'campaign__title']
    readonly_fields = ['joined_at']

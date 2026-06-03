from rest_framework import serializers
from .models import AssessmentCampaign, CampaignParticipant


class CampaignParticipantSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)

    class Meta:
        model = CampaignParticipant
        fields = ['id', 'student', 'student_name', 'student_email', 'joined_at', 'completed_at', 'score']
        read_only_fields = ['id', 'joined_at', 'completed_at', 'score']


class AssessmentCampaignSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    participant_count = serializers.SerializerMethodField()
    is_active_now = serializers.SerializerMethodField()
    participants = CampaignParticipantSerializer(many=True, read_only=True)

    class Meta:
        model = AssessmentCampaign
        fields = ['id', 'title', 'description', 'subject', 'created_by', 'created_by_name',
                  'start_date', 'end_date', 'duration_minutes', 'access_code', 'status',
                  'max_participants', 'is_public', 'participant_count', 'is_active_now',
                  'participants', 'created_at', 'updated_at']
        read_only_fields = ['id', 'access_code', 'created_at', 'updated_at']


class AssessmentCampaignCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentCampaign
        fields = ['title', 'description', 'subject', 'start_date', 'end_date',
                  'duration_minutes', 'status', 'max_participants', 'is_public']


class CampaignEnrollSerializer(serializers.Serializer):
    access_code = serializers.CharField(max_length=20)

    def validate_access_code(self, value):
        try:
            campaign = AssessmentCampaign.objects.get(access_code=value)
            if not campaign.is_active_now():
                raise serializers.ValidationError("Campaign is not currently active.")
            if campaign.max_participants and campaign.get_participant_count() >= campaign.max_participants:
                raise serializers.ValidationError("Campaign has reached maximum participants.")
            self.campaign = campaign
        except AssessmentCampaign.DoesNotExist:
            raise serializers.ValidationError("Invalid access code.")
        return value

from rest_framework import serializers
from .models import Attempt, AttemptResponse

class AttemptResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttemptResponse
        fields = ['id', 'item', 'response_text', 'response_mcq_option', 'is_correct', 
                  'confidence_score', 'time_taken_seconds', 'ai_feedback', 'root_causes', 'submitted_at']
        read_only_fields = ['id', 'is_correct', 'ai_feedback', 'root_causes', 'submitted_at']

class AttemptSerializer(serializers.ModelSerializer):
    responses = AttemptResponseSerializer(many=True, read_only=True)
    class Meta:
        model = Attempt
        fields = ['id', 'campaign', 'student', 'started_at', 'completed_at', 'status', 
                  'total_score', 'percentage', 'responses']
        read_only_fields = ['id', 'started_at', 'completed_at', 'total_score', 'percentage', 'responses']

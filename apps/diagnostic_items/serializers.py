from rest_framework import serializers
from .models import DiagnosticItem, MCQOption, DiagnosticItemSkill
from skills.serializers import SkillSerializer
from skills.models import Skill


class MCQOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MCQOption
        fields = ['id', 'option_text', 'position']


class MCQOptionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = MCQOption
        fields = ['id', 'option_text', 'is_correct', 'position']


class DiagnosticItemSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        write_only=True,
        source='skill'
    )

    class Meta:
        model = DiagnosticItemSkill
        fields = ['id', 'skill', 'skill_id', 'proficiency_required']


class DiagnosticItemSerializer(serializers.ModelSerializer):
    options = MCQOptionSerializer(many=True, read_only=True)
    skills = DiagnosticItemSkillSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = DiagnosticItem
        fields = ['id', 'campaign', 'question_text', 'question_type', 'difficulty_level',
                  'bloom_level', 'explanation', 'hints', 'position', 'points', 'created_by',
                  'created_by_name', 'is_active', 'options', 'skills', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class DiagnosticItemCreateUpdateSerializer(serializers.ModelSerializer):
    options_data = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )
    skills_data = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = DiagnosticItem
        fields = ['question_text', 'question_type', 'difficulty_level', 'bloom_level',
                  'explanation', 'hints', 'position', 'points', 'options_data', 'skills_data']


from skills.models import Skill

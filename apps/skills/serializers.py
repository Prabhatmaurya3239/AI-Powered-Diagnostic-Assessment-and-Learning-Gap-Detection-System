from rest_framework import serializers
from .models import Skill, SkillRelationship, SkillCategory
from services.skill_graph_service import SkillGraphService


class SkillSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    prerequisites = serializers.SerializerMethodField()
    dependents = serializers.SerializerMethodField()

    class Meta:
        model = Skill
        fields = ['id', 'name', 'description', 'difficulty_level', 'subject',
                  'created_by', 'created_by_name', 'is_active', 'prerequisites',
                  'dependents', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_prerequisites(self, obj):
        """Get prerequisite skills from Neo4j."""
        prerequisites = SkillGraphService.get_skill_prerequisites(obj.id)
        return prerequisites

    def get_dependents(self, obj):
        """Get dependent skills from Neo4j."""
        dependents = SkillGraphService.get_skill_dependents(obj.id)
        return dependents


class SkillCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['name', 'description', 'difficulty_level', 'subject']

    def create(self, validated_data):
        user = self.context['request'].user
        skill = Skill.objects.create(created_by=user, **validated_data)
        # Sync to Neo4j
        SkillGraphService.sync_skill_to_neo4j(skill)
        return skill


class SkillRelationshipSerializer(serializers.ModelSerializer):
    prerequisite_skill_name = serializers.CharField(source='prerequisite_skill.name', read_only=True)
    dependent_skill_name = serializers.CharField(source='dependent_skill.name', read_only=True)

    class Meta:
        model = SkillRelationship
        fields = ['id', 'prerequisite_skill', 'prerequisite_skill_name', 'dependent_skill',
                  'dependent_skill_name', 'relationship_type', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        relationship = SkillRelationship.objects.create(**validated_data)
        # Sync to Neo4j
        SkillGraphService.sync_relationship_to_neo4j(relationship)
        return relationship


class SkillCategorySerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)
    skill_ids = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        write_only=True,
        many=True,
        source='skills'
    )

    class Meta:
        model = SkillCategory
        fields = ['id', 'name', 'description', 'subject', 'skills', 'skill_ids', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class SkillGraphStatisticsSerializer(serializers.Serializer):
    total_skills = serializers.IntegerField(read_only=True)
    total_relationships = serializers.IntegerField(read_only=True)
    orphan_skills = serializers.IntegerField(read_only=True)
    average_difficulty = serializers.FloatField(read_only=True)


class LearningPathSerializer(serializers.Serializer):
    start_skill_id = serializers.IntegerField()
    end_skill_id = serializers.IntegerField()
    path = serializers.ListField(child=serializers.CharField(), read_only=True)

    def validate(self, data):
        """Validate that skills exist."""
        try:
            Skill.objects.get(id=data['start_skill_id'])
            Skill.objects.get(id=data['end_skill_id'])
        except Skill.DoesNotExist:
            raise serializers.ValidationError("One or more skills not found.")
        return data

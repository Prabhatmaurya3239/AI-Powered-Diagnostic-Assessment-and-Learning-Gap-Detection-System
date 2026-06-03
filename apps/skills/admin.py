from django.contrib import admin
from .models import Skill, SkillRelationship, SkillCategory


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'subject', 'difficulty_level', 'created_by', 'is_active', 'created_at']
    list_filter = ['subject', 'difficulty_level', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'neo4j_id']
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'description', 'subject')}),
        ('Difficulty', {'fields': ('difficulty_level',)}),
        ('Neo4j', {'fields': ('neo4j_id',)}),
        ('Metadata', {'fields': ('created_by', 'is_active', 'created_at', 'updated_at')}),
    )


@admin.register(SkillRelationship)
class SkillRelationshipAdmin(admin.ModelAdmin):
    list_display = ['prerequisite_skill', 'dependent_skill', 'relationship_type', 'created_at']
    list_filter = ['relationship_type', 'created_at']
    search_fields = ['prerequisite_skill__name', 'dependent_skill__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'subject', 'get_skill_count', 'created_at']
    list_filter = ['subject', 'created_at']
    search_fields = ['name', 'description']
    filter_horizontal = ['skills']
    readonly_fields = ['created_at', 'updated_at']

    def get_skill_count(self, obj):
        return obj.skills.count()
    get_skill_count.short_description = 'Number of Skills'

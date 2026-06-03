from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()


class Skill(models.Model):
    DIFFICULTY_CHOICES = (
        (1, 'Very Easy'),
        (2, 'Easy'),
        (3, 'Medium'),
        (4, 'Hard'),
        (5, 'Very Hard'),
    )

    SUBJECT_CHOICES = (
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('language', 'Language'),
        ('history', 'History'),
        ('geography', 'Geography'),
        ('other', 'Other'),
    )

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)
    difficulty_level = models.IntegerField(
        choices=DIFFICULTY_CHOICES,
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    subject = models.CharField(
        max_length=50,
        choices=SUBJECT_CHOICES,
        default='other'
    )

    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_skills')
    neo4j_id = models.CharField(max_length=255, blank=True, null=True, help_text="Neo4j node ID")

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'skills_skill'
        verbose_name = 'Skill'
        verbose_name_plural = 'Skills'
        ordering = ['subject', 'name']
        indexes = [
            models.Index(fields=['subject', 'difficulty_level']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.name} (Level {self.difficulty_level})"

    def get_prerequisites(self):
        """Get all prerequisite skills."""
        return self.dependent_skills.filter(relationship_type='prerequisite').values_list('prerequisite_skill', flat=True)

    def get_dependent_skills(self):
        """Get all skills that depend on this skill."""
        return self.prerequisite_skills.filter(relationship_type='prerequisite').values_list('dependent_skill', flat=True)


class SkillRelationship(models.Model):
    RELATIONSHIP_TYPES = (
        ('prerequisite', 'Prerequisite'),
        ('related', 'Related'),
        ('reinforces', 'Reinforces'),
    )

    prerequisite_skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='prerequisite_skills'
    )
    dependent_skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='dependent_skills'
    )

    relationship_type = models.CharField(
        max_length=20,
        choices=RELATIONSHIP_TYPES,
        default='prerequisite'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'skills_skillrelationship'
        unique_together = ('prerequisite_skill', 'dependent_skill')
        verbose_name = 'Skill Relationship'
        verbose_name_plural = 'Skill Relationships'
        indexes = [
            models.Index(fields=['prerequisite_skill', 'dependent_skill']),
            models.Index(fields=['relationship_type']),
        ]

    def __str__(self):
        return f"{self.prerequisite_skill.name} -> {self.dependent_skill.name} ({self.get_relationship_type_display()})"

    def clean(self):
        """Prevent self-relationships."""
        if self.prerequisite_skill_id == self.dependent_skill_id:
            raise models.ValidationError("A skill cannot be its own prerequisite.")


class SkillCategory(models.Model):
    """Organization of skills into categories/topics."""
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    subject = models.CharField(max_length=50, choices=Skill.SUBJECT_CHOICES)
    skills = models.ManyToManyField(Skill, related_name='categories')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'skills_skillcategory'
        verbose_name = 'Skill Category'
        verbose_name_plural = 'Skill Categories'

    def __str__(self):
        return self.name

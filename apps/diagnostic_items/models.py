from django.db import models
from django.contrib.auth import get_user_model
from assessments.models import AssessmentCampaign
from skills.models import Skill

User = get_user_model()


class DiagnosticItem(models.Model):
    QUESTION_TYPE_CHOICES = (
        ('mcq', 'Multiple Choice'),
        ('numerical', 'Numerical'),
        ('short_answer', 'Short Answer'),
    )

    BLOOM_LEVEL_CHOICES = (
        ('remember', 'Remember'),
        ('understand', 'Understand'),
        ('apply', 'Apply'),
        ('analyze', 'Analyze'),
        ('evaluate', 'Evaluate'),
        ('create', 'Create'),
    )

    DIFFICULTY_CHOICES = (
        (1, 'Very Easy'),
        (2, 'Easy'),
        (3, 'Medium'),
        (4, 'Hard'),
        (5, 'Very Hard'),
    )

    campaign = models.ForeignKey(AssessmentCampaign, on_delete=models.CASCADE, related_name='items')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES)
    difficulty_level = models.IntegerField(choices=DIFFICULTY_CHOICES, default=3)
    bloom_level = models.CharField(max_length=20, choices=BLOOM_LEVEL_CHOICES, default='understand')

    explanation = models.TextField(blank=True, null=True, help_text="Explanation of the correct answer")
    hints = models.TextField(blank=True, null=True, help_text="Hints for solving")

    correct_answer = models.CharField(max_length=1000, blank=True, null=True)
    tolerance = models.FloatField(blank=True, null=True, help_text="Tolerance for numerical answers")

    position = models.IntegerField(default=0, help_text="Order in the campaign")
    points = models.IntegerField(default=1, help_text="Points for correct answer")

    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_items')
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'diagnostic_items_diagnosticitem'
        ordering = ['position']
        indexes = [models.Index(fields=['campaign', 'position'])]

    def __str__(self):
        return f"{self.campaign.title} - Q{self.position}: {self.question_text[:50]}"


class MCQOption(models.Model):
    item = models.ForeignKey(DiagnosticItem, on_delete=models.CASCADE, related_name='options')
    option_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    position = models.IntegerField(default=0)

    class Meta:
        db_table = 'diagnostic_items_mcqoption'
        ordering = ['position']
        indexes = [models.Index(fields=['item', 'position'])]

    def __str__(self):
        return f"{self.item.campaign.title} - Option {self.position}"


class DiagnosticItemSkill(models.Model):
    item = models.ForeignKey(DiagnosticItem, on_delete=models.CASCADE, related_name='skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    proficiency_required = models.IntegerField(default=3, help_text="Minimum proficiency level needed")

    class Meta:
        db_table = 'diagnostic_items_diagnosticitemskill'
        unique_together = ('item', 'skill')

    def __str__(self):
        return f"{self.item.campaign.title} - {self.skill.name}"

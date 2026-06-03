from django.db import models
from django.contrib.auth import get_user_model
from assessments.models import AssessmentCampaign
from diagnostic_items.models import DiagnosticItem, MCQOption

User = get_user_model()


class Attempt(models.Model):
    STATUS_CHOICES = (
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('evaluated', 'Evaluated'),
    )

    campaign = models.ForeignKey(AssessmentCampaign, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attempts')

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')

    total_score = models.FloatField(blank=True, null=True)
    percentage = models.FloatField(blank=True, null=True)

    class Meta:
        db_table = 'attempts_attempt'
        unique_together = ('campaign', 'student')
        indexes = [models.Index(fields=['campaign', 'student'])]

    def __str__(self):
        return f"{self.student.username} - {self.campaign.title}"


class AttemptResponse(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='responses')
    item = models.ForeignKey(DiagnosticItem, on_delete=models.PROTECT)

    response_text = models.TextField(blank=True, null=True)
    response_mcq_option = models.ForeignKey(MCQOption, on_delete=models.SET_NULL, blank=True, null=True)

    is_correct = models.BooleanField(blank=True, null=True)
    confidence_score = models.FloatField(blank=True, null=True, help_text="Student's confidence 0-100")
    time_taken_seconds = models.IntegerField(blank=True, null=True)

    ai_feedback = models.TextField(blank=True, null=True)
    root_causes = models.JSONField(default=dict, blank=True, help_text="Detected weak skills")

    submitted_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'attempts_attemptresponse'
        unique_together = ('attempt', 'item')
        indexes = [models.Index(fields=['attempt', 'submitted_at'])]

    def __str__(self):
        return f"Response by {self.attempt.student.username} to Q{self.item.position}"

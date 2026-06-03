from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import string
import random

User = get_user_model()


def generate_access_code():
    """Generate a unique 6-character access code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


class AssessmentCampaign(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('closed', 'Closed'),
        ('archived', 'Archived'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    subject = models.CharField(max_length=100, blank=True, null=True)

    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_campaigns')
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    duration_minutes = models.IntegerField(blank=True, null=True, help_text="Duration in minutes")

    access_code = models.CharField(
        max_length=20,
        unique=True,
        default=generate_access_code
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    max_participants = models.IntegerField(blank=True, null=True)
    is_public = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'assessments_assessmentcampaign'
        verbose_name = 'Assessment Campaign'
        verbose_name_plural = 'Assessment Campaigns'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['access_code']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def is_active_now(self):
        """Check if campaign is currently active."""
        now = timezone.now()
        if self.status != 'active':
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True

    def get_participant_count(self):
        """Get number of participants."""
        return self.participants.count()


class CampaignParticipant(models.Model):
    campaign = models.ForeignKey(
        AssessmentCampaign,
        on_delete=models.CASCADE,
        related_name='participants'
    )
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='campaign_participations')

    joined_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    score = models.FloatField(blank=True, null=True)

    class Meta:
        db_table = 'assessments_campaignparticipant'
        unique_together = ('campaign', 'student')
        verbose_name = 'Campaign Participant'
        verbose_name_plural = 'Campaign Participants'
        indexes = [
            models.Index(fields=['campaign', 'student']),
            models.Index(fields=['joined_at']),
        ]

    def __str__(self):
        return f"{self.student.username} in {self.campaign.title}"

    def is_completed(self):
        """Check if student has completed the campaign."""
        return self.completed_at is not None

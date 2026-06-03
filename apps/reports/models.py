from django.db import models
from django.contrib.auth import get_user_model
from assessments.models import AssessmentCampaign

User = get_user_model()

class Report(models.Model):
    REPORT_TYPE_CHOICES = (
        ('student', 'Student Report'),
        ('class', 'Class Report'),
        ('teacher', 'Teacher Report'),
    )
    FORMAT_CHOICES = (
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
    )
    
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    format = models.CharField(max_length=20, choices=FORMAT_CHOICES)
    campaign = models.ForeignKey(AssessmentCampaign, on_delete=models.CASCADE)
    generated_by = models.ForeignKey(User, on_delete=models.PROTECT)
    file_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'reports_report'

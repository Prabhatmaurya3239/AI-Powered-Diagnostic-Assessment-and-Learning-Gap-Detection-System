from django.db import models
from django.contrib.auth import get_user_model
from assessments.models import AssessmentCampaign
from skills.models import Skill

User = get_user_model()

class LearningPath(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    campaign = models.ForeignKey(AssessmentCampaign, on_delete=models.CASCADE)
    root_cause_skill = models.ForeignKey(Skill, on_delete=models.PROTECT)
    status = models.CharField(max_length=50, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'recommendations_learningpath'

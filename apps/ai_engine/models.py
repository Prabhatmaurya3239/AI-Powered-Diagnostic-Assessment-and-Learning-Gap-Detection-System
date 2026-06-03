from django.db import models

class AIAnalysisLog(models.Model):
    task_type = models.CharField(max_length=100)
    input_data = models.JSONField()
    output_data = models.JSONField()
    duration_seconds = models.FloatField()
    cost_usd = models.FloatField(default=0)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'ai_engine_analysislog'

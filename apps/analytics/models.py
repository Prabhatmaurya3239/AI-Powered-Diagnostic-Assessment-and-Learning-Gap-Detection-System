from django.db import models

class AnalyticsEvent(models.Model):
    event_type = models.CharField(max_length=100)
    data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'analytics_event'
        verbose_name_plural = 'Analytics Events'

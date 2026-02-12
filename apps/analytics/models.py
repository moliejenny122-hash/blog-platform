from django.db import models
from django.contrib.auth import get_user_model
from apps.articles.models import Article

User = get_user_model()

class ArticleView(models.Model):
    """Track article views for analytics."""
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='view_records'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['article', 'created_at']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"View of {self.article.title} at {self.created_at}"


class EngagementMetric(models.Model):
    """Daily engagement metrics for articles."""
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='engagement_metrics'
    )
    date = models.DateField()
    views = models.IntegerField(default=0)
    likes = models.IntegerField(default=0)
    comments = models.IntegerField(default=0)
    shares = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['article', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"Metrics for {self.article.title} on {self.date}"
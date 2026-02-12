from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import EngagementMetric, ArticleView
from apps.articles.models import Article

@shared_task
def update_daily_metrics():
    """Update daily engagement metrics for all articles."""
    yesterday = timezone.now().date() - timedelta(days=1)
    
    for article in Article.objects.filter(status='published'):
        # Count views from yesterday
        views_count = ArticleView.objects.filter(
            article=article,
            created_at__date=yesterday
        ).count()
        
        # Get likes, comments, shares counts
        # (These are already tracked in real-time on the article model)
        # This task is more for historical tracking
        
        EngagementMetric.objects.update_or_create(
            article=article,
            date=yesterday,
            defaults={
                'views': views_count,
                'likes': article.likes_count,
                'comments': article.comments_count,
                'shares': article.shares_count,
            }
        )
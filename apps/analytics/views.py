from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta
from apps.articles.models import Article
from .models import ArticleView, EngagementMetric
from .serializers import (
    ArticleViewSerializer, EngagementMetricSerializer,
    ArticleStatsSerializer, DashboardStatsSerializer
)
from apps.articles.serializers import ArticleListSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Get overall dashboard statistics for the current user."""
    user = request.user
    
    # Get user's articles
    articles = Article.objects.filter(author=user, status='published')
    
    # Calculate stats
    total_articles = articles.count()
    total_views = articles.aggregate(Sum('views_count'))['views_count__sum'] or 0
    total_likes = articles.aggregate(Sum('likes_count'))['likes_count__sum'] or 0
    total_comments = articles.aggregate(Sum('comments_count'))['comments_count__sum'] or 0
    total_followers = user.profile.followers_count
    
    # Calculate engagement rate
    engagement_rate = 0
    if total_views > 0:
        engagement_rate = ((total_likes + total_comments) / total_views) * 100
    
    # Get top articles
    top_articles = articles.order_by('-views_count', '-likes_count')[:5]
    
    stats = {
        'total_articles': total_articles,
        'total_views': total_views,
        'total_likes': total_likes,
        'total_comments': total_comments,
        'total_followers': total_followers,
        'engagement_rate': round(engagement_rate, 2),
        'top_articles': ArticleListSerializer(
            top_articles,
            many=True,
            context={'request': request}
        ).data
    }
    
    serializer = DashboardStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
def article_stats(request, article_id):
    """Get detailed statistics for a specific article."""
    try:
        article = Article.objects.get(pk=article_id)
    except Article.DoesNotExist:
        return Response(
            {'error': 'Article not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check permissions (only author or moderator can see stats)
    if request.user.is_authenticated:
        if article.author != request.user and not request.user.is_moderator:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
    else:
        return Response(
            {'error': 'Authentication required'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    # Get metrics from last 30 days
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily_metrics = EngagementMetric.objects.filter(
        article=article,
        date__gte=thirty_days_ago.date()
    ).order_by('-date')
    
    # Calculate stats
    total_views = article.views_count
    total_likes = article.likes_count
    total_comments = article.comments_count
    total_shares = article.shares_count
    
    engagement_rate = 0
    if total_views > 0:
        engagement_rate = ((total_likes + total_comments + total_shares) / total_views) * 100
    
    stats = {
        'total_views': total_views,
        'total_likes': total_likes,
        'total_comments': total_comments,
        'total_shares': total_shares,
        'avg_reading_time': article.reading_time,
        'engagement_rate': round(engagement_rate, 2),
        'daily_metrics': EngagementMetricSerializer(daily_metrics, many=True).data
    }
    
    serializer = ArticleStatsSerializer(stats)
    return Response(serializer.data)
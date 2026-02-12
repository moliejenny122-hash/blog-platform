from rest_framework import serializers
from .models import ArticleView, EngagementMetric
from apps.articles.serializers import ArticleListSerializer

class ArticleViewSerializer(serializers.ModelSerializer):
    """Serializer for ArticleView model."""
    
    class Meta:
        model = ArticleView
        fields = ['id', 'article', 'user', 'ip_address', 'created_at']
        read_only_fields = ['user', 'created_at']


class EngagementMetricSerializer(serializers.ModelSerializer):
    """Serializer for EngagementMetric model."""
    
    class Meta:
        model = EngagementMetric
        fields = ['id', 'article', 'date', 'views', 'likes', 'comments', 'shares']


class ArticleStatsSerializer(serializers.Serializer):
    """Serializer for article statistics."""
    total_views = serializers.IntegerField()
    total_likes = serializers.IntegerField()
    total_comments = serializers.IntegerField()
    total_shares = serializers.IntegerField()
    avg_reading_time = serializers.FloatField()
    engagement_rate = serializers.FloatField()
    daily_metrics = EngagementMetricSerializer(many=True)


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics."""
    total_articles = serializers.IntegerField()
    total_views = serializers.IntegerField()
    total_likes = serializers.IntegerField()
    total_comments = serializers.IntegerField()
    total_followers = serializers.IntegerField()
    engagement_rate = serializers.FloatField()
    top_articles = ArticleListSerializer(many=True)
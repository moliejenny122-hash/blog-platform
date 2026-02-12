from django.contrib import admin
from .models import ArticleView, EngagementMetric

@admin.register(ArticleView)
class ArticleViewAdmin(admin.ModelAdmin):
    list_display = ['article', 'user', 'ip_address', 'created_at']
    list_filter = ['created_at']
    search_fields = ['article__title', 'user__username', 'ip_address']
    date_hierarchy = 'created_at'

@admin.register(EngagementMetric)
class EngagementMetricAdmin(admin.ModelAdmin):
    list_display = ['article', 'date', 'views', 'likes', 'comments', 'shares']
    list_filter = ['date']
    search_fields = ['article__title']
    date_hierarchy = 'date'
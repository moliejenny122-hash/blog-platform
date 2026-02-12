# apps/interactions/admin.py
from django.contrib import admin
from .models import Like, CommentLike, Share, Follow

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'article', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'article__title']

@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'comment', 'created_at']
    list_filter = ['created_at']

@admin.register(Share)
class ShareAdmin(admin.ModelAdmin):
    list_display = ['article', 'platform', 'user', 'created_at']
    list_filter = ['platform', 'created_at']

@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'following', 'created_at']
    list_filter = ['created_at']
    search_fields = ['follower__username', 'following__username']

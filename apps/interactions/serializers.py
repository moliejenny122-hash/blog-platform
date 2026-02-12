"""
Serializers for interactions app.
"""
from rest_framework import serializers
from .models import Like, CommentLike, Share, Follow
from apps.users.serializers import UserListSerializer
from apps.articles.serializers import ArticleListSerializer


class LikeSerializer(serializers.ModelSerializer):
    """Serializer for Like model."""
    
    class Meta:
        model = Like
        fields = ['id', 'user', 'article', 'created_at']
        read_only_fields = ['user', 'created_at']


class CommentLikeSerializer(serializers.ModelSerializer):
    """Serializer for CommentLike model."""
    
    class Meta:
        model = CommentLike
        fields = ['id', 'user', 'comment', 'created_at']
        read_only_fields = ['user', 'created_at']


class ShareSerializer(serializers.ModelSerializer):
    """Serializer for Share model."""
    
    class Meta:
        model = Share
        fields = ['id', 'user', 'article', 'platform', 'created_at']
        read_only_fields = ['user', 'created_at']


class FollowSerializer(serializers.ModelSerializer):
    """Serializer for Follow model."""
    following = UserListSerializer(read_only=True)
    following_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Follow
        fields = ['id', 'follower', 'following', 'following_id', 'created_at']
        read_only_fields = ['follower', 'created_at']
    
    def validate_following_id(self, value):
        """Validate that user is not trying to follow themselves."""
        if self.context['request'].user.id == value:
            raise serializers.ValidationError(
                "Vous ne pouvez pas vous suivre vous-même."
            )
        return value

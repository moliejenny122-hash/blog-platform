"""
Serializers for comments app.
"""
from rest_framework import serializers
from .models import Comment
from apps.users.serializers import UserListSerializer


class RecursiveCommentSerializer(serializers.Serializer):
    """
    Recursive serializer for nested comments.
    """
    def to_representation(self, instance):
        serializer = CommentSerializer(instance, context=self.context)
        return serializer.data


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model with nested replies."""
    author = UserListSerializer(read_only=True)
    replies = RecursiveCommentSerializer(many=True, read_only=True)
    is_liked = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'article', 'author', 'parent', 'content',
            'is_approved', 'is_deleted', 'likes_count', 'replies_count',
            'created_at', 'updated_at', 'replies', 'is_liked',
            'is_author', 'can_edit'
        ]
        read_only_fields = [
            'author', 'is_approved', 'is_deleted', 'likes_count',
            'replies_count', 'created_at', 'updated_at'
        ]
    
    def get_is_liked(self, obj):
        """Check if current user has liked this comment."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from apps.interactions.models import CommentLike
            return CommentLike.objects.filter(
                user=request.user,
                comment=obj
            ).exists()
        return False
    
    def get_is_author(self, obj):
        """Check if current user is the comment author."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False
    
    def get_can_edit(self, obj):
        """Check if current user can edit this comment."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user or request.user.is_moderator
        return False


class CommentListSerializer(serializers.ModelSerializer):
    """Simplified serializer for comment lists without replies."""
    author = UserListSerializer(read_only=True)
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'article', 'author', 'parent', 'content',
            'likes_count', 'replies_count', 'created_at',
            'updated_at', 'is_liked'
        ]
    
    def get_is_liked(self, obj):
        """Check if current user has liked this comment."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from apps.interactions.models import CommentLike
            return CommentLike.objects.filter(
                user=request.user,
                comment=obj
            ).exists()
        return False


class CommentCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating comments."""
    
    class Meta:
        model = Comment
        fields = ['article', 'parent', 'content']
    
    def validate_parent(self, value):
        """Validate that parent comment belongs to the same article."""
        if value:
            article = self.initial_data.get('article')
            if value.article.id != int(article):
                raise serializers.ValidationError(
                    "Le commentaire parent doit appartenir au même article."
                )
        return value
    
    def validate(self, attrs):
        """Additional validation."""
        # Check if article allows comments
        article = attrs.get('article')
        if not article.author.profile.allow_comments:
            raise serializers.ValidationError(
                "Les commentaires ne sont pas autorisés sur cet article."
            )
        return attrs

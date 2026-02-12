"""
Views for comments app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.db.models import Q

from .models import Comment
from .serializers import (
    CommentSerializer, CommentListSerializer,
    CommentCreateUpdateSerializer
)
from .permissions import IsCommentAuthorOrModeratorOrReadOnly


class CommentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for comment management.
    Supports nested comments.
    """
    permission_classes = [IsAuthenticatedOrReadOnly, IsCommentAuthorOrModeratorOrReadOnly]
    
    def get_queryset(self):
        """Get comments, optionally filtered by article."""
        queryset = Comment.objects.select_related(
            'author', 'article', 'parent'
        ).prefetch_related('replies')
        
        # Filter by article if provided
        article_id = self.request.query_params.get('article')
        if article_id:
            queryset = queryset.filter(article_id=article_id)
        
        # Only show approved comments to non-moderators
        if not self.request.user.is_authenticated or not self.request.user.is_moderator:
            queryset = queryset.filter(is_approved=True, is_deleted=False)
        
        return queryset
    
    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return CommentListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CommentCreateUpdateSerializer
        return CommentSerializer
    
    def perform_create(self, serializer):
        """Set the author when creating a comment."""
        comment = serializer.save(author=self.request.user)
        
        # Send notification to article author
        from apps.notifications.tasks import send_comment_notification
        send_comment_notification.delay(comment.id)
    
    @action(detail=True, methods=['get'])
    def replies(self, request, pk=None):
        """Get all replies to a comment."""
        comment = self.get_object()
        replies = comment.get_replies()
        
        serializer = CommentListSerializer(
            replies,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a comment (moderators only)."""
        if not request.user.is_moderator:
            return Response(
                {'detail': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        comment = self.get_object()
        comment.is_approved = True
        comment.save()
        
        return Response({'status': 'Comment approved'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject/hide a comment (moderators only)."""
        if not request.user.is_moderator:
            return Response(
                {'detail': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        comment = self.get_object()
        comment.is_approved = False
        comment.save()
        
        return Response({'status': 'Comment rejected'})
    
    @action(detail=False, methods=['get'])
    def my_comments(self, request):
        """Get current user's comments."""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        comments = Comment.objects.filter(
            author=request.user
        ).select_related('article', 'parent')
        
        page = self.paginate_queryset(comments)
        if page is not None:
            serializer = CommentListSerializer(
                page,
                many=True,
                context={'request': request}
            )
            return self.get_paginated_response(serializer.data)
        
        serializer = CommentListSerializer(
            comments,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pending_moderation(self, request):
        """Get comments pending moderation (moderators only)."""
        if not request.user.is_moderator:
            return Response(
                {'detail': 'Permission denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        comments = Comment.objects.filter(
            is_approved=False,
            is_deleted=False
        ).select_related('author', 'article')
        
        page = self.paginate_queryset(comments)
        if page is not None:
            serializer = CommentListSerializer(
                page,
                many=True,
                context={'request': request}
            )
            return self.get_paginated_response(serializer.data)
        
        serializer = CommentListSerializer(
            comments,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)

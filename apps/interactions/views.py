"""
Views for interactions app.
"""
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

from .models import Like, CommentLike, Share, Follow
from .serializers import (
    LikeSerializer, CommentLikeSerializer,
    ShareSerializer, FollowSerializer
)
from apps.articles.models import Article
from apps.comments.models import Comment

User = get_user_model()


class LikeViewSet(viewsets.ModelViewSet):
    """ViewSet for article likes."""
    serializer_class = LikeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user's likes."""
        return Like.objects.filter(
            user=self.request.user
        ).select_related('article', 'user')
    
    def create(self, request, *args, **kwargs):
        """Like an article."""
        article_id = request.data.get('article')
        article = get_object_or_404(Article, pk=article_id)
        
        # Check if already liked
        like, created = Like.objects.get_or_create(
            user=request.user,
            article=article
        )
        
        if not created:
            return Response(
                {'detail': 'Article déjà aimé.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Send notification
        from apps.notifications.tasks import send_like_notification
        send_like_notification.delay(like.id)
        
        serializer = self.get_serializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def destroy(self, request, *args, **kwargs):
        """Unlike an article."""
        instance = self.get_object()
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['post'])
    def toggle(self, request):
        """Toggle like on an article."""
        article_id = request.data.get('article')
        article = get_object_or_404(Article, pk=article_id)
        
        try:
            like = Like.objects.get(user=request.user, article=article)
            like.delete()
            return Response({'liked': False})
        except Like.DoesNotExist:
            like = Like.objects.create(user=request.user, article=article)
            
            # Send notification
            from apps.notifications.tasks import send_like_notification
            send_like_notification.delay(like.id)
            
            return Response({'liked': True})


class CommentLikeViewSet(viewsets.ModelViewSet):
    """ViewSet for comment likes."""
    serializer_class = CommentLikeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user's comment likes."""
        return CommentLike.objects.filter(
            user=self.request.user
        ).select_related('comment', 'user')
    
    def create(self, request, *args, **kwargs):
        """Like a comment."""
        comment_id = request.data.get('comment')
        comment = get_object_or_404(Comment, pk=comment_id)
        
        # Check if already liked
        like, created = CommentLike.objects.get_or_create(
            user=request.user,
            comment=comment
        )
        
        if not created:
            return Response(
                {'detail': 'Commentaire déjà aimé.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def toggle(self, request):
        """Toggle like on a comment."""
        comment_id = request.data.get('comment')
        comment = get_object_or_404(Comment, pk=comment_id)
        
        try:
            like = CommentLike.objects.get(user=request.user, comment=comment)
            like.delete()
            return Response({'liked': False})
        except CommentLike.DoesNotExist:
            like = CommentLike.objects.create(user=request.user, comment=comment)
            return Response({'liked': True})


class ShareViewSet(viewsets.ModelViewSet):
    """ViewSet for article shares."""
    serializer_class = ShareSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post']
    
    def get_queryset(self):
        """Get shares."""
        return Share.objects.select_related('article', 'user')
    
    def perform_create(self, serializer):
        """Record a share."""
        serializer.save(user=self.request.user)


class FollowViewSet(viewsets.ModelViewSet):
    """ViewSet for user follows."""
    serializer_class = FollowSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user's follows."""
        return Follow.objects.filter(
            follower=self.request.user
        ).select_related('following', 'follower')
    
    def create(self, request, *args, **kwargs):
        """Follow a user."""
        following_id = request.data.get('following_id')
        following = get_object_or_404(User, pk=following_id)
        
        # Check if already following
        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following=following
        )
        
        if not created:
            return Response(
                {'detail': 'Utilisateur déjà suivi.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Send notification
        from apps.notifications.tasks import send_follow_notification
        send_follow_notification.delay(follow.id)
        
        serializer = self.get_serializer(follow)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def toggle(self, request):
        """Toggle follow on a user."""
        following_id = request.data.get('following_id')
        following = get_object_or_404(User, pk=following_id)
        
        try:
            follow = Follow.objects.get(
                follower=request.user,
                following=following
            )
            follow.delete()
            return Response({'following': False})
        except Follow.DoesNotExist:
            follow = Follow.objects.create(
                follower=request.user,
                following=following
            )
            
            # Send notification
            from apps.notifications.tasks import send_follow_notification
            send_follow_notification.delay(follow.id)
            
            return Response({'following': True})
    
    @action(detail=False, methods=['delete'])
    def unfollow(self, request):
        """Unfollow a user."""
        following_id = request.data.get('following_id')
        following = get_object_or_404(User, pk=following_id)
        
        try:
            follow = Follow.objects.get(
                follower=request.user,
                following=following
            )
            follow.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Follow.DoesNotExist:
            return Response(
                {'detail': 'Utilisateur non suivi.'},
                status=status.HTTP_404_NOT_FOUND
            )

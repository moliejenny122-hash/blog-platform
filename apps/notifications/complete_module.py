"""
Complete notifications app module.
"""

# ===================
# apps/notifications/models.py
# ===================
from django.db import models
from django.contrib.auth import get_user_model
from apps.articles.models import Article
from apps.comments.models import Comment

User = get_user_model()

class Notification(models.Model):
    """Notification model for user notifications."""
    
    TYPE_CHOICES = [
        ('comment', 'Nouveau commentaire'),
        ('reply', 'Réponse à commentaire'),
        ('like', 'Nouveau like'),
        ('follow', 'Nouveau follower'),
        ('article', 'Nouvel article'),
    ]
    
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_notifications',
        null=True,
        blank=True
    )
    
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    
    # Related objects
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.notification_type} for {self.recipient.username}"


# ===================
# apps/notifications/serializers.py
# ===================
from rest_framework import serializers
from .models import Notification
from apps.users.serializers import UserListSerializer

class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""
    sender = UserListSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'sender', 'notification_type',
            'title', 'message', 'article', 'comment',
            'is_read', 'created_at'
        ]
        read_only_fields = ['recipient', 'created_at']


# ===================
# apps/notifications/views.py
# ===================
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for notifications."""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user's notifications."""
        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related('sender', 'article', 'comment')
    
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications."""
        notifications = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications."""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'count': count})
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark a notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'marked as read'})
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all notifications as read."""
        self.get_queryset().update(is_read=True)
        return Response({'status': 'all marked as read'})
    
    @action(detail=False, methods=['delete'])
    def clear_all(self, request):
        """Delete all read notifications."""
        self.get_queryset().filter(is_read=True).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ===================
# apps/notifications/tasks.py
# ===================
from celery import shared_task
from django.contrib.auth import get_user_model
from .models import Notification
from apps.interactions.models import Like, Follow
from apps.comments.models import Comment

User = get_user_model()

@shared_task
def send_comment_notification(comment_id):
    """Send notification when someone comments on an article."""
    try:
        comment = Comment.objects.get(id=comment_id)
        
        # Notify article author
        if comment.author != comment.article.author:
            Notification.objects.create(
                recipient=comment.article.author,
                sender=comment.author,
                notification_type='comment',
                title='Nouveau commentaire',
                message=f"{comment.author.username} a commenté votre article '{comment.article.title}'",
                article=comment.article,
                comment=comment
            )
        
        # Notify parent comment author if it's a reply
        if comment.parent and comment.author != comment.parent.author:
            Notification.objects.create(
                recipient=comment.parent.author,
                sender=comment.author,
                notification_type='reply',
                title='Réponse à votre commentaire',
                message=f"{comment.author.username} a répondu à votre commentaire",
                article=comment.article,
                comment=comment
            )
    except Comment.DoesNotExist:
        pass

@shared_task
def send_like_notification(like_id):
    """Send notification when someone likes an article."""
    try:
        like = Like.objects.get(id=like_id)
        
        # Notify article author
        if like.user != like.article.author:
            Notification.objects.create(
                recipient=like.article.author,
                sender=like.user,
                notification_type='like',
                title='Nouveau like',
                message=f"{like.user.username} a aimé votre article '{like.article.title}'",
                article=like.article
            )
    except Like.DoesNotExist:
        pass

@shared_task
def send_follow_notification(follow_id):
    """Send notification when someone follows a user."""
    try:
        follow = Follow.objects.get(id=follow_id)
        
        Notification.objects.create(
            recipient=follow.following,
            sender=follow.follower,
            notification_type='follow',
            title='Nouveau follower',
            message=f"{follow.follower.username} vous suit maintenant"
        )
    except Follow.DoesNotExist:
        pass

@shared_task
def send_new_article_notification(article_id):
    """Send notification to followers when an author publishes an article."""
    from apps.articles.models import Article
    
    try:
        article = Article.objects.get(id=article_id)
        followers = Follow.objects.filter(following=article.author)
        
        for follow in followers:
            if follow.follower.profile.email_notifications:
                Notification.objects.create(
                    recipient=follow.follower,
                    sender=article.author,
                    notification_type='article',
                    title='Nouvel article',
                    message=f"{article.author.username} a publié un nouvel article: '{article.title}'",
                    article=article
                )
    except Article.DoesNotExist:
        pass


# ===================
# apps/notifications/signals.py
# ===================
from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.articles.models import Article
from .tasks import send_new_article_notification

@receiver(post_save, sender=Article)
def article_published_notification(sender, instance, created, **kwargs):
    """Send notifications when an article is published."""
    if instance.status == 'published' and instance.published_at:
        # Check if this is a new publication
        if created or Article.objects.filter(
            pk=instance.pk,
            status='published'
        ).exclude(pk=instance.pk).count() == 0:
            send_new_article_notification.delay(instance.id)

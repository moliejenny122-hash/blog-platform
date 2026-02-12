"""
Models for comments app.
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.articles.models import Article

User = get_user_model()


class Comment(models.Model):
    """
    Nested comments model using MPTT pattern.
    Supports threaded/nested discussions.
    """
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )
    
    content = models.TextField()
    
    # Moderation
    is_approved = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)
    
    # Metadata
    likes_count = models.IntegerField(default=0)
    replies_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['article']),
            models.Index(fields=['author']),
            models.Index(fields=['parent']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Comment by {self.author.username} on {self.article.title}"
    
    @property
    def is_parent(self):
        """Check if this is a top-level comment."""
        return self.parent is None
    
    def get_replies(self):
        """Get all direct replies to this comment."""
        return self.replies.filter(is_deleted=False, is_approved=True)
    
    def save(self, *args, **kwargs):
        """Update article comment count on save."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            # Update article comment count
            Article.objects.filter(pk=self.article.pk).update(
                comments_count=models.F('comments_count') + 1
            )
            
            # Update parent replies count
            if self.parent:
                Comment.objects.filter(pk=self.parent.pk).update(
                    replies_count=models.F('replies_count') + 1
                )
    
    def delete(self, *args, **kwargs):
        """Soft delete and update counts."""
        self.is_deleted = True
        self.save()
        
        # Update article comment count
        Article.objects.filter(pk=self.article.pk).update(
            comments_count=models.F('comments_count') - 1
        )
        
        # Update parent replies count
        if self.parent:
            Comment.objects.filter(pk=self.parent.pk).update(
                replies_count=models.F('replies_count') - 1
            )

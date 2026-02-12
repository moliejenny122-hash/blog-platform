"""
Models for interactions app (likes, shares, follows).
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.articles.models import Article
# CORRECTION : On pointe vers le nouveau modèle Comment dans l'app articles
from apps.articles.models import Comment

User = get_user_model()


class Like(models.Model):
    """Like model for articles."""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='article_likes'
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'article']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} likes {self.article.title}"
    
    def save(self, *args, **kwargs):
        """Update article like count on save."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            Article.objects.filter(pk=self.article.pk).update(
                likes_count=models.F('likes_count') + 1
            )
            # Update author stats
            self.article.author.profile.total_likes += 1
            self.article.author.profile.save()
    
    def delete(self, *args, **kwargs):
        """Update article like count on delete."""
        Article.objects.filter(pk=self.article.pk).update(
            likes_count=models.F('likes_count') - 1
        )
        # Update author stats
        self.article.author.profile.total_likes -= 1
        self.article.author.profile.save()
        super().delete(*args, **kwargs)


class CommentLike(models.Model):
    """Like model for comments."""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comment_likes'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'comment']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'comment']),
        ]
    
    def __str__(self):
        return f"{self.user.username} likes comment {self.comment.id}"
    
    def save(self, *args, **kwargs):
        """Update comment like count on save."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            Comment.objects.filter(pk=self.comment.pk).update(
                likes_count=models.F('likes_count') + 1
            )
    
    def delete(self, *args, **kwargs):
        """Update comment like count on delete."""
        Comment.objects.filter(pk=self.comment.pk).update(
            likes_count=models.F('likes_count') - 1
        )
        super().delete(*args, **kwargs)


class Share(models.Model):
    """Share model for tracking article shares."""
    PLATFORM_CHOICES = [
        ('twitter', 'Twitter'),
        ('facebook', 'Facebook'),
        ('linkedin', 'LinkedIn'),
        ('email', 'Email'),
        ('copy', 'Copy Link'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='shares'
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='article_shares'
    )
    platform = models.CharField(
        max_length=20,
        choices=PLATFORM_CHOICES,
        default='other'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['article']),
            models.Index(fields=['platform']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Share of {self.article.title} on {self.platform}"
    
    def save(self, *args, **kwargs):
        """Update article share count on save."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            Article.objects.filter(pk=self.article.pk).update(
                shares_count=models.F('shares_count') + 1
            )


class Follow(models.Model):
    """Follow model for users following authors."""
    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following'
    )
    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='followers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['follower', 'following']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['follower', 'following']),
        ]
    
    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"
    
    def save(self, *args, **kwargs):
        """Update follower/following counts on save."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            # Update follower's following count
            self.follower.profile.following_count += 1
            self.follower.profile.save()
            
            # Update following's followers count
            self.following.profile.followers_count += 1
            self.following.profile.save()
    
    def delete(self, *args, **kwargs):
        """Update follower/following counts on delete."""
        # Update follower's following count
        self.follower.profile.following_count -= 1
        self.follower.profile.save()
        
        # Update following's followers count
        self.following.profile.followers_count -= 1
        self.following.profile.save()
        
        super().delete(*args, **kwargs)
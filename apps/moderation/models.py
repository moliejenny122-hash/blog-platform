from django.db import models
from django.contrib.auth import get_user_model
from apps.articles.models import Article
from apps.comments.models import Comment

User = get_user_model()

class Report(models.Model):
    """Report model for content moderation."""
    
    REASON_CHOICES = [
        ('spam', 'Spam'),
        ('harassment', 'Harcèlement'),
        ('hate_speech', 'Discours haineux'),
        ('inappropriate', 'Contenu inapproprié'),
        ('misinformation', 'Désinformation'),
        ('copyright', 'Violation de droits d\'auteur'),
        ('other', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('reviewing', 'En cours de révision'),
        ('resolved', 'Résolu'),
        ('rejected', 'Rejeté'),
    ]
    
    reporter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports_made'
    )
    
    # Content being reported
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reports'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reports'
    )
    reported_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reports_against'
    )
    
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Moderation
    moderator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_reports'
    )
    moderator_notes = models.TextField(blank=True, null=True)
    resolution_date = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['reason']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Report #{self.id} - {self.reason} ({self.status})"


class ModerationLog(models.Model):
    """Log of moderation actions."""
    
    ACTION_CHOICES = [
        ('approve', 'Approuvé'),
        ('reject', 'Rejeté'),
        ('delete', 'Supprimé'),
        ('ban', 'Banni'),
        ('warn', 'Averti'),
    ]
    
    moderator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='moderation_actions'
    )
    report = models.ForeignKey(
        Report,
        on_delete=models.CASCADE,
        related_name='logs'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} by {self.moderator.username} on {self.created_at}"
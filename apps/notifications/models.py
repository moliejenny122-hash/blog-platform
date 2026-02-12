from django.db import models
from django.conf import settings
from apps.articles.models import Article, Comment

class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('comment', 'Nouveau commentaire'),
        ('like', 'Nouveau Like'),
        ('system', 'Système'),
    )

    # On lie au vrai utilisateur Django
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='notifications'
    )
    # Qui a déclenché la notification
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='sent_notifications',
        null=True, blank=True
    )
    
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    
    # Liens optionnels vers l'objet concerné pour pouvoir cliquer dessus
    article = models.ForeignKey(Article, on_delete=models.SET_NULL, null=True, blank=True)
    comment = models.ForeignKey(Comment, on_delete=models.SET_NULL, null=True, blank=True)
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} pour {self.recipient.username}"
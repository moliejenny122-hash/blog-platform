from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.articles.models import Comment
from .models import Notification

@receiver(post_save, sender=Comment)
def create_notification_on_comment(sender, instance, created, **kwargs):
    """
    Dès qu'un commentaire est créé, on génère une notification 
    pour l'auteur de l'article.
    """
    if created:  # Uniquement si c'est un nouveau commentaire
        article = instance.article
        recipient = article.author
        sender_user = instance.author

        # On n'envoie pas de notification si l'auteur commente son propre article
        if recipient != sender_user:
            Notification.objects.create(
                recipient=recipient,
                sender=sender_user,
                notification_type='comment',
                article=article,
                comment=instance,
                message=f"{sender_user.username} a commenté votre article '{article.title}'"
            )
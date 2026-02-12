"""
Signals for articles app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.postgres.search import SearchVector
from .models import Article


@receiver(post_save, sender=Article)
def update_search_vector(sender, instance, **kwargs):
    """
    Update search vector after article save.
    """
    if kwargs.get('update_fields') and 'search_vector' in kwargs['update_fields']:
        return
    
    if instance.status == 'published':
        Article.objects.filter(pk=instance.pk).update(
            search_vector=(
                SearchVector('title', weight='A') +
                SearchVector('content', weight='B') +
                SearchVector('excerpt', weight='C')
            )
        )

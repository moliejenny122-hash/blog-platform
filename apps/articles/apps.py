"""
App configuration for articles.
"""
from django.apps import AppConfig


class ArticlesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.articles'
    verbose_name = 'Articles'
    
    def ready(self):
        """Import signals when app is ready."""
        import apps.articles.signals

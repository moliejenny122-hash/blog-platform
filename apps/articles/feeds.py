"""
RSS feeds for articles.
"""
from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Rss201rev2Feed
from .models import Article

class LatestArticlesFeed(Feed):
    """RSS feed for latest published articles."""
    title = "Blog Platform - Latest Articles"
    link = "/articles/"
    description = "Latest articles from our blog platform"
    feed_type = Rss201rev2Feed
    
    def items(self):
        return Article.objects.filter(status='published').order_by('-published_at')[:20]
    
    def item_title(self, item):
        return item.title
    
    def item_description(self, item):
        return item.excerpt or item.content[:200]
    
    def item_link(self, item):
        return f"/articles/{item.slug}/"
    
    def item_pubdate(self, item):
        return item.published_at
    
    def item_author_name(self, item):
        return item.author.get_full_name() or item.author.username
    
    def item_categories(self, item):
        return [tag.name for tag in item.tags.all()]

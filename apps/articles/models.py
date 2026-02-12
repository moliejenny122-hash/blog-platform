"""
Models for articles app.
"""
import markdown
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.contrib.postgres.search import SearchVectorField
from django.contrib.postgres.indexes import GinIndex
from django.conf import settings
from django.utils.safestring import mark_safe

User = get_user_model()


class Category(models.Model):
    """Category for articles."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Tag(models.Model):
    """Tag for articles."""
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Article(models.Model):
    """Article model with Markdown support."""
    
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
    ]
    
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    content = models.TextField(help_text='Contenu en Markdown')
    content_html = models.TextField(blank=True, help_text='Contenu converti en HTML')
    excerpt = models.TextField(max_length=500, blank=True, null=True)
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='articles'
    )
    
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles'
    )
    
    tags = models.ManyToManyField(Tag, related_name='articles', blank=True)
    
    featured_image = models.ImageField(
        upload_to='articles/images/',
        blank=True,
        null=True
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    
    # Metadata
    views_count = models.IntegerField(default=0)
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    
    # SEO
    meta_description = models.CharField(max_length=160, blank=True, null=True)
    meta_keywords = models.CharField(max_length=255, blank=True, null=True)
    
    # Publishing
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Search vector for full-text search
    search_vector = SearchVectorField(null=True, blank=True)
    
    class Meta:
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['status']),
            models.Index(fields=['published_at']),
            models.Index(fields=['author']),
            GinIndex(fields=['search_vector']),
        ]
    
    def get_markdown_content(self):
        """Helper to render markdown content in templates."""
        return mark_safe(self.content_html)

    def save(self, *args, **kwargs):
        """Auto-generate slug and convert markdown to HTML."""
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Article.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        # Convert Markdown to HTML
        if self.content:
            # On utilise les extensions configurées dans settings ou par défaut
            exts = getattr(settings, 'MARKDOWN_EXTENSIONS', ['extra', 'codehilite', 'toc'])
            self.content_html = markdown.markdown(self.content, extensions=exts)
        
        # Auto-generate excerpt if not provided
        if not self.excerpt and self.content:
            self.excerpt = self.content[:200] + '...' if len(self.content) > 200 else self.content
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title


class ArticleImage(models.Model):
    """Images uploaded in articles."""
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to='articles/content/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"Image pour {self.article.title}"


class Comment(models.Model):
    """Modèle pour les commentaires sur les articles (Unique à l'app articles)."""
    article = models.ForeignKey(
        Article, 
        on_delete=models.CASCADE, 
        related_name='article_comments_list'
    )
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='article_user_comments'
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='article_comment_replies'
    )

    class Meta:
        ordering = ['created_at'] # Chronologique pour les discussions

    def __str__(self):
        return f"Commentaire de {self.author.username} sur {self.article.title}"

    @property
    def is_parent(self):
        return self.parent is None

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # Incrémente le compteur de commentaires de l'article
            Article.objects.filter(pk=self.article.pk).update(
                comments_count=models.F('comments_count') + 1
            )

    def delete(self, *args, **kwargs):
        # Décrémente le compteur de commentaires de l'article
        Article.objects.filter(pk=self.article.pk).update(
            comments_count=models.F('comments_count') - 1
        )
        super().delete(*args, **kwargs)
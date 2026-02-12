"""
Admin configuration for articles app.
"""
from django.contrib import admin
from .models import Article, Tag, Category, ArticleImage


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """Admin for Article model."""
    list_display = ['title', 'author', 'category', 'status', 
                   'views_count', 'likes_count', 'published_at']
    list_filter = ['status', 'category', 'created_at', 'published_at']
    search_fields = ['title', 'content', 'author__username']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['tags']
    date_hierarchy = 'published_at'
    
    fieldsets = (
        ('Contenu', {
            'fields': ('title', 'slug', 'content', 'excerpt', 'author')
        }),
        ('Organisation', {
            'fields': ('category', 'tags', 'featured_image')
        }),
        ('Publication', {
            'fields': ('status', 'published_at')
        }),
        ('SEO', {
            'fields': ('meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Statistiques', {
            'fields': ('views_count', 'likes_count', 'comments_count', 'shares_count'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['views_count', 'likes_count', 'comments_count', 'shares_count']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Admin for Tag model."""
    list_display = ['name', 'slug', 'created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model."""
    list_display = ['name', 'slug', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ArticleImage)
class ArticleImageAdmin(admin.ModelAdmin):
    """Admin for ArticleImage model."""
    list_display = ['article', 'caption', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['article__title', 'caption']

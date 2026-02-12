"""
Admin configuration for comments app.
"""
from django.contrib import admin
from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin for Comment model."""
    list_display = ['id', 'author', 'article', 'is_approved', 
                   'is_deleted', 'likes_count', 'created_at']
    list_filter = ['is_approved', 'is_deleted', 'created_at']
    search_fields = ['content', 'author__username', 'article__title']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Contenu', {
            'fields': ('article', 'author', 'parent', 'content')
        }),
        ('Modération', {
            'fields': ('is_approved', 'is_deleted')
        }),
        ('Statistiques', {
            'fields': ('likes_count', 'replies_count'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['likes_count', 'replies_count']
    
    actions = ['approve_comments', 'reject_comments']
    
    def approve_comments(self, request, queryset):
        """Approve selected comments."""
        queryset.update(is_approved=True)
    approve_comments.short_description = "Approuver les commentaires sélectionnés"
    
    def reject_comments(self, request, queryset):
        """Reject selected comments."""
        queryset.update(is_approved=False)
    reject_comments.short_description = "Rejeter les commentaires sélectionnés"

"""
Custom permissions for articles app.
"""
from rest_framework import permissions


class IsArticleAuthorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow article authors to edit articles.
    """
    
    def has_object_permission(self, request, view, obj):
        """Check if user is the article author."""
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the author
        return obj.author == request.user

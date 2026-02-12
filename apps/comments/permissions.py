"""
Custom permissions for comments app.
"""
from rest_framework import permissions


class IsCommentAuthorOrModeratorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow comment authors or moderators to edit.
    """
    
    def has_object_permission(self, request, view, obj):
        """Check if user is the comment author or moderator."""
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions for author or moderators
        return obj.author == request.user or request.user.is_moderator
